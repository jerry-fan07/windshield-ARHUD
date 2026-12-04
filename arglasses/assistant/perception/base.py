"""The contract between perception and the engine.

A Source yields Obs in non-decreasing `t` (engine time, seconds since the procedure started). Live adapters (camera +
OCR, BLE torque wrench, voice commands) implement `__iter__` and block until the next observation. They also call
`now()` so the session loop can run timers between observations. Offline sources (replays, the simulator) are plain
lists.
"""
from __future__ import annotations

from collections.abc import Iterable, Iterator

from ..events import Obs


class Source:
    """Base class for live perception adapters."""

    name = "source"

    def __iter__(self) -> Iterator[Obs]:  # pragma: no cover - interface
        raise NotImplementedError

    def now(self) -> float:  # pragma: no cover - interface
        raise NotImplementedError

    def close(self) -> None:
        pass


class ListSource(Source):
    name = "list"

    def __init__(self, obs: Iterable[Obs]):
        self.obs = sorted(obs, key=lambda o: o.t)
        self._t = 0.0

    def __iter__(self):
        for o in self.obs:
            self._t = o.t
            yield o

    def now(self) -> float:
        return self._t
