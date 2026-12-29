"""Queue task 70, stage 4 points 1, 6 and the pair thing -> special attack of 9: a button gives a status, a growing number in words, a thing
brings a special attack. Numbers by hand. Run: python Wp_claude/tests/model/test_p99_gives.py"""
import os
import sys
import tempfile
from dataclasses import replace

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import create as cr  # noqa: E402
from wp.app import effect_text as et  # noqa: E402
from wp.app import grow_words as gw  # noqa: E402
from wp.app import own_things as ot  # noqa: E402
from wp.app import sharing  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.core import formula as fm  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402

S = Suite("test_p99_gives")
AC = {"target": "ac", "value": 2}
SPIN = {"id": "spin", "name": "Spin", "actions": 2, "cost_balance": 3, "special": {"damage_mode": "own", "extra_dice": "3d6"}}


def session():
    d = tempfile.mkdtemp()
    s = Session(os.path.join(d, "c"), os.path.join(d, "s"))
    s.new_player("hero")
    return s


def ok(r):
    assert r.ok, (r.reason, r.params)
    return r


def taken(s, kind, **fields):
    eid = ok(s.catalog_command(kind, "catalog_add_entry", fields=fields)).info["id"]
    ok(s.dispatch("catalog_add", **ui_data.take_params(s, kind, eid)))
    return eid


def tr(key, **params):
    return i18n.t(key, "ru", **params)


@S.case("self", "the button of an own ability puts its status on the hero: +2 AC for 3 rounds; before the press nothing", (0, 2, 3))
def _():
    s = session()
    base = dv.ac(s.character)
    fid = ok(s.dispatch("add_own_ability", title="Guard", mode="active", gives={"name": "Guarded", "rounds": 3, "effects": [AC]})).info["fid"]
    before = dv.ac(s.character) - base
    ok(s.dispatch("use_active", fid=fid, aid=fid))
    st = next(x for x in s.character.statuses if x.name == "Guarded")
    return before, dv.ac(s.character) - base, st.remaining


@S.case("others", "on somebody else: the timer and the text, no number of the hero changes", (0, "timer", 4, "blind", ()))
def _():
    s = session()
    base = dv.ac(s.character)
    fid = ok(s.dispatch("add_own_ability", title="Dust", mode="active", gives={"name": "Dust", "whom": "others", "rounds": 4, "effects": [AC], "text": "blind"})).info["fid"]
    ok(s.dispatch("use_active", fid=fid, aid=fid))
    st = next(x for x in s.character.statuses if x.name == "Dust")
    return dv.ac(s.character) - base, st.kind, st.remaining, st.note, st.effects


@S.case("entry", "the same as an entry of the catalog, with a price and without one; it follows its entry", ((1, 2), (1, 2), 5))
def _():
    s = session()
    base = dv.ac(s.character)
    out = []
    gives = {"name": "Shell", "rounds": 2, "effects": [AC]}
    for cost in ({"use_cost": {"resource": "charges"}, "usage": {"charges": 1, "recharge": "long_rest"}}, {}):
        eid = taken(s, "feats", name="Shell %d" % len(out), use_status=gives, **cost)
        f = next(x for x in s.character.feats if x.fid == eid)
        n = len(f.actives)
        ok(s.dispatch("use_active", fid=eid, aid=f.actives[0].aid))
        out.append((n, dv.ac(s.character) - base))
        s.dispatch("remove_status", sid=eid + "_press")
    ok(s.catalog_command("feats", "catalog_edit_entry", eid=eid, use_status=dict(gives, effects=[dict(AC, value=5)])))
    return out[0], out[1], int(next(x for x in s.character.statuses if x.sid == eid + "_press").effects[0].value)


@S.case("attack", "a special attack puts a status on somebody else: the timer only", (0, "timer", 2))
def _():
    s = session()
    base = dv.ac(s.character)
    ok(s.dispatch("add_maneuver", name="Trip", required_tags=("unarmed",),
                  special={"give_status": {"name": "Down", "whom": "others", "duration": "ticks", "full_ticks": 2, "effects": [AC]}}))
    ok(s.dispatch("use_maneuver", mid=s.character.maneuvers[-1].mid))
    st = next(x for x in s.character.statuses if x.name == "Down")
    return dv.ac(s.character) - base, st.kind, st.remaining


@S.case("grow", "from level 1 it is 1, from 5 it is 2, from 10 it is 3; +1 for every 4 BAB, at first 1; each is an ordinary formula and is read back; an "
        "unknown formula stays a text", ([1, 1, 2, 2, 3, 3], [1, 1, 2, 3], ((1, 1), (5, 2), (10, 3)), ("each", 1, "bab", 4), None, None))
def _():
    a, b = gw.steps(((1, 1), (5, 2), (10, 3))), gw.each(1, "bab", 4)
    return ([int(fm.evaluate(a, {"level": n})) for n in (1, 4, 5, 9, 10, 20)], [int(fm.evaluate(b, {"bab": n})) for n in (0, 3, 4, 9)],
            gw.read(a)[1], gw.read(b), gw.read("level + pain"), gw.read("5"))


@S.case("grow-words", "the list of effects says it in words", ("\u0441 1 \u0443\u0440\u043e\u0432\u043d\u044f +1, \u0441 5 \u0443\u0440\u043e\u0432\u043d\u044f +2", True))
def _():
    text = et.effect(tr, None, Effect("attack", "1 + bab / 4"))
    return gw.words(tr, "at(level, 1, 1, 1, 1, 2)"), "\u043a\u0430\u0436\u0434\u044b\u0435 4" in text and "bab" not in text


@S.case("thing", "a belt with a special attack: worn it is there, taken off it is gone, worn again its price and dice are the same",
        ([0, 1, 0, 1], ("Spin", 3, "3d6", 2)))
def _():
    s = session()
    taken(s, "items", name="Belt", slot="belt", maneuvers=[SPIN])
    iid = s.character.items[-1].iid

    def have():
        return sum(m.source == "item:" + iid for m in s.character.maneuvers)
    out = [have()]
    for cmd in ("equip_item", "unequip_item", "equip_item"):
        ok(s.dispatch(cmd, iid=iid))
        out.append(have())
    m = s.character.maneuvers[-1]
    return out, (m.name, m.cost_balance, m.special.extra_dice, m.actions)


@S.case("while-on", "only while activated: worn it is not there, activated it is, switched off it is gone", (0, 1, 0))
def _():
    s = session()
    taken(s, "items", name="Belt", slot="belt", maneuvers=[SPIN], maneuvers_on=True, activation_day=1)
    iid = s.character.items[-1].iid
    s.character = replace(s.character, spirit_current=5)
    out = []
    for cmd in ("equip_item", "activate_item", "deactivate_item"):
        ok(s.dispatch(cmd, iid=iid))
        out.append(sum(m.source == "item:" + iid for m in s.character.maneuvers))
    return tuple(out)


@S.case("base-buff", "a base buff brings it at once; it goes with the thing; the star of the player stays while it is there", (1, True, 0))
def _():
    s = session()
    eid = taken(s, "items", name="Blessing", base_buff=True, maneuvers=[SPIN])
    it = s.character.items[-1]
    n = len(s.character.maneuvers)
    mid = s.character.maneuvers[-1].mid
    ok(s.dispatch("set_favorite", kind="maneuver", oid=mid, on=True))
    ok(s.catalog_command("items", "catalog_edit_entry", eid=eid, text="new"))
    star = "maneuver:" + mid in s.character.favorites or any(m.favorite for m in s.character.maneuvers)
    ok(s.dispatch("remove_item", iid=it.iid))
    return n, star, len(s.character.maneuvers)


@S.case("code", "the code of a thing carries its special attack to a friend", ("3d6", False))
def _():
    a, b = session(), session()
    eid = ok(a.catalog_command("items", "catalog_add_entry", fields={"name": "Belt", "slot": "belt", "maneuvers": [SPIN]})).info["id"]
    ok(a.dispatch("catalog_add", **ui_data.take_params(a, "items", eid)))
    r = ok(sharing.import_code(b, sharing.item_code(a, a.character.items[-1].iid)))
    got = cr._entry(b, "items", r.info["id"])
    ok(b.dispatch("catalog_add", **ui_data.take_params(b, "items", r.info["id"])))
    return got["maneuvers"][0]["special"]["extra_dice"], bool(ot.stale(b))


if __name__ == "__main__":
    sys.exit(S.run())
