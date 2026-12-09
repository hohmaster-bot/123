"""Combat pressure (package 58, GP20; RULES/races.md "Combat pressure": the pressure IS the morale scale -10..+10 of
defense.md "Morale (battle)").

set_morale(value=None, delta=0): the stored morale scale set to `value` or moved by `delta` (the -1 / +1 buttons of
    the combat tab). Only while combat is active (defense.md: "Only while combat is active"; the end of combat resets
    it to 0); out of combat it is refused (reason morale_out_of_combat). The scale is physically -10..+10
    (morale.scale_min / scale_max): a number outside is put at the edge and the result warns (morale_clamped).
    Effects "count morale X higher" (sheet target morale_scale) are added on read, never stored here (D6).
"""
from dataclasses import replace

from wp.commands.base import CommandError, command, commit
from wp.rules_data import rules as rd


def limits():
    return int(rd.const("morale.scale_min")), int(rd.const("morale.scale_max"))


@command
def set_morale(ch, value=None, delta=0):
    """The combat pressure (the morale scale): set or move by delta; kept inside the scale."""
    if not ch.in_combat:
        raise CommandError("the pressure (morale scale) exists only in combat", "morale_out_of_combat")
    want = ch.morale_scale + int(delta or 0) if value is None or value == "" else int(value) + int(delta or 0)
    lo, hi = limits()
    scale = max(lo, min(hi, want))
    info = {"scale": scale}
    if scale != want:
        info["warnings"] = ("morale_clamped",)
    return commit(replace(ch, morale_scale=scale), "set_morale", "morale %d -> %d" % (ch.morale_scale, scale), info)
