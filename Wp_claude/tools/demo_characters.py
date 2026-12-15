"""Demo characters of the design packages (65, 66; UI/DESIGN_SYSTEM.md principle 10): the four data cases of the
wireframes and of the interface inventory. Built ONLY through the normal commands from the shipped catalogs (no new
rules, no file written; the texts are in demo_characters.json):
- clementine(): the owner's character (tests/characters/clementine.json);
- warrior(): a fighter without magic (class sample_fighter: no mana, no spells, no class pools);
- heavy(): Clementine with 10 more pools (12), 12 more statuses (combat and long ones), long names, a thing that gives
  a reroll;
- swift(): the warrior with an own status "actions +2, reactions +2" (the ordinary effects actions_max and reactions of
  RULES/combat.md): 5 actions and 3 reactions.
CASES = ((id, builder), ...). Run: python Wp_claude/tools/demo_characters.py  (prints a short summary of each)."""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.core import effects as ef  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import factory  # noqa: E402
from wp.model.character import Status  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

CLEM = os.path.join(ROOT, "Wp_claude", "tests", "characters", "clementine.json")
ROUNDS = 5                             # rounds of a demo status that lasts N rounds
POOL_BASE = 3                          # pool number i of the heavy character has the max POOL_BASE + i


def data():
    with io.open(os.path.join(HERE, "demo_characters.json"), encoding="utf-8") as f:
        return json.load(f)


def entry(kind, eid):
    """A shipped catalog entry by its id."""
    return {e["id"]: e for e in cs.load_shipped(kind).entries}[eid]


class _Run(object):
    """The character and its commands; a refused command raises (a demo step must never be skipped silently)."""

    def __init__(self, ch):
        self.ch = ch

    def __call__(self, command, **params):
        r = dispatch(self.ch, command, **params)
        self.ch = r.state
        return r


def clementine():
    return cio.load(CLEM)


def warrior():
    d = data()["warrior"]
    run = _Run(factory.new_character())
    run("set_character_name", name=d["name"])
    for name, base in d["abilities"].items():
        run("edit_ability", name=name, base=base)
    run("set_class", class_id=d["class_id"])
    for kind, eid in d["take"]:
        run("catalog_add", kind=kind, entry=entry(kind, eid))
    run("equip_item", iid=d["wear"])
    for iid in d["hold"]:
        run("equip_hands", iid=iid)
    run("edit_sheet", hp_current=dv.hp_max(run.ch))
    run("long_rest")
    return run.ch


def swift():
    d = data()["swift"]
    run = _Run(warrior())
    run("set_character_name", name=d["name"])
    st = Status(d["status"], sid=d["sid"], duration=ef.TICKS, remaining=ROUNDS,
                effects=tuple(ef.Effect(target, value) for target, value in d["effects"]))
    run("add_entry", collection="statuses", record=st)               # a new status is on at once
    return run.ch


def heavy():
    d = data()["heavy"]
    run = _Run(clementine())
    run("set_character_name", name=d["name"])
    for i, name in enumerate(d["pools"]):
        run("add_pool", name=name, max=POOL_BASE + i, current=1 + i)
    for kind, eid in d["take"]:
        run("catalog_add", kind=kind, entry=entry(kind, eid))
    own = [s.sid for s in run.ch.statuses]           # Clementine's own statuses stay off
    for eid in d["statuses"]:
        run("catalog_add", kind="statuses", entry=entry("statuses", eid))
    for s in run.ch.statuses:
        if s.sid not in own:
            run("activate_status", sid=s.sid, ticks=ROUNDS if s.duration == ef.TICKS else None)
    for name in d["drives"]:
        run("add_note", kind="drive", name=name)
    for kind, oid in d["favorites"]:
        run("set_favorite", kind=kind, oid=oid)
    return run.ch


CASES = (("clementine", clementine), ("warrior", warrior), ("heavy", heavy), ("swift", swift))


def main():
    for cid, make in CASES:
        ch = make()
        print("%-10s pools %d, statuses %d (on %d), spells %d, mana max %d, reactions %d" % (
            cid, len(ch.pools), len(ch.statuses), sum(1 for s in ch.statuses if s.active), len(ch.spells),
            dv.mana_pool(ch).max, dv.reactions(ch)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
