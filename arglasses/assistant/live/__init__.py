"""Live (untagged) perception for the engine: label matchers and step attribution (rule P4b, critique #2).

The glasses run this package: a camera, display reader, tool link or microphone returns a string or a value with no
step, and `Attributor` ties it to a procedure step before the engine sees it. It imports nothing from assistant.sim
or bench (a test checks this with ast). The simulator's untagged wrapper is assistant/sim/untagged.py.
"""
from .attribute import DEFAULT_HOLD, EVENT_CHANNELS, HOLDS, Attributor, Read
from .match import DEFAULT_MATCHER, MATCHERS, match, normalise, strip_lot_lines

__all__ = ["Attributor", "Read", "EVENT_CHANNELS", "HOLDS", "DEFAULT_HOLD", "match", "normalise", "strip_lot_lines",
           "MATCHERS", "DEFAULT_MATCHER"]
