"""Package 82 A (RULES/creation.md, ARCH/creation.md): a draft is a list of choices; the built character is the
character the same commands make one by one. Run: python Wp_claude/tests/core/test_p82_creation.py"""
import dataclasses
import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
from _runner import Suite  # noqa: E402

from wp.app import creation as cr  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.creation_session import DraftSession  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.core import damage  # noqa: E402,F401

S = Suite("test_p82_creation")
TMP = tempfile.mkdtemp(prefix="wp_p82_")
REAL = Session(os.path.join(TMP, "characters"), os.path.join(TMP, "user"))
SKIPPED = ("log", "log_seq")          # the journal carries the order and the time of the commands


def differ(a, b):
    return [f.name for f in dataclasses.fields(a) if f.name not in SKIPPED and getattr(a, f.name) != getattr(b, f.name)]


def by_hand(commands):
    """The same character made as a player makes it: a new one, then every command by its own."""
    s = Session(tempfile.mkdtemp(dir=TMP), os.path.join(TMP, "user"))
    s.new_player("x")
    for name, params in commands:
        if name == "start_card":               # package 93 5.3: the fist of Ranniag in the place of the common one
            old = next(i.iid for i in s.character.items if i.wkind == "unarmed_combat")
            params = dict(params, iid=old)
        done = s.dispatch(name, **params)
        assert done.ok, (name, done.reason, done.params)
    return s


def take(kind, eid):
    got = ui_data.take_params(REAL, kind, eid)
    assert got is not None, (kind, eid)
    return got


def scores(d, **values):
    d["scores"].update(values)


def set_scores(**values):
    out = {a: 10 for a in ("str", "dex", "con", "int", "wis", "cha")}
    out.update(values)
    return [("edit_ability", {"name": a, "base": v}) for a, v in out.items()]


# ------------------------------------------------------------------ three drafts

RN_FIST = ("start_card", {k: v for k, v in take("weapons", "rn_unarmed").items() if k in ("entry", "levels")})


def ragmal_wizard():
    d = cr.new_draft("ranniag", "Lin")
    scores(d, con=15, int=16)
    d["race"]["id"], d["class"]["id"] = "ragmal", "volshebnik"
    s = DraftSession(REAL, d)
    for name, params in (("buy_ability", {"name": "con"}), ("buy_skill_rank", {"name": "perception"}),
                         ("buy_language", {"title": "Dwarf"}), ("learn_spell", {"name": "Zap", "circle": 1})):
        assert s.dispatch(name, **params).ok, name
    spid = s.character.spells[0].spid
    assert s.dispatch("buy_spell_upgrade", spid=spid, name="Wide").ok
    return s


def ragmal_wizard_hand():
    cmds = [("catalog_add", take("mechanics", "ranniag")), RN_FIST, ("set_character_name", {"name": "Lin"})]
    cmds += set_scores(con=15, int=16)
    cmds += [("pack_add", take("packs", "ragmal")),
             ("set_class", {"class_id": "volshebnik", "catalog": {"volshebnik": take("classes", "volshebnik")["entry"]}}),
             ("pack_add", take("packs", "volshebnik_1")), ("edit_sheet", {"training": 1000}), ("set_money", {"value": 20}),
             ("buy_ability", {"name": "con"}), ("buy_skill_rank", {"name": "perception"}),
             ("buy_language", {"title": "Dwarf"}), ("learn_spell", {"name": "Zap", "circle": 1})]
    s = by_hand(cmds)
    s.dispatch("buy_spell_upgrade", spid=s.character.spells[0].spid, name="Wide")
    return s


def mordon():
    d = cr.new_draft("ranniag", "Mor")
    d["race"]["id"], d["class"]["id"] = "mordon", "otstupnik"
    s = DraftSession(REAL, d)
    assert s.dispatch("set_ability_choice", fid="mordon_stats", value="con", of="race:mordon").ok
    assert s.dispatch("catalog_add", **dict(take("race_abilities", "wall_of_bones"), of="race:mordon")).ok
    assert s.dispatch("buy_weapon_grade", wid="unarmed_combat").ok
    return s


def mordon_hand():
    cmds = [("catalog_add", take("mechanics", "ranniag")), RN_FIST, ("set_character_name", {"name": "Mor"})]
    cmds += set_scores()
    cmds += [("pack_add", take("packs", "mordon")),
             ("set_class", {"class_id": "otstupnik", "catalog": {"otstupnik": take("classes", "otstupnik")["entry"]}}),
             ("pack_add", take("packs", "otstupnik_1")), ("edit_sheet", {"training": 1000}), ("set_money", {"value": 20}),
             ("set_ability_choice", {"fid": "mordon_stats", "value": "con"}),
             ("catalog_add", take("race_abilities", "wall_of_bones")), ("buy_weapon_grade", {"wid": "unarmed_combat"})]
    return by_hand(cmds)


def own_class():
    d = cr.new_draft("classic", "Own")
    scores(d, str=14)
    d["class"] = {"id": "own_class", "own": {"name": "Warden", "hit_die": 12, "bab": 1, "fort": 2, "ref": 0, "will": 0}}
    d["level"], d["hp_rolls"] = 3, [7, 5]
    s = DraftSession(REAL, d)
    assert s.dispatch("buy_hp").ok and s.dispatch("buy_shield_grade").ok
    return s


def own_class_hand():
    cmds = [("catalog_add", take("mechanics", "classic")), ("set_character_name", {"name": "Own"})]
    cmds += set_scores(str=14)
    cmds += [("set_own_class", {"name": "Warden"}), ("set_class_numbers", {"bab": 1, "fort": 2, "ref": 0, "will": 0}),
             ("edit_sheet", {"hit_die": 12}), ("edit_sheet", {"hp_rolls": (12,)}),
             ("edit_sheet", {"level": 3, "hp_rolls": (12, 7, 5)}), ("edit_sheet", {"training": 1000}),
             ("buy_hp", {}), ("buy_shield_grade", {})]
    return by_hand(cmds)


@S.case("P82-A1", "A5: Ragmal wizard = the same commands one by one", [])
def same_wizard():
    return differ(ragmal_wizard().character, ragmal_wizard_hand().character)


@S.case("P82-A2", "A5: Mordon warlock with a history = step by step", [])
def same_mordon():
    return differ(mordon().character, mordon_hand().character)


@S.case("P82-A3", "A5: Classic, own class, level 3 = step by step", [])
def same_own():
    return differ(own_class().character, own_class_hand().character)


@S.case("P82-A4", "A2: another race and back = the same character", [])
def race_back():
    s = mordon()
    before = s.character
    s.set_race("azana")
    assert differ(before, s.character), "the race did not change"
    s.set_race("mordon")
    return differ(before, s.character)


@S.case("P82-A5", "A2: the choices of the other race stay, marked, and cost nothing",
        ([("creation_other_race", 0), ("creation_other_race", 0)], True))
def other_race():
    s = mordon()
    s.set_race("azana")
    out = [(r.reason, r.cost) for k, r in s.built.results.items() if not r.ok]
    return out, all(s.result(x["key"]) is not None for x in s.draft["steps"])


@S.case("P82-A6", "training.md: Ragmal Con 15 -> 17 with the race, +1 costs 150 x 4 = 600", (600, 400))
def ragmal_price():
    d = cr.new_draft("ranniag", "P")
    scores(d, con=15)
    d["race"]["id"] = "ragmal"
    s = DraftSession(REAL, d)
    done = s.dispatch("buy_ability", name="con")
    return s.result(done.info["step"]).cost, s.character.training


@S.case("P82-A7", "A2: a purchase taken away gives back exactly its price", (1000 - 100, 1000))
def taken_away():
    d = cr.new_draft("ranniag", "P")
    s = DraftSession(REAL, d)
    key = s.dispatch("buy_shield_grade").info["step"]     # training.md: a shield grade is 100
    spent = s.character.training
    s.remove(key)
    return spent, s.character.training


@S.case("P82-A8", "A2: a choice too expensive after a change stays, says why, costs nothing",
        (False, "not_enough_training", 50, 1))
def too_expensive():
    d = cr.new_draft("ranniag", "P")
    s = DraftSession(REAL, d)
    key = s.dispatch("buy_shield_grade").info["step"]
    s.change(training=50)
    r = s.result(key)
    return r.ok, r.reason, s.character.training, len(s.draft["steps"])


@S.case("P82-A9", "A2: a refused command of a part records nothing", (False, "not_enough_training", 0))
def refused_now():
    d = cr.new_draft("ranniag", "P")
    d["training"] = 10
    s = DraftSession(REAL, d)
    done = s.dispatch("buy_armor_grade")
    return done.ok, done.reason, len(s.draft["steps"])


@S.case("P82-A10", "A1: the draft is plain data; written and read back it builds the same character", [])
def round_trip():
    s = ragmal_wizard()
    again = DraftSession(REAL, json.loads(json.dumps(s.draft, ensure_ascii=False)))
    return differ(s.character, again.character)


@S.case("P82-A11", "A1: an upgrade follows its spell when an earlier spell is taken away", ("Zap", "Wide", True))
def follows():
    d = cr.new_draft("ranniag", "P")
    d["training"] = 5000
    s = DraftSession(REAL, d)
    first = s.dispatch("learn_spell", name="Zap", circle=1).info["step"]
    s.dispatch("learn_spell", name="Zap", circle=1)
    second = s.character.spells[1].spid
    s.dispatch("buy_spell_upgrade", spid=second, name="Wide")
    s.remove(first)
    sp = s.character.spells[0]
    return sp.name, sp.upgrades[0].name, not s.built.refused()


@S.case("P82-A12", "A4: a build with 60 purchases takes less than 0.3 s", (60, 0, True))
def quick():
    d = cr.new_draft("ranniag", "P")
    d["training"] = 100000
    d["race"]["id"], d["class"]["id"] = "ragmal", "volshebnik"
    s = DraftSession(REAL, d)
    for i in range(30):
        cr.add_step(s.draft, "learn_spell", {"name": "s%d" % i, "circle": 1})
        cr.add_step(s.draft, "buy_language", {"title": "l%d" % i})
    s.rebuild()                                   # once: the catalogs are read
    start = time.perf_counter()
    s.rebuild()
    return len(s.draft["steps"]), len(s.built.refused()), time.perf_counter() - start < 0.3


@S.case("P82-A13", "A3 / E2: level 1 = the full die; full() fills HP, BP, balance and mana", (True, True, True, True))
def filled():
    from wp.model import derived_view as dv
    from wp.rules_data import rules as rd
    ch = cr.full(ragmal_wizard().character)
    with rd.using(ch):
        return (ch.hp_current == dv.hp_max(ch), ch.bp_current == dv.bp_max(ch),
                ch.balance_current == dv.balance_max(ch), ch.mana.current > 0)


FIST = "unarmed_combat"


def fist(ch):
    """(untrained penalty, medium die, the card is on the sheet) of the bare hand."""
    from wp.model import attack_view as av
    from wp.model import records as rec
    a = av.attack(ch, rec.default_unarmed())
    return (sum(int(x.value) for x in a.to_hit_lines if x.label == "qualification"), a.dice[1],
            any(it.iid == rec.UNARMED for it in ch.items))


@S.case("fist", "every way to make a new hero (the empty sheet, the window of creation, the demo) gives the fist its card: 1d3, -4 "
        "until it is trained to Skilled (weapons.md); trained = no -4; the same after saving", ([(-4, "1d3", True)] * 3, (0, "1d3", True)))
def _():
    from wp.model import mastery as mst
    from wp.ui import demo
    s = by_hand([])
    out = [fist(s.character), fist(DraftSession(REAL, cr.new_draft("classic", "F")).character)]
    s.open(demo.build(s))
    out.append(fist(s.character))
    nodes = tuple(dataclasses.replace(e, weapon=dataclasses.replace(e.weapon, grades=4)) if e.gid == FIST else e
                  for e in s.character.weapons)
    trained = dataclasses.replace(s.character, weapons=nodes)
    assert mst.level(trained, FIST) >= 4, mst.level(trained, FIST)
    return out, fist(trained)


if __name__ == "__main__":
    sys.exit(S.run())
