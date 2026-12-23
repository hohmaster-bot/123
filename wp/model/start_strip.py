"""The strip "A battle starts: use, if you can" (package 83 D3, RULES/combat.md "Start of combat"): when it is open and
what it offers. Opened by the start of combat; closed by the first attack / maneuver / spell, the first zero initiative,
the end of combat or its cross."""
from dataclasses import replace

from wp.model import maneuver_view as mv

OPENS = "start_combat"
CLOSES = ("use_attack", "free_attack", "use_maneuver", "use_standard", "cast_spell", "tick", "end_combat", "long_rest_end_combat")
EVENT = "combat_start"
GROUP = "group:"


def after(command, ch):
    """The character after the command `command`: the strip opened or closed."""
    if command == OPENS:
        return replace(ch, start_strip=True, start_used=())
    if command in CLOSES and ch.start_strip:
        return replace(ch, start_strip=False, start_used=())
    return ch


def stances(ch):
    """The stance feats, the ones of the styles first."""
    found = [f for f in ch.feats if f.is_stance]
    return tuple(sorted(found, key=lambda f: not f.source.startswith(GROUP)))


def abilities(ch):
    return tuple(f for f in ch.feats if f.at_start and not f.is_stance)


def specials(ch):
    """((maneuver, view), ...) of the special attacks ticked "show at the start of combat"."""
    return tuple((m, mv.view_one(ch, m)) for m in ch.maneuvers if m.special is not None and m.special.at_start)


def notes(ch):
    return tuple(n for n in ch.trigger_notes if n.event == EVENT and not n.handled)


def offered(ch):
    """True while the strip has something to show."""
    return bool(ch is not None and ch.start_strip and (stances(ch) or abilities(ch) or specials(ch) or notes(ch)))
