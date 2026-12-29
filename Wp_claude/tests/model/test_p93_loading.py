"""Package 93 stage 2: every crossbow is loaded, by everybody; the number of actions is of the kind in its rule set; Rapid Reload
takes one action off (the numbers: RULES/combat.md "Loading"); Point Blank Shot is a switch at the attacks.
Run: python Wp_claude/tests/model/test_p93_loading.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.path.join(HERE, "..", "core"), ROOT]
from _runner import Suite  # noqa: E402

from wp.app import attack_rows, ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.model import weapon_props as wpr  # noqa: E402
from wp.model.character import Feat  # noqa: E402

S = Suite("test_p93_loading")
TMP = tempfile.mkdtemp(prefix="wp_p93l_")
N = [0]


def do(s, name, **kw):
    r = s.dispatch(name, **kw)
    assert r.ok, (name, r.reason, r.params)
    return r


def hero(rules, *weapons, feats=()):
    N[0] += 1
    s = Session(os.path.join(TMP, str(N[0]), "characters"), os.path.join(TMP, str(N[0]), "settings"))
    s.new("Shooter")
    do(s, "catalog_add", **ui_data.take_params(s, "mechanics", rules))
    for w in weapons:
        do(s, "catalog_add", kind="weapons", entry=next(e for e in cs.load_shipped("weapons").entries if e["id"] == w))
        do(s, "equip_hands", iid=s.character.items[-1].iid)
    for f in feats:
        do(s, "catalog_add", kind="feats", entry=next(e for e in cs.load_shipped("feats").entries if e["id"] == f))
    return s


def cost(s):
    return wpr.reload_cost(s.character, s.character.items[-1])


@S.case("table", "light: 1 in Godbound and Classic, 2 in Ranniag; hand 1, heavy 3; the crossbow of the shop Gacha 2; a bow and a dagger 0",
        (1, 1, 2, 1, 3, 2, 0, 0))
def _():
    return tuple(cost(hero(r, w)) for r, w in (("classic", "light_crossbow"), ("godbound", "light_crossbow"), ("ranniag", "light_crossbow"),
                 ("godbound", "gb_hand_crossbow"), ("godbound", "gb_heavy_crossbow"), ("ranniag", "gacha_crossbow"),
                 ("ranniag", "longbow"), ("classic", "dagger")))


@S.case("rapid", "Rapid Reload: light 1 -> 0, heavy 3 -> 2, light of Ranniag 2 -> 1; 0 = no question and no mark",
        (0, 2, 1, 0, False))
def _():
    out = [cost(hero(r, w, feats=("rapid_reload",))) for r, w in (("godbound", "light_crossbow"), ("godbound", "gb_heavy_crossbow"),
                                                                 ("ranniag", "light_crossbow"))]
    s = hero("godbound", "light_crossbow", feats=("rapid_reload",))
    do(s, "start_combat")
    row = attack_rows.rows(s)[0]
    do(s, "use_attack", rid=row["id"])
    return tuple(out) + (attack_rows.rows(s)[0]["reload"], s.character.items[-1].unloaded)


@S.case("limits", "an effect for one kind counts for it alone; never below 0; the number typed at the thing (4) - 1 = 3, a typed 0 stays 0",
        (0, 3, 0, 3, 0))
def _():
    out = []
    for w, kind, value in (("light_crossbow", "light_crossbow", -1), ("gb_heavy_crossbow", "light_crossbow", -1), ("gb_heavy_crossbow", None, -9)):
        s = hero("godbound", w)
        s.character = replace(s.character, feats=(Feat("own", effects=(Effect("reload", value, weapon=kind),)),))
        out.append(cost(s))
    s = hero("godbound", "light_crossbow", feats=("rapid_reload",))
    for n in (4, 0):
        out.append(wpr.reload_cost(s.character, replace(s.character.items[-1], reload=n)))
    return tuple(out)


@S.case("shot", "a hero without any group: the shot empties it, 1 action loads it, undo empties it again", (1, True, False, True))
def _():
    s = hero("classic", "light_crossbow")
    do(s, "start_combat")
    row = attack_rows.rows(s)[0]
    do(s, "use_attack", rid=row["id"])
    out = [row["reload"], s.character.items[-1].unloaded]
    do(s, "reload_weapon", iid=s.character.items[-1].iid)
    out.append(s.character.items[-1].unloaded)
    s.undo()
    return tuple(out + [s.character.items[-1].unloaded])


@S.case("needs", "Rapid Reload without a trained group warns and is taken for 50 more (queue task 60: a need that is not met): 250; with the group 200 and it says nothing", (True, True, False))
def _():
    s = hero("godbound", "light_crossbow")
    entry = next(e for e in cs.load_shipped("feats").entries if e["id"] == "rapid_reload")
    s.character = replace(s.character, training=1000)
    r = do(s, "catalog_buy", kind="feats", entry=entry)
    out = [any(w[0] == "feat_needs" for w in r.info.get("warnings", ())), s.character.training == 750]
    s.undo()
    do(s, "catalog_add", **ui_data.take_params(s, "weapon_groups", "gb_crossbows"))
    r = do(s, "catalog_buy", kind="feats", entry=entry)
    return tuple(out + ["warnings" in r.info or s.character.training != 800])


@S.case("point-blank", "Point Blank Shot: +1 to hit and +1 damage with the crossbow while it is on, nothing with a club in the hand; it stays on",
        ((0, 1, 1), (0, 0), True))
def _():
    s = hero("classic", "light_crossbow", feats=("point_blank_shot",))
    ch = s.character
    sid = next(x.sid for x in ch.statuses if x.strike)
    row = attack_rows.rows(s)[0]
    do(s, "activate_status", sid=sid)
    on = attack_rows.rows(s)[0]
    do(s, "start_combat")
    do(s, "use_attack", rid=on["id"])
    stays = next(x.active for x in s.character.statuses if x.sid == sid)
    from wp.model import strike as stk
    add = [x for x in stk.on(s.character) if x.sid == sid][0]
    c = hero("classic", "club", feats=("point_blank_shot",))
    a = attack_rows.rows(c)[0]
    do(c, "activate_status", sid=sid)
    b = attack_rows.rows(c)[0]
    return (0, on["to_hit"] - row["to_hit"], stk.number(add, "flat")), (0, b["to_hit"] - a["to_hit"]), stays


@S.case("whose", "in Godbound the technique of the bows and the feat of the same name say whose they are; alone the feat has its plain name",
        (True, True, True))
def _():
    from wp.model import maneuver_view as mv
    from wp.model import strike as stk
    s = hero("godbound", "gb_shortbow", feats=("point_blank_shot",))
    name = stk.switches(s.character)[0].name
    do(s, "catalog_add", **ui_data.take_params(s, "weapon_groups", "gb_bows"))
    twice = stk.switches(s.character)[0].name
    tech = [mv.view_one(s.character, m).name for m in s.character.maneuvers if m.name == name]
    return "(" not in name, twice == name + " (\u0447\u0435\u0440\u0442\u0430)", tech == [name + " (\u041b\u0443\u043a\u0438)"]


if __name__ == "__main__":
    sys.exit(S.run())
