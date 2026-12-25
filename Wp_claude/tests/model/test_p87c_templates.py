"""Package 87C parts G, S, T (RULES/creation.md "Templates", RULES/weapons.md "A group as a gift"): the families and the orders of
Godbound. Every expected number is made by hand from the document of the owner (RULES/classes_src/ankaliya.txt) and the package.
Run: python Wp_claude/tests/model/test_p87c_templates.py"""
import io
import json
import os
import re
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.path.join(HERE, "..", "core"), ROOT]
from _runner import Suite  # noqa: E402

from wp.app import creation as cr  # noqa: E402
from wp.app import template_data as td  # noqa: E402
from wp.app.creation_session import DraftSession  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.commands import action_cmds, reaction_cmds  # noqa: E402
from wp.core import injuries as inj  # noqa: E402
from wp.core.effects import Effect, Status  # noqa: E402
from wp.model import body_view, derived_view as dv  # noqa: E402
from wp.model import group_gift as gg  # noqa: E402
from wp.model import grades, mastery as mst  # noqa: E402
from wp.model import stance_view as stv  # noqa: E402
from wp.rules_data import rules as rd  # noqa: E402

S = Suite("test_p87c_templates")
TMP = tempfile.mkdtemp(prefix="wp_p87c_")
USER = os.path.join(TMP, "user")
DATA = json.load(io.open(os.path.join(ROOT, "wp", "catalog", "data", "templates__godbound.json"), encoding="utf-8"))["entries"]
os.makedirs(os.path.join(USER, "catalogs"))
with io.open(os.path.join(USER, "catalogs", "weapon_groups.json"), "w", encoding="utf-8") as _f:
    json.dump({"kind": "weapon_groups", "format": 1, "title": "mine", "counter": 0, "retired": [], "meta": {}, "source": "mine", "entries": [
        {"id": g, "name": g, "scale": 1, "difficulty": 2, "parents": []} for g in ("axes", "swords")]}, _f)


def draft(family="", ftier="", order="", otier="", picks=(), level=1, scores=None, rules="godbound"):
    real = Session(tempfile.mkdtemp(dir=TMP), USER)
    d = cr.new_draft(rules, "X")
    d["level"] = level
    d["scores"].update(scores or {})
    s = DraftSession(real, d)
    if family:
        s.set_template("family", "gb_" + family, ftier)
    if order:
        s.set_template("order", "gb_" + order, otier)
    for tid, key, value in picks:
        r = s.choose_template("gb_" + tid, key, value)
        assert r.ok, (tid, key, value, r.reason, r.params)
    return s


def play(s, **fields):
    """The hero of a draft, in a session of his own."""
    out = Session(tempfile.mkdtemp(dir=TMP), USER)
    out.new_player("hero")
    out.character = replace(s.character, **fields)
    return out


def press(s, fid, aid="go", **more):
    r = s.dispatch("use_active", fid="gb_" + fid, aid=aid, **more)
    return "ok" if r.ok else r.reason


def on(s, sid):
    return any(x.sid == "gb_" + sid and x.active for x in s.character.statuses)


def feat(s, fid):
    return next(f for f in s.character.feats if f.fid == fid)


def level(s, gid):
    with rd.using(s.character):
        return mst.level(s.character, gid)


# ------------------------------------------------------------------ the text and the prices
@S.case("text", "every line of the document (but its headings) stands in the catalog", [])
def _():
    norm = lambda x: re.sub(r"\W+", "", x).lower()
    all_ = norm(json.dumps(json.load(io.open(os.path.join(ROOT, "wp", "catalog", "data", "templates__godbound.json"), encoding="utf-8")),
                           ensure_ascii=False).replace("\\n", " "))
    lines = io.open(os.path.join(ROOT, "Wp_claude", "RULES", "classes_src", "ankaliya.txt"), encoding="utf-8").read().split("\n")
    heads = ("##", "\u041f\u043e\u043b\u0443\u043a\u0440\u043e\u0432\u043a\u0438 \u043f\u043e\u043b\u0443\u0447\u0430\u044e\u0442", "\u041f\u043e\u043b\u043d\u043e\u043a\u0440\u043e\u0432\u043d\u044b\u0435")
    return [x for x in lines if x and not x.startswith(heads) and norm(re.sub(r"^[^:.]{2,40}:\s*", "", x)) not in all_]


@S.case("prices", "a family: 0 / -700 / -1400, an order: -400 / -800 / -1300, Purganists 0; 5 families and 7 orders",
        (5, 7, {(0, -700, -1400)}, {(-400, -800, -1300), (0,)}))
def _():
    of = {g: [e for e in DATA if e["group"] == g] for g in ("family", "order")}
    tiers = lambda g: {tuple(t["experience"] for t in e["tiers"]) for e in of[g]}
    return len(of["family"]), len(of["order"]), tiers("family"), tiers("order")


@S.case("all", "every family and order at every tier is built without a refusal and its experience stands at the start", [])
def _():
    out, s = [], draft()
    for e in DATA:
        for t in e["tiers"]:
            s.set_template(e["group"], e["id"], t["id"])
            if s.built.failed or td.experience(s) != t["experience"]:
                out.append((e["id"], t["id"], s.built.failed, td.experience(s)))
        s.set_template(e["group"], "")
    return out


# ------------------------------------------------------------------ scores, size, load
@S.case("score", "G3: base 14, Tilahun Str 20, the race +2 -> 22; a base of 21 stays 21 (+2 = 23); the skills +8, the size Large, load 20 / 30 + Str 6",
        (22, 23, "large", -1, 8, 260, 360))
def _():
    s = draft("tilahun", "full", scores={"str": 14})
    high = draft("tilahun", "full", scores={"str": 21})
    race = lambda x: replace(x.character, abilities=dict(x.character.abilities, str=replace(x.character.abilities["str"], bonuses=(("race", 2),))))
    ch = race(s)
    with rd.using(ch):
        from wp.model import load_view as lv
        from wp.model import sheet_targets as stg
        from wp.core import derived as cdv
        light, heavy = cdv.load_thresholds_l(lv.shift(ch), *lv.bases(ch))
        return (dv.ability_current(ch, "str"), dv.ability_current(race(high), "str"), body_view.size(ch), dv.size_mod(ch),
                stg.value(ch, "cmb"), light, heavy)


@S.case("limit", "G4 Henok: Cha 15 counts as 12 everywhere: score 12, modifier +1, spirit as with 12; the sum stands in the sources", (12, 1, True))
def _():
    a, b = draft("henok", "half", scores={"cha": 15}).character, draft(scores={"cha": 12}).character
    with rd.using(a):
        return dv.ability_current(a, "cha"), dv.ability_mod(a, "cha"), dv.spirit_max(a) == dv.spirit_max(b)


@S.case("henok", "HP +3 a level: level 4 -> +12", 12)
def _():
    from wp.model import sheet_targets as stg
    ch = draft("henok", "half", level=4).character
    with rd.using(ch):
        return stg.value(ch, "hp_max")


# ------------------------------------------------------------------ a weapon group as a gift
@S.case("gift", "G5: 0 -> 4; Skilled 4 -> 6; 6 -> 8; Expert 1 (8) +2 up to 9 -> 9; 10 stays with the limit 9; at 8 (Alazar): 0 -> 8",
        (4, 6, 8, 9, 10, 8))
def _():
    return (gg.steps(0), 4 + gg.steps(4), 6 + gg.steps(6), 8 + gg.steps(8, upto=9), 10 + gg.steps(10, upto=9), gg.steps(0, 8))


@S.case("group", "the group of an order: squire 4, knight 6, master 9; another group: the first goes back to 0", (4, 6, 9, 0, 9))
def _():
    s = draft("", "", "vindicators", "squire", [("vindicators", "group", "axes")])
    a = level(s, "axes")
    s.set_template("order", "gb_vindicators", "knight")
    b = level(s, "axes")
    s.set_template("order", "gb_vindicators", "master")
    c = level(s, "axes")
    s.choose_template("gb_vindicators", "group", "swords")
    return a, b, c, level(s, "axes") if mst.node(s.character, "axes") else 0, level(s, "swords")


@S.case("same", "the tier and the family there and back: the same draft and the same hero", (True, True))
def _():
    s = draft("tilahun", "full", "vindicators", "knight", [("vindicators", "group", "axes")])
    was, d = s.character, json.dumps(s.draft, sort_keys=True)
    s.set_template("family", "gb_senay", "half")
    s.set_template("order", "gb_vindicators", "master")
    s.set_template("family", "gb_tilahun", "full")
    s.set_template("order", "gb_vindicators", "knight")
    strip = lambda ch: replace(ch, log=(), log_seq=0)
    return json.dumps(s.draft, sort_keys=True) == d, strip(s.character) == strip(was)


@S.case("sum", "Tilahun full + a knight: -1400 - 800 = -2200", -2200)
def _():
    return td.experience(draft("tilahun", "full", "pavians", "knight"))


@S.case("rules", "a template chosen, then Ranniag: nothing given, nothing paid, the choice stays and works again after the way back", (0, 0, 1, -1400))
def _():
    s = draft("kalay", "full")
    s.change(rules="ranniag")
    away = td.experience(s), len(s.character.templates)
    s.change(rules="godbound")
    return away + (len(s.character.templates), td.experience(s))


@S.case("armor", "a squire: light armor and heavy shields; a knight medium; a master heavy; Invidiants none", [("light", "heavy"), ("medium", "heavy"), ("heavy", "heavy"), ("none", "none")])
def _():
    out = []
    for o, t in (("pavians", "squire"), ("pavians", "knight"), ("pavians", "master"), ("invidiants", "master")):
        ch = draft(order=o, otier=t).character
        with rd.using(ch):
            out.append((grades.armor(ch), grades.shield(ch)))
    return out


@S.case("skills", "Invidiants: 4 advanced skills and 2 named ones; the knight: Bluff and Disguise specialized",
        ("advanced", "specialized", True, True))
def _():
    from wp.model import ability_choice as ach
    tiers = lambda s: {x.name: x.tier for x in ach.skills(s.character)}
    a, b = tiers(draft(order="invidiants", otier="squire")), tiers(draft(order="invidiants", otier="knight"))
    names = [n for n in a if n.startswith(("craft_3:", "acting:"))]
    return a["bluff"], b["bluff"], len(names) == 2, all(a[n] == "advanced" for n in names)


# ------------------------------------------------------------------ the Alazar
def alazar():
    s = draft("alazar", "full", picks=[("alazar", "group", "axes")])
    return play(s, spirit_current=20)


@S.case("alazar", "the group at 8, Finesse, Dex 18; not thirsty at first", (8, True, 18, False))
def _():
    s = alazar()
    return level(s, "axes"), any(f.fid == "finesse_training" for f in s.character.feats), s.character.abilities["dex"].base, on(s, "alazar_thirsty")


@S.case("cycles", "three cycles: drank -> no thirst, the mark is off; did not -> thirst (group 0, a button refuses, Dex 18 and the bite stay); drank late -> gone at once",
        ((False, False), (True, 0, "ability_asleep", 18, True), (False, 8, "ok")))
def _():
    s = alazar()
    press(s, "alazar_thirst", "drink")
    s.dispatch("end_cycle")
    first = on(s, "alazar_thirsty"), on(s, "alazar_fed")
    s.dispatch("end_cycle")
    second = (on(s, "alazar_thirsty"), level(s, "axes"), press(s, "alazar_precision"), s.character.abilities["dex"].base,
              stv.reached(s.character, feat(s, "gb_alazar_thirst")))
    press(s, "alazar_thirst", "drink")
    return first, second, (on(s, "alazar_thirsty"), level(s, "axes"), press(s, "alazar_precision"))


@S.case("faster", "Faster than fate: 8 spirit and one of this combat; the second time refused, nothing paid", ("ok", 12, False, 12))
def _():
    s = alazar()
    s.dispatch("start_combat")
    a = press(s, "alazar_faster")
    left = s.character.spirit_current
    return a, left, press(s, "alazar_faster") == "ok", s.character.spirit_current


# ------------------------------------------------------------------ the hymn
@S.case("hymn", "one action to begin (3 -> 2 left this round), +2 sacred; the next round begins with 2; off -> 3 again next round; the end of the combat takes it off",
        (2, 2, 3, False))
def _():
    s = play(draft(order="glorificants", otier="knight"))
    s.dispatch("start_combat")
    press(s, "glor_hymn", "sing")
    a = action_cmds.actions_current(s.character)
    s.dispatch("tick")
    b = action_cmds.actions_current(s.character)
    press(s, "glor_hymn", "sing")
    s.dispatch("tick")
    c = action_cmds.actions_current(s.character)
    press(s, "glor_hymn", "sing")
    s.dispatch("end_combat")
    return a, b, c, on(s, "glor_hymn")


@S.case("hymn-hit", "4 HP lost under the hymn: DC 10 + 4 = 14; broken -> the hymn goes in the same undo", (("reminder.concentration", 14), False, True))
def _():
    s = play(draft(order="glorificants", otier="knight"), hp_current=9)
    s.dispatch("start_combat")
    press(s, "glor_hymn", "sing")
    said = []
    s.ask_focus = lambda name, dc: said.append(dc) or True
    before = s.character
    r = s.dispatch("take_hit", rows=((4,),))
    note = next(k for k, _v in r.info["reminders"] if k == "reminder.concentration")
    gone = on(s, "glor_hymn")
    s.undo()
    return (note, said[0]), gone, s.character.hp_current == before.hp_current and on(s, "glor_hymn")


# ------------------------------------------------------------------ back, injuries, items, half
@S.case("back", "I will survive this: 6 spirit and a reaction; the hit of this round is taken back with its balance; one undo brings both back",
        ("ok", True, True, 4, 1, True))
def _():
    s = play(draft("henok", "full"), spirit_current=10, hp_current=12)
    s.dispatch("start_combat")
    was = s.character
    s.dispatch("take_hit", rows=((5,),))
    hurt = s.character
    lid = s.round_hits()[0].lid
    r = s.take_back(lid, fid="gb_henok_survive", aid="go")
    now = s.character
    spent = reaction_cmds.reactions_current(was) - reaction_cmds.reactions_current(now)
    s.undo()
    return ("ok" if r.ok else r.reason, now.hp_current == was.hp_current, now.balance_current == was.balance_current, now.spirit_current, spent,
            (s.character.hp_current, s.character.spirit_current) == (hurt.hp_current, hurt.spirit_current))


@S.case("injury", "halved: -4 counts as -2, only once; not felt: nothing until the end of the cycle", (-2, "press_no_injury", 0, -2))
def _():
    from wp.core.injuries import Injury
    from wp.model import sheet_targets as stg
    one = Injury("leg", "light", 5, jid="j1", effects=(Effect("initiative", -4),))
    s = play(draft(order="surcessants", otier="master"), injuries=(one,))
    val = lambda: sum(e.value for j in s.character.injuries for e in inj.acting(j))
    press(s, "sur_medic")
    a, again = val(), press(s, "sur_medic")
    press(s, "sur_health")
    b = val()
    s.dispatch("end_cycle")
    return a, again, b, val()


@S.case("activation", "Pavians: an activation of 5 costs 2, of 2 costs 1; a consumable nothing", (2, 1, 0))
def _():
    from wp.commands.gear_cmds import activation_spirit
    from wp.model.character import Item
    ch = draft(order="pavians", otier="knight").character
    with rd.using(ch):
        return tuple(activation_spirit(ch, Item("i", "x", activation_day=n, consumable=c), "day") for n, c in ((5, False), (2, False), (5, True)))


@S.case("half", "Vindicators: 9 of an undead by half = 4 HP", 4)
def _():
    s = play(draft(order="vindicators", otier="master"), hp_current=20)
    r = s.dispatch("take_hit", rows=((9,),), half=True)
    return r.info["report"].hp_loss


@S.case("clean", "People's hero: every negative status off, a picked one stays", (["b"], ["a", "b"]))
def _():
    bad = lambda n: Status(n, sid=n, kind="debuff", active=True)
    s = play(draft(order="pavians", otier="master"))
    s.character = replace(s.character, statuses=s.character.statuses + (bad("a"), bad("b")))
    press(s, "pav_hero", "clean", choice="a")
    left = [x.sid for x in s.character.statuses if x.active and x.kind == "debuff"]
    s.undo()
    return left, [x.sid for x in s.character.statuses if x.active and x.kind == "debuff"]


@S.case("shield", "an attack with a shield in a combat: no shield bonus until the next round", (1, 0, 1))
def _():
    from wp.app import ui_data
    s = play(draft())
    s.dispatch("catalog_add", **ui_data.take_params(s, "armor_shields", "gb_light_wooden_shield"))
    iid = s.character.items[-1].iid
    assert s.dispatch("equip_hands", iid=iid).ok
    assert s.dispatch("add_attack", iid=iid).ok            # a shield gets its attack by hand
    s.dispatch("start_combat")

    def bonus():
        with rd.using(s.character):
            return dv.ac_input(s.character).shield
    from wp.model import records as rec
    a = bonus()
    rid = next(r.rid for r in rec.records(s.character) + rec.visible(s.character) if r.item == iid)
    assert s.dispatch("use_attack", rid=rid).ok
    b = bonus()
    s.dispatch("tick")
    return a, b, bonus()


@S.case("editor", "in the running game a template needs the editor mode; dropped: experience, abilities, score as before", ("editor_mode_needed", 0, 0, 10))
def _():
    s = play(draft("kalay", "full"))
    r = s.dispatch("drop_template", tid="gb_kalay")
    s.set_editor_mode(True)
    s.dispatch("drop_template", tid="gb_kalay")
    return r.reason, td.experience(s), len([f for f in s.character.feats if f.source.startswith("template:")]), s.character.abilities["wis"].base


@S.case("saved", "saved, closed, opened: the same hero", True)
def _():
    s = play(draft("alazar", "full", "invidiants", "master", [("alazar", "group", "axes"), ("invidiants", "group", "swords")]))
    was = replace(s.character, log=(), log_seq=0)
    s.save()
    s.open("hero")
    return replace(s.character, log=(), log_seq=0) == was


if __name__ == "__main__":
    sys.exit(S.run())
