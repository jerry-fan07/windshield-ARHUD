"""A perception Source (assistant/perception/base.py) that attributes untagged reads before the engine sees them.

The glasses' camera / OCR, display reader, tool link and microphone adapters produce untagged `Read`s. The session
loop takes Obs from a Source. AttributedSource sits between the two: it feeds each Read to one `Attributor` and yields
the Obs it emits, in time order, and passes recognitions (Obs of kind step_seen, the recogniser's own claim) straight
through. With live attribution on, the attributor owns the position: the runtime must send voice 'next' to it as
Read('next') instead of building Obs(step=engine.cur + 1) itself, or the glasses run two position trackers that can
disagree (build/lofi/runtime/lofi_cue_inputs.py does the latter today; its owner makes that edit). The plate-map
cue and the VLM detail question come from the attributor too (expected_well(), detail_question()), so the well the
cue shows and the step a detail answer is filed under are the ones the attributor will use.
"""
from __future__ import annotations

from collections.abc import Iterable, Iterator

from ..events import Obs
from ..perception.base import Source
from .attribute import Attributor, Read


class AttributedSource(Source):
    name = "attributed"

    def __init__(self, items: Iterable[Read | Obs], attributor: Attributor):
        """items: Reads and pass-through Obs (step_seen) in non-decreasing time, as the adapters deliver them."""
        self.items = items
        self.att = attributor
        self._t = 0.0

    def __iter__(self) -> Iterator[Obs]:
        for x in self.items:
            self._t = max(self._t, float(x.t))
            if isinstance(x, Read):
                yield from self.att.feed(x)
            elif isinstance(x, Obs) and x.kind == "step_seen":
                yield x
            else:
                raise TypeError(f"AttributedSource takes Read and step_seen Obs, not {x!r}")

    def now(self) -> float:
        return self._t

    def detail_question(self) -> dict | None:
        """The detail check to ask the VLM about now, {step, what} (Attributor.detail_question): the glasses put this
        question to the VLM and return its answer as Read('detail', {ok, what})."""
        return self.att.detail_question()

    def expected_well(self) -> tuple[str, int] | None:
        """(step id, well) for the plate-map cue now (Attributor.expected_well)."""
        return self.att.expected_well()
