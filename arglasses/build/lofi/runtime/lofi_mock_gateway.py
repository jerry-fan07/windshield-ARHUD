"""A stdlib stand-in for men-g2-ble-gateway's HTTP API, bound to loopback, that records every request.

It answers the two routes the runtime and bring-up use, in the gateway's shapes (API.md and gateway_server.py at
commit ea00f2b56754368946d7cb53ff4f8c43b17745c8):
- POST /api/display: {"clear": true} -> {"accepted": true, "mode": "clear", "queued": false};
  {"text": str} -> {"accepted": true, "mode": "fast_text", "queued": true};
  {"elements": [...]} -> {"accepted": true, "mode": "layout", "queued": false};
  a text field over 1000 UTF-8 bytes -> 400 {"accepted": false, "error": "text must be 1000 bytes or fewer in UTF-8"};
  bad JSON or no field -> 400.
- GET /api/status: {"server": {..., "mock": true}, "glasses": {"phase": "ready", "ready": true, ...}}.

It has no BLE, no queue and no glasses. Its timings are this host's loopback HTTP overhead: a mock run is a dry run
(every log it writes begins with DRYRUN) and its numbers are never a display or G2 latency.

    python3 build/lofi/runtime/lofi_mock_gateway.py --port 8765 --log /tmp/run/mock.jsonl   # stand-alone, Ctrl-C
"""
from __future__ import annotations

import argparse
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TEXT_MAX_BYTES = 1000  # men-g2-ble-gateway mentraos/g2/constants.py L36 INITIAL_TEXT_MAX_BYTES (commit ea00f2b)
LOOPBACK = ("127.0.0.1", "localhost", "::1")


class MockGateway:
    def __init__(self, host: str = "127.0.0.1", port: int = 0, fail_first: int = 0, delay_s: float = 0.0,
                 ready: bool = True, phase: str = "ready"):
        if host not in LOOPBACK:
            raise ValueError("the mock gateway binds to loopback only")
        self.fail_first, self.delay_s = fail_first, delay_s
        self.ready, self.phase = ready, phase
        self.requests: list[dict] = []
        self._lock = threading.Lock()
        self._n_display = 0
        mock = self

        class Handler(BaseHTTPRequestHandler):
            server_version = "lofi-mock-gateway/1"

            def log_message(self, *a):  # quiet
                pass

            def _reply(self, code: int, obj: dict, rec: dict):
                raw = json.dumps(obj).encode("utf-8")
                # Record BEFORE the reply goes out: a sequential client sends request N+1 only after it reads reply
                # N, so recording first keeps the log in request order (recording after the write let handler N+1
                # append first under load). t_reply_unix is when the reply was formed, just before it is written.
                rec.update(status=code, response=obj, t_reply_unix=time.time())
                mock._record(rec)
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def do_GET(self):
                rec = {"t_recv_unix": time.time(), "method": "GET", "path": self.path}
                if self.path.split("?")[0] == "/api/status":
                    return self._reply(200, mock.status_payload(self.server.server_address), rec)
                return self._reply(404, {"accepted": False, "error": "not found"}, rec)

            def do_POST(self):
                t = time.time()
                n = int(self.headers.get("Content-Length") or 0)
                raw = self.rfile.read(n) if n else b""
                rec = {"t_recv_unix": t, "method": "POST", "path": self.path, "cue_seq": self.headers.get("X-Cue-Seq"),
                       "body_bytes": len(raw), "body": raw.decode("utf-8", "replace")}
                if self.path.split("?")[0] != "/api/display":
                    return self._reply(404, {"accepted": False, "error": "not found"}, rec)
                if mock.delay_s:
                    time.sleep(mock.delay_s)
                with mock._lock:
                    mock._n_display += 1
                    k = mock._n_display
                if k <= mock.fail_first:
                    return self._reply(500, {"accepted": False, "error": "mock: injected runtime failure"}, rec)
                try:
                    payload = json.loads(raw.decode("utf-8"))
                    if not isinstance(payload, dict):
                        raise ValueError("payload must be a JSON object")
                except (ValueError, UnicodeDecodeError) as e:
                    return self._reply(400, {"accepted": False, "error": f"invalid JSON: {e}"}, rec)
                rec["json"] = payload
                if payload.get("clear") is True:
                    return self._reply(200, {"accepted": True, "mode": "clear", "queued": False}, rec)
                if "elements" in payload:
                    return self._reply(200, {"accepted": True, "mode": "layout", "queued": False}, rec)
                text = payload.get("text")
                if not isinstance(text, str):
                    return self._reply(400, {"accepted": False, "error": "text, elements or clear is required"}, rec)
                if len(text.encode("utf-8")) > TEXT_MAX_BYTES:
                    return self._reply(400, {"accepted": False,
                                             "error": f"text must be {TEXT_MAX_BYTES} bytes or fewer in UTF-8"}, rec)
                return self._reply(200, {"accepted": True, "mode": "fast_text", "queued": True}, rec)

        self._server = ThreadingHTTPServer((host, port), Handler)
        self._server.daemon_threads = True
        self._thread = threading.Thread(target=self._server.serve_forever, name="lofi-mock-gateway", daemon=True)

    def status_payload(self, addr) -> dict:
        return {"server": {"host": addr[0], "port": addr[1], "websocket_path": "/ws", "mock": True,
                           "auth_required": False},
                "glasses": {"phase": self.phase, "ready": self.ready, "mic_enabled": False,
                            "left": {"side": "left", "connected": self.ready, "authenticated": self.ready},
                            "right": {"side": "right", "connected": self.ready, "authenticated": self.ready},
                            "last_error": ""}}

    def _record(self, rec: dict):
        with self._lock:
            rec["i"] = len(self.requests)
            self.requests.append(rec)

    @property
    def url(self) -> str:
        host, port = self._server.server_address[:2]
        return f"http://{host}:{port}"

    def display_requests(self) -> list[dict]:
        with self._lock:
            return [r for r in self.requests if r["method"] == "POST" and r["path"].startswith("/api/display")]

    def start(self) -> "MockGateway":
        self._thread.start()
        return self

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(2)

    def __enter__(self):
        return self.start()

    def __exit__(self, *exc):
        self.stop()

    def write_log(self, path) -> None:
        from lofi_dryrun_io import write_jsonl
        with self._lock:
            recs = list(self.requests)
        write_jsonl(path, [{"record": "mock_request", **r} for r in recs], dryrun=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--host", default="127.0.0.1", choices=list(LOOPBACK))
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--log", help="write the recorded requests here on exit (DRYRUN first line)")
    a = ap.parse_args(argv)
    m = MockGateway(a.host, a.port).start()
    print(f"mock gateway on {m.url} (Ctrl-C to stop)", flush=True)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        m.stop()
        if a.log:
            m.write_log(a.log)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
