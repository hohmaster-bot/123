"""What sleeps under another rule set (package 87C C5; RULES/modules.md "Switching").

A style of a rule set brings techniques, stances and resources (group_sources, pool_sources). Under another rule set they leave
the sheet: nothing shows, counts or offers them. What the player and the play changed on them is kept here (Character.asleep)
with their places in the lists, and comes back when the style works again. An active stance does not come back.
follow(before, after) runs after every command, behind the two syncs. A style that left the sheet takes its sleep along.
"""
from dataclasses import dataclass, field, replace
from typing import Any, Dict, Tuple

from wp.core.frozen import freeze_fields

GROUP = "group:"
LISTS = (("maneuvers", "mid", ("favorite", "usage", "notes")), ("feats", "fid", ("condition_tag",)),
         ("pools", "source", ("pid", "current")))


@dataclass(frozen=True)
class Asleep:
    maneuvers: Tuple[Any, ...] = ()
    feats: Tuple[Any, ...] = ()
    pools: Tuple[Any, ...] = ()
    places: Dict[str, int] = field(default_factory=dict)       # "<list>:<id>" -> its place in the list

    def __post_init__(self):
        freeze_fields(self, ("places",))


def group_of(x):
    """The style that brings a record; "" = none does."""
    return x.source[len(GROUP):].split(":")[0] if x.source.startswith(GROUP) else ""


def _place(name, key):
    return "%s:%s" % (name, key)


def _down(before, after):
    """The rule set was changed: the records of the styles on the sheet that it took off, as they were."""
    gids = {e.gid for e in after.weapons}
    kept, places = {}, dict(after.asleep.places)
    for name, key, _own in LISTS:
        have = {getattr(x, key) for x in getattr(after, name) + getattr(after.asleep, name)}
        rows = [(i, x) for i, x in enumerate(getattr(before, name)) if group_of(x) in gids and getattr(x, key) not in have]
        kept[name] = getattr(after.asleep, name) + tuple(x for _i, x in rows)
        places.update({_place(name, getattr(x, key)): i for i, x in rows})
    return replace(after, asleep=Asleep(places=places, **kept))


def _up(after):
    """The records that are on the sheet again: what was changed on them, at their places. The sleep of a style that left the
    sheet goes with it."""
    gids = {e.gid for e in after.weapons}
    out, left, places = {}, {}, dict(after.asleep.places)
    for name, key, own in LISTS:
        rows, store = getattr(after, name), getattr(after.asleep, name)
        here = {getattr(x, key) for x in rows}
        woken = {getattr(x, key): x for x in store if getattr(x, key) in here}
        left[name] = tuple(x for x in store if getattr(x, key) not in here and group_of(x) in gids)
        now = [x for x in rows if getattr(x, key) not in woken]
        back = [x for x in rows if getattr(x, key) in woken]
        for x in sorted(back, key=lambda x: places.get(_place(name, getattr(x, key)), 0)):
            old = woken[getattr(x, key)]
            keep = {f: getattr(old, f) for f in own}
            if "pid" in keep and any(p.pid == old.pid for p in now):
                del keep["pid"]
            now.insert(places.get(_place(name, getattr(x, key)), len(now)), replace(x, **keep))
        out[name] = tuple(now)
        for x in store:
            if x not in left[name]:
                places.pop(_place(name, getattr(x, key)), None)
    return replace(after, asleep=Asleep(places=places, **left), **out)


def follow(before, after):
    if not hasattr(after, "asleep"):
        return after
    if before.mechanics.mid != after.mechanics.mid:
        after = _down(before, after)
    a = after.asleep
    return _up(after) if a.maneuvers or a.feats or a.pools else after


def combat_over(ch):
    """A counter of a combat (a resource with a number for its start: "Ritm", "Iskra") goes back to its first value at the end
    of the combat [OWNER 2026-12-24 14:01]; a sleeping one too."""
    from wp.model import formulas as fx                     # (character.py reads this module)
    first = {"%s%s:%s" % (GROUP, e.gid, g.pid): g.start for e in ch.weapons for g in e.pools}
    done = lambda rows: tuple(p if p.combat_start == "" else replace(   # noqa: E731
        p, current=max(0, fx.safe_value(first.get(p.source) or 0, ch))) for p in rows)
    return replace(ch, pools=done(ch.pools), asleep=replace(ch.asleep, pools=done(ch.asleep.pools)))
