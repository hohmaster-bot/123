"""Package 88 C8, D1-D3: both classes from the creation at level 1, 3 and 6, the free choices of the Rejndzher in the draft; the owner's own
test character; a switch of the rule set there and back. Numbers by hand from the documents of the owner and the package.
Run: python Wp_claude/tests/model/test_p88c.py"""
import os
import sys
import tempfile
from dataclasses import fields, replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import creation as cr  # noqa: E402
from wp.app import creation_view as cv  # noqa: E402
from wp.app import template_data as td  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.creation_session import DraftSession  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import mastery as mst  # noqa: E402

S = Suite("test_p88c")
TMP = tempfile.mkdtemp(prefix="wp_p88c_")
USER = os.path.join(TMP, "user")


def draft(cid, level=1, scores=None, training=None, rules="godbound"):
    d = cr.new_draft(rules, "X")
    d["level"] = level
    d["scores"].update(scores or {})
    if training is not None:
        d["training"] = training
    s = DraftSession(Session(tempfile.mkdtemp(dir=TMP), USER), d)
    s.set_class(cid)
    assert not s.built.failed, s.built.failed
    return s


def prof(s):
    ch = s.character
    n = ch.professionalism + 1
    r = s.dispatch("pack_buy", **ui_data.take_params(s, "packs", "%s_prof_%d" % (ch.class_id, n)))
    assert r.ok, (r.reason, r.params)


def ids(s):
    return sorted(f.fid for f in s.character.feats if f.source.startswith("class:"))


def option(s, head, oid):
    command, params = cv.option_command(s, oid)
    r = s.dispatch(command, of=head, **params)
    assert r.ok, (oid, r.reason, r.params)


def easy(s, tid="reind_prof1", key="group", n=0):
    row = next(r for r in td.asks(s) if r["tid"] == tid and r["key"] == key)
    return row["options"][n][0]


def level(s, gid):
    return mst.level(s.character, gid)


@S.case("skaut", "the abilities by level: 1, 3, 6; the instincts allowed: 0, 1, 2; the pace at most level + 1", (
    ["skaut_pace", "skaut_pressing"], ["skaut_blood", "skaut_haste", "skaut_pace", "skaut_pressing"], [0, 1, 2], [2, 4, 7]))
def _():
    from wp.model import pool_view as pv
    made = [draft("skaut", n) for n in (1, 3, 6)]
    allowed = [next(a for g, a, _o in cv.class_groups(s, "skaut") if g == "skaut_instincts") for s in made]
    return ids(made[0]), ids(made[2]), allowed, [pv.max_of(s.character, s.character.pools[0]) for s in made]


@S.case("instinct", "an instinct taken in the draft: initiative +4", 4)
def _():
    s = draft("skaut", 2)
    was = dv.total(s.character, "initiative")
    option(s, "class:skaut", "skaut_inst_raid")
    return dv.total(s.character, "initiative") - was


@S.case("ranger", "the abilities by level: 1, 3, 6 (with the feat Endurance); styles allowed 0, 1, 2; mana 0, 0, 3", (4, 7, 10, [0, 1, 2], [0, 0, 3]))
def _():
    made = [draft("reindzher", n) for n in (1, 3, 6)]
    allowed = [next(a for g, a, _o in cv.class_groups(s, "reindzher") if g == "reind_style") for s in made]
    return tuple(len(ids(s)) for s in made) + (allowed, [dv.mana_pool(s.character).max for s in made])


@S.case("choices", "a professionalism in the draft: 3 free choices are open, they are chosen, saved with the draft and stand on the hero", (
    3, 0, 4, "light", "advanced", True))
def _():
    from wp.model import grades
    from wp.model import template as tpl
    s = draft("reindzher", 1, training=1000)
    prof(s)
    left = len(td.missing(s))
    gid = easy(s)
    for key, value in (("group", gid), ("gear", "armor"), ("skills", "stealth")):
        r = s.choose_template("reind_prof1", key, value)
        assert r.ok, (key, r.reason, r.params)
    again = DraftSession(Session(tempfile.mkdtemp(dir=TMP), USER), cr.load_text(cr.dump_text(s.draft))) if hasattr(cr, "dump_text") else s
    again.rebuild()
    return (left, len(td.missing(s)), level(s, gid), grades.armor(s.character), dict(tpl.skill_tiers(s.character)).get("stealth"),
            level(again, gid) == 4 and not again.built.failed)


@S.case("style", "the style of level 2 in the draft: a feat without its conditions, then four steps of mastery: 3 + 1", (True, (3, 1)))
def _():
    s = draft("reindzher", 5)
    option(s, "class:reindzher", "reind_style_feat")
    feat = next(r for r in td.asks(s) if r["tid"] == "reind_style_feat")
    s.choose_template("reind_style_feat", "feat", feat["options"][0][0])
    got = any(f.fid == feat["options"][0][0] for f in s.character.feats)
    option(s, "class:reindzher", "reind_style_mastery")
    a, b = easy(s, "reind_style_mastery", "step1", 0), easy(s, "reind_style_mastery", "step1", 1)
    for n, g in ((1, a), (2, a), (3, a), (4, b)):
        r = s.choose_template("reind_style_mastery", "step%d" % n, g)
        assert r.ok, (r.reason, r.params)
    return got, (level(s, a), level(s, b))


@S.case("owner", "the test character of the owner: a survived Ankalian, Tilahun full-blooded, a knight Vindicator, Rejndzher 1, professionalism 1: "
        "strength 20 + 2, experience -2200, a group: the order gives Specialist 2 = 6, the professionalism +2 = 8", (22, -2200, True, 8, []))
def _():
    from wp.catalog import store
    data = store.load_shipped("templates").entries
    tier = lambda tid, price: next(t["id"] for e in data if e["id"] == tid for t in e["tiers"] if t["experience"] == price)
    s = draft("reindzher", 1, training=1000)
    s.set_race("ankalian_survivor")
    s.set_template("family", "gb_tilahun", tier("gb_tilahun", -1400))
    s.set_template("order", "gb_vindicators", tier("gb_vindicators", -800))
    prof(s)
    ask = next(r for r in td.asks(s) if r["tid"].startswith("gb_") and r["kind"] == "weapon_group")
    gid = ask["options"][0][0]
    assert s.choose_template(ask["tid"], ask["key"], gid).ok
    assert s.choose_template("reind_prof1", "group", gid).ok
    return (dv.ability_current(s.character, "str"), td.experience(s), bool(s.character.class_id), level(s, gid), list(s.built.failed))


def played(s, **fields):
    out = Session(tempfile.mkdtemp(dir=TMP), USER)
    out.new_player("hero")
    out.character = replace(s.character, balance_bonus=20, balance_current=20, **fields)
    return out


def rules(s, mid):
    s.set_editor_mode(True)
    r = s.dispatch("catalog_add", **ui_data.take_params(s, "mechanics", mid))
    assert r.ok, (r.reason, r.params)
    s.set_editor_mode(False)


def same(a, b):
    return [f.name for f in fields(a) if f.name not in ("log", "log_seq") and getattr(a, f.name) != getattr(b, f.name)]


def go(s, name, **params):
    r = s.dispatch(name, **params)
    assert r.ok, (name, r.reason, r.params)


@S.case("rules-skaut", "D2: pace 3 and a status, Godbound - Ranniag - Godbound: every field is equal; under Ranniag the pace grows by a movement",
        ([], 4))
def _():
    s = played(draft("skaut", 4))
    go(s, "start_combat")
    go(s, "adjust_value", resource="pool:skaut_pace", delta=4)
    go(s, "use_active", fid="skaut_pace", aid="impulse")
    was = s.character
    rules(s, "ranniag")
    rules(s, "godbound")
    back = same(was, s.character)
    rules(s, "ranniag")
    go(s, "move")
    return back, s.character.pools[0].current


@S.case("rules-ranger", "D2: a mode and an enemy on: there and back equal; under Ranniag the enemy still gives +2 and goes off", ([], 2))
def _():
    d = draft("reindzher", 1, training=1000)
    prof(d)
    s = played(d)
    go(s, "use_active", fid="reind_focus", aid="clash")
    go(s, "start_combat")
    base = dv.total(s.character, "attack")
    go(s, "use_active", fid="reind_foe", aid="foe")
    was = s.character
    rules(s, "ranniag")
    rules(s, "godbound")
    back = same(was, s.character)
    rules(s, "ranniag")
    on = dv.total(s.character, "attack")
    go(s, "use_active", fid="reind_foe", aid="foe")
    assert dv.total(s.character, "attack") == base
    return back, on - base


if __name__ == "__main__":
    sys.exit(S.run())
