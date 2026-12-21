"""Race commands (package 36 P3; package 40 P3, owner decisions 3, 4; RULES/races.md "Package 40").

Package 40: the race is a free NAME the player writes; the race abilities come from the catalog one by one
(catalog_buy / catalog_add) or as a ready pack (pack_buy / pack_add: a race pack sets the name). The old take_race /
change_race / buy_race_ability flow is retired (the rule "a race change removes everything with source race:<id>"
too).
set_race_name(name): the race name (journal, undo); "" clears it. The abilities taken stay as they are.
_granted(ch, a, entries, rid): the free feats a race ability grants (package 38: Wall of Bones -> Toughness).
"""
from dataclasses import replace

from wp.commands.base import CommandError, command, commit
from wp.model import races
from wp.model.character import Feat


def _granted(ch, a, entries, rid=None):
    """The free feats an ability grants (package 38): catalog copies, cost 0, held by the ability. Package 39: rid =
    the race of the ability when it is taken from the catalog (else the character's race)."""
    from wp.catalog import feats_catalog as fcat
    have, out = {f.fid for f in ch.feats}, []
    for fid in a.get("grants_feats", ()):
        if fid in have:
            continue
        e = next((x for x in entries or () if isinstance(x, dict) and x.get("id") == fid), None)
        if e is None:
            raise CommandError("the feat %s of %s is not given" % (fid, a["id"]), "grant_entry_needed",
                               values=(fid, a["id"]))
        t = fcat.from_entries([e]).templates[0]
        out.append(Feat(fid=fid, title=t.name, flags=t.flags, source=races.source_of(rid or ch.race_id), cost=0,
                        effects=t.effects, granted_maneuvers=t.granted_maneuvers, is_stance=t.is_stance,
                        rerolls=t.rerolls, pools=t.pools,
                        natural_attacks=t.natural_attacks,
                        held_by="feat:" + a["id"]))
    return tuple(out)


@command
def set_race_name(ch, name=""):
    from wp.app import limits
    if not isinstance(name, str):
        raise CommandError("a race name is a text", "wrong_type", values=("name",), field="name", expected="string")
    name = name.strip()
    if len(name) > limits.get("name_max"):
        raise CommandError("the race name is longer than %d" % limits.get("name_max"), "name_too_long",
                           values=(limits.get("name_max"),))
    old = races.race_name(ch)
    return commit(replace(ch, race_name=name), "set_race_name", "race name %r -> %r" % (old, name), {"name": name})
