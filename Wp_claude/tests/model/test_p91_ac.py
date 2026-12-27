"""Package 91, point 3 (owner, 2026-12-25 20:18, 20:21; Q626 closed): the AC of a creature from every side. A creature loses
Dexterity and dodge from behind, flanked and flat-footed, unless its tick is off. Numbers by hand.
Run: python Wp_claude/tests/model/test_p91_ac.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))

from _runner import Suite  # noqa: E402
import class_kit as k  # noqa: E402

from wp.app import creature_view as cv  # noqa: E402
from wp.app import small_card as sc  # noqa: E402
from wp.catalog import store  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import summons as sm  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_p91_ac")
STATUSES = {e["id"]: e for e in store.load_shipped("statuses").entries}
CAT = {"name": "Cat", "hp_max": "10", "ac": "15", "touch": "14", "stats": {"dex": "16"}}


def tr(key, **kw):
    return i18n.t(key, "en", **kw)


def made(**more):
    return dispatch(Character(), "create_creature", fields=dict(CAT, **more)).state


def put(ch, sid):
    return dispatch(ch, "creature_apply_status", cid="cr1", entry=STATUSES[sid]).state


def ac(ch):
    """(front, side, behind, flat-footed, touch)."""
    d = sm.view(ch)["creatures"][0]["defence"]
    return d["ac_cells"]["2"], d["ac_cells"]["4"], d["ac_cells"]["8"], d["flat_footed"], d["touch"]


# AC 15 with Dex 16 (+3): behind and flat-footed 12; Dex 8 (-1): the penalty stays, 15; not known: 15 with a hint;
# written 13: 13; the side behind written 17: 17
@S.case("behind", "flat-footed not written = AC - Dex; a low Dex stays; Dex not known = the plain AC with the hint; written wins; a side by hand wins",
        [(15, 15, 12, 12, 14), (15, 15, 15, 15, 14), (15, 15, 15, 15, 14), (15, 15, 13, 13, 14), (15, 15, 17, 12, 14), (True, True, False)])
def _():
    kinds = [made(), made(stats={"dex": "8"}), made(stats={}), made(flat_footed="13"), made(ac_cells={"8": "17"})]
    return [ac(x) for x in kinds] + [tuple(sm.view(x)["creatures"][0]["defence"]["flat_known"] for x in kinds[:3])]


@S.case("states", "flanked: the flat-footed number on every side; with the tick off the full AC in every state",
        [(12, 12, 12, 12, 14), (15, 15, 15, 15, 14), (15, 15, 15, 15, 14)])
def _():
    return [ac(put(made(), "flanked")), ac(made(loses_dex=False)), ac(put(made(loses_dex=False), "flanked"))]


# +2 dodge of a status: 17 in front, 12 behind and flat-footed, touch 16; tick off: 17 everywhere; +1 deflection: everywhere
@S.case("dodge", "a dodge of a status is lost behind, a deflection is not", [(17, 17, 12, 12, 16), (17, 17, 17, 17, 16), (16, 16, 13, 13, 15)])
def _():
    from wp.core.effects import INFINITE, Effect, Status

    def with_(ch, btype, n):
        st = Status("x", "x", duration=INFINITE, effects=(Effect("ac", n, btype=btype),))
        return dispatch(ch, "creature_add_status", cid="cr1", status=st).state
    return [ac(with_(made(), "dodge", 2)), ac(with_(made(loses_dex=False), "dodge", 2)), ac(with_(made(), "deflection", 1))]


@S.case("ladder", "the hover of a side ends with the number of the side; the front has the dodge of its Dex, behind none; tick off: behind too",
        (True, True, False, True))
def _():
    b = sm.view(made())["creatures"][0]
    d = b["defence"]
    from wp.core import ac_layers as acl
    same = all(acl.ac_total(p) == d["ac_cells"][c] for c, p in d["ladders"].items())
    word, side = tr("ladder.layer.dodge"), lambda x, c: sc.plain(cv.side_tip(tr, x, c))
    return same, word in side(b, "2"), word in side(b, "8"), word in side(sm.view(made(loses_dex=False))["creatures"][0], "8")


@S.case("shipped", "Alpha at level 1 (14 + Dex 2): 16, behind and flat-footed 14, touch 12; the wolf 14 / 12; the fire elemental 16 everywhere",
        [(16, 16, 14, 14, 12), (14, 14, 12, 12, 12), (16, 16, 16, 16, 13)])
def _():
    ch = k.packed(k.hero(die=6, stats={"int": 16, "dex": 14}), "mekhanik_1")
    e = k.ABILITIES["mekh_alpha"]
    card = dict(e["creatures"][0])
    rows = {x["id"]: x for x in store.load_shipped("summon_templates").entries}
    return [ac(dispatch(ch, "create_creature", fields=card).state)] + [
        ac(dispatch(Character(), "summon_from_template", entry=rows[i]).state) for i in ("sample_wolf", "sample_elemental")]


@S.case("kept", "the tick goes with a template and stays in the card; an old card has it on", (False, True, True))
def _():
    ch = made(loses_dex=False)
    entry = sm.entry_of(ch.creatures[0])
    return sm.from_entry(entry).loses_dex, "loses_dex" not in sm.entry_of(made().creatures[0]), sm.from_entry({"name": "x"}).loses_dex


if __name__ == "__main__":
    sys.exit(S.run())
