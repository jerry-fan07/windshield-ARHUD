"""Raw-packet logger for the M1 probe (`lofi_m1.py probe --ws-raw`): a small standard-library WebSocket client that
listens on men-g2-ble-gateway's /ws and logs every glasses.raw_packet event with the host's receive times.

Gateway facts (men-g2-ble-gateway at ea00f2b, read 2026-12-05 on raw.githubusercontent.com):
- /ws is the default WebSocket path (API.md section 4.1); the API is broadcast-only, clients send no commands
  (API.md L687); each client first gets one status.snapshot event; every event is {seq, kind, timestamp, data}
  (API.md section 2.1); a client whose 128-event queue overflows is dropped (API.md section 2.6), so this logger reads
  continuously on its own thread.
- glasses.raw_packet {source, size, hex} is emitted only when the gateway starts with --debug-raw-events
  (gateway_server.py L849), for every non-audio notify packet from the glasses (client.py L1868-1872).
- A G2 packet is HEADER_BYTE 0xAA, (dest << 4 | source), sync id, payload length, total packets, index, service id,
  status, then the payload (transport.py build_packets); byte 6 is the service id, 0xE0 for Even Hub
  (constants.py ServiceID.EVEN_HUB). This logger records that byte and does not decode the payload.
- The server sends WebSocket pings (aiohttp WebSocketResponse(heartbeat=30.0), gateway_server.py L425); this client
  answers each with a pong.

What the log means: when each response from the glasses reached the gateway's WebSocket, on the probe host's clock. It
does not say which text a response answers (no sequence id), and the gateway resends each sent text once on its next
idle tick (client.py L127, L993-998). Whether the G2 answers each text update exactly once is UNVERIFIED: a bench
run must show that before any count of responses is used as a count of sends.

Protocol: RFC 6455 (https://www.rfc-editor.org/rfc/rfc6455): HTTP/1.1 upgrade with Sec-WebSocket-Key, accept =
base64(sha1(key + 258EAFA5-E914-47DA-95CA-C5AB0DC85B11)); client frames masked, server frames not.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import socket
import struct
import threading
import time
import urllib.parse

WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"  # RFC 6455 section 1.3
G2_HEADER_BYTE = 0xAA  # men-g2-ble-gateway mentraos/g2/constants.py HEADER_BYTE (ea00f2b)
G2_SERVICE_BYTE = 6  # index of the service id in a G2 packet (transport.py build_packets, ea00f2b)
EVEN_HUB_SERVICE = 0xE0  # constants.py ServiceID.EVEN_HUB (ea00f2b)


class WsError(RuntimeError):
    pass


def packet_service(hex_str: str) -> int | None:
    """The service id byte of a G2 packet given as hex, or None if it is not a G2 packet."""
    try:
        b = bytes.fromhex(hex_str or "")
    except ValueError:
        return None
    if len(b) <= G2_SERVICE_BYTE or b[0] != G2_HEADER_BYTE:
        return None
    return b[G2_SERVICE_BYTE]


def raw_summary(records: list[dict]) -> dict:
    """Counts from the logged raw packets (undecoded)."""
    raw = [r for r in records if r.get("record") == "raw_packet"]
    eh = [r for r in raw if r.get("service") == EVEN_HUB_SERVICE]
    by_src: dict[str, int] = {}
    for r in eh:
        by_src[str(r.get("source"))] = by_src.get(str(r.get("source")), 0) + 1
    return {"n_raw_packets": len(raw), "n_raw_evenhub": len(eh), "n_raw_evenhub_by_source": by_src,
            "events_seen": sum(1 for r in records if r.get("record") == "ws_event"),
            "note": "undecoded G2 packets from the glasses; not a send count (a resend draws a response too, and "
                    "one response per text update is UNVERIFIED)"}


class WsRawLogger:
    """Connects to <base_url><ws_path>, then logs on a daemon thread until stop()."""

    def __init__(self, base_url: str, writer, ws_path: str = "/ws", api_key: str | None = None,
                 timeout_s: float = 2.0):
        u = urllib.parse.urlsplit(base_url)
        if u.scheme != "http":
            raise WsError(f"--ws-raw supports an http:// gateway only (got {base_url!r})")
        self.host, self.port = u.hostname or "127.0.0.1", u.port or 80
        self.writer, self.records = writer, []
        self._buf = b""
        self._stop = threading.Event()
        self._lock = threading.Lock()
        self.error: str | None = None
        self.sock = socket.create_connection((self.host, self.port), timeout=timeout_s)
        key = base64.b64encode(os.urandom(16)).decode()
        head = [f"GET {ws_path} HTTP/1.1", f"Host: {self.host}:{self.port}", "Upgrade: websocket",
                "Connection: Upgrade", f"Sec-WebSocket-Key: {key}", "Sec-WebSocket-Version: 13"]
        if api_key:
            head.append(f"X-API-Key: {api_key}")  # API.md section 4.1 accepts X-API-Key
        self.sock.sendall(("\r\n".join(head) + "\r\n\r\n").encode())
        resp = self._read_http_head()
        status = resp.split("\r\n", 1)[0]
        if " 101" not in status:
            self.sock.close()
            raise WsError(f"WebSocket upgrade refused at {ws_path}: {status!r}")
        want = base64.b64encode(hashlib.sha1((key + WS_GUID).encode()).digest()).decode()
        got = {ln.split(":", 1)[0].strip().lower(): ln.split(":", 1)[1].strip()
               for ln in resp.split("\r\n")[1:] if ":" in ln}.get("sec-websocket-accept")
        if got != want:
            self.sock.close()
            raise WsError("WebSocket upgrade: Sec-WebSocket-Accept does not match (RFC 6455 section 4.2.2)")
        self.sock.settimeout(0.2)
        self._t = threading.Thread(target=self._run, name="lofi-m1-ws-raw", daemon=True)
        self._t.start()

    # ---- I/O
    def _read_http_head(self) -> str:
        while b"\r\n\r\n" not in self._buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise WsError("connection closed during the WebSocket upgrade")
            self._buf += chunk
        head, self._buf = self._buf.split(b"\r\n\r\n", 1)
        return head.decode("latin-1")

    def _recv_exact(self, n: int) -> bytes | None:
        while len(self._buf) < n:
            if self._stop.is_set():
                return None
            try:
                chunk = self.sock.recv(65536)
            except socket.timeout:
                continue
            except OSError:
                return None
            if not chunk:
                return None
            self._buf += chunk
        out, self._buf = self._buf[:n], self._buf[n:]
        return out

    def _send(self, opcode: int, payload: bytes = b"") -> None:
        mask = os.urandom(4)
        n = len(payload)
        hdr = bytes([0x80 | opcode])
        if n < 126:
            hdr += bytes([0x80 | n])
        elif n < 65536:
            hdr += bytes([0x80 | 126]) + struct.pack(">H", n)
        else:
            hdr += bytes([0x80 | 127]) + struct.pack(">Q", n)
        body = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        with self._lock:
            self.sock.sendall(hdr + mask + body)

    def _frame(self):
        h = self._recv_exact(2)
        if h is None:
            return None
        fin, op = h[0] & 0x80, h[0] & 0x0F
        masked, n = h[1] & 0x80, h[1] & 0x7F
        if n == 126:
            ext = self._recv_exact(2)
            n = struct.unpack(">H", ext)[0] if ext else 0
        elif n == 127:
            ext = self._recv_exact(8)
            n = struct.unpack(">Q", ext)[0] if ext else 0
        mk = self._recv_exact(4) if masked else None
        data = self._recv_exact(n) if n else b""
        if data is None:
            return None
        if mk:
            data = bytes(b ^ mk[i % 4] for i, b in enumerate(data))
        return bool(fin), op, data

    def _run(self) -> None:
        parts: list[bytes] = []
        try:
            while not self._stop.is_set():
                fr = self._frame()
                if fr is None:
                    break
                fin, op, data = fr
                if op == 0x9:  # ping -> pong with the same payload (RFC 6455 section 5.5.3)
                    self._send(0xA, data)
                    continue
                if op == 0x8:  # close
                    try:
                        self._send(0x8, data[:2])
                    except OSError:
                        pass
                    break
                if op in (0x1, 0x2, 0x0):
                    parts.append(data)
                    if not fin:
                        continue
                    msg, parts = b"".join(parts), []
                    self._event(msg)
        except Exception as e:  # noqa: BLE001  (logged into the probe record, never raised on the probe thread)
            self.error = f"{type(e).__name__}: {e}"

    def _event(self, msg: bytes) -> None:
        t_ns, t_unix = time.monotonic_ns(), time.time()
        try:
            ev = json.loads(msg.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return
        kind = ev.get("kind") if isinstance(ev, dict) else None
        if kind == "glasses.raw_packet":
            d = ev.get("data") or {}
            rec = {"record": "raw_packet", "t_rx_mono_ns": t_ns, "t_rx_unix": t_unix, "ws_seq": ev.get("seq"),
                   "timestamp": ev.get("timestamp"), "source": d.get("source"), "size": d.get("size"),
                   "service": packet_service(d.get("hex", "")), "hex": d.get("hex")}
        else:
            rec = {"record": "ws_event", "t_rx_mono_ns": t_ns, "kind": kind, "ws_seq": (ev or {}).get("seq")
                   if isinstance(ev, dict) else None}
        self.records.append(rec)
        self.writer.json(rec)

    def stop(self, drain_s: float = 0.5) -> None:
        """Wait drain_s for late responses, then close."""
        time.sleep(max(0.0, drain_s))
        self._stop.set()
        try:
            self._send(0x8, struct.pack(">H", 1000))
        except OSError:
            pass
        self._t.join(timeout=2.0)
        try:
            self.sock.close()
        except OSError:
            pass
