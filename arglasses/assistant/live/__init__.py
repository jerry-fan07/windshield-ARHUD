"""Live (untagged) perception for the engine: label matchers and step attribution (rule P4b, critique #2).

The glasses run this package: a camera, display reader, tool link or microphone returns a string or a value with no
step, and `Attributor` ties it to a procedure step before the engine sees it. `AttributedSource` wraps it as a
perception Source (assistant/perception/base.py) for the session loop. The package imports nothing from
assistant.sim or bench (a test checks this with ast). The simulator's untagged wrapper is assistant/sim/untagged.py.
"""
from .attribute import DEFAULT_DUE, DEFAULT_HOLD, DUES, EVENT_CHANNELS, HOLDS, Attributor, Read
from .match import DEFAULT_MATCHER, MATCHERS, match, normalise, strip_lot_lines
from .source import AttributedSource

__all__ = ["Attributor", "Read", "AttributedSource", "EVENT_CHANNELS", "HOLDS", "DEFAULT_HOLD", "DUES", "DEFAULT_DUE",
           "match", "normalise", "strip_lot_lines", "MATCHERS", "DEFAULT_MATCHER"]
