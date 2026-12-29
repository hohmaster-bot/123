"""Package 87B B-1.14 (corrected by the owner): the gifts of the GM live only in the window "Creating a character"
(RULES/creation.md "Gifts of the GM"). Every purchase as a gift at 0 training: nothing is paid, the next step costs what it
costs after a bought one, "Remove" = the draft from before. Then what is bought on top, conditions, training and money,
files, "Create" (a ready character keeps the things and a note, no list of gifts). Run: python Wp_claude/tests/core/test_p87b_gm.py"""
import dataclasses
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
from _runner import Suite  # noqa: E402

from wp.app import creation as cr  # noqa: E402
from wp.app import creation_drafts as dr  # noqa: E402
from wp.app import creation_gifts as gifts  # noqa: E402
from wp.app import creation_rows as rows  # noqa: E402
from wp.app import mastery_data as md  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.creation_session import DraftSession  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.model import mastery as mst  # noqa: E402

S = Suite("test_p87b_gm")
TMP = tempfile.mkdtemp(prefix="wp_p87b_")
REAL = Session(os.path.join(TMP, "characters"), os.path.join(TMP, "user"))
FIST = "unarmed_combat"
RICH = 10 ** 6


def tr(key, **p):
    return key + "".join(" %s" % v for v in p.values())


def draft(race="", cls="", **values):
    d = cr.new_draft("classic", "Gift")
    d["race"]["id"], d["class"]["id"] = race, cls
    d.update(values)
    return DraftSession(REAL, d)


def take(s, kind, eid):
    return ui_data.take_params(s, kind, eid)


def buy(s, command, **params):
    r = s.dispatch(command, **params)
    assert r.ok, (command, r.reason, r.params)
    return r


def gift(s, command, **params):
    return buy(s, "gift", do=command, params=params)


def grade(s, wid=FIST, given=False):
    p = md.node_params(s, wid)
    return gift(s, "buy_weapon_grade", **p) if given else buy(s, "buy_weapon_grade", **p)


def level(s, wid=FIST):
    return mst.level(s.character, wid)


def differs(a, b):
    return [f.name for f in dataclasses.fields(a) if f.name not in ("log", "log_seq") and getattr(a, f.name) != getattr(b, f.name)]


def last(s, coll, key):
    return getattr(getattr(s.character, coll)[-1], key)


# ------------------------------------------------------------------ every purchase

def before(command, training):
    """A draft of level 3 with what the purchase stands on; `training` = what is left to spend."""
    s = draft(level=3, training=RICH, money=0, hp_rolls=[4, 4])
    if command == "make_language_native":
        buy(s, "buy_language", title="Old")
    if command == "sprout_seed":
        buy(s, "buy_seed", name="Seed")
    if command == "buy_spell_upgrade":
        buy(s, "learn_spell", name="Spark", circle=1)
    s.draft["training"] = RICH - s.character.training + training
    s.rebuild()
    assert s.character.training == training
    return s


CASES = {
    "buy_ability": ({"name": "str"}, True), "buy_skill_rank": ({"name": "perception"}, True),
    "buy_hp": ({}, True), "buy_base_slot": ({}, True), "buy_reaction": ({}, True),
    "buy_attention_course": ({"exchange": "ot"}, True), "buy_weapon_grade": (lambda s: md.node_params(s, FIST), True),
    "buy_combat_basics": (lambda s: md.node_params(s, "contact"), False), "buy_shield_grade": ({}, True),
    "buy_armor_grade": ({}, True), "buy_language": ({"title": "Elvish"}, True), "buy_seed": ({"name": "Other"}, True),
    "make_language_native": (lambda s: {"lid": last(s, "languages", "lid")}, False),
    "sprout_seed": (lambda s: {"seed_id": last(s, "seeds", "sid")}, False),
    "buy_maneuver": ({"name": "Mine"}, True), "learn_spell": ({"name": "Flame", "circle": 2}, True),
    "buy_spell_upgrade": (lambda s: {"spid": last(s, "spells", "spid"), "name": "Faster"}, True),
    "buy_professionalism": ({"skills": ["search"], "class_skill_points": 2}, False),
    "promote_skill": ({"name": "perception", "to_tier": "advanced"}, False)}


def full_circle(command, params, again):
    """(training and money after the gift, it is one gift with a name, the price of the next step = after a bought one,
    what "Remove" leaves different)."""
    s = before(command, 0)
    p = params(s) if callable(params) else params
    first = s.character
    gift(s, command, **p)
    got = s.character
    found = gifts.of_draft(s)
    named = len(found) == 1 and bool(gifts.of(tr, found[0]))
    if again:
        paid = before(command, RICH)
        buy(paid, command, **p)
        rich = before(command, RICH)
        gift(rich, command, **p)
        prices = [x.result(buy(x, command, **p).info["step"]).cost for x in (paid, rich)]
        again = prices[0] == prices[1] > 0
    buy(s, "remove_gift", key=found[0].key)
    return (got.training, got.coins), named, again, differs(first, s.character)


for _command, (_params, _again) in CASES.items():
    S.case(_command, "as a gift at 0 training and back", ((0, 0), True, _again, []))(
        lambda c=_command, p=_params, a=_again: full_circle(c, p, a))


@S.case("catalog", "feats, spells, abilities of a race and a class, things, trainings: a gift and back", [])
def _():
    bad = []
    s = draft(level=3, training=0, money=0)
    first = s.character
    for kind, step in (("feats", 2), ("spells", 80), ("race_abilities", 12), ("class_abilities", 12), ("weapons", 15),
                       ("armor_shields", 8), ("items", 20), ("trainings", 1)):
        for entry in [e for e, _l in cs.merged(REAL.catalog(kind))][::step]:
            if entry.get("purchase"):
                continue
            r = s.dispatch("gift", do=ui_data.take_command(kind, "buy"), params=take(s, kind, entry["id"]))
            if not r.ok or (s.character.training, s.character.coins) != (0, 0):
                bad.append((kind, entry["id"], r.reason, s.character.training, s.character.coins))
            if r.ok:
                s.dispatch("remove_gift", key=r.info["step"])
            if differs(first, s.character):
                bad.append((kind, entry["id"], differs(first, s.character)))
    return bad


@S.case("condition", "a locked training: a purchase is refused, a gift comes and says what is not met", (False, True, True))
def _():
    s = draft()
    entry = next(e for e, _l in cs.merged(REAL.catalog("trainings")) if e["id"] == "ragmal_mana")
    refused = s.dispatch("buy_training", training=entry, units=1).ok
    r = gift(s, "buy_training", training=entry, units=1)
    return refused, "gift.unmet" in gifts.unmet_text(tr, s, r.info, "ru"), any(t.tid == entry["id"] for t in s.character.trainings)


@S.case("top", "at the highest level the gift is refused with a reason", (True, True))
def _():
    s, n = draft(), 0
    p = md.node_params(s, FIST)
    while gifts.refusal(s.character, "buy_weapon_grade", p) is None:
        grade(s, given=True)
        n += 1
        assert n < 50
    return n == level(s), bool(gifts.refusal(s.character, "buy_weapon_grade", p).reason)


@S.case("known commands", "every command that takes training or money is a gift here or is listed as none", [])
def _():
    folder, out = os.path.join(HERE, "..", "..", "..", "wp", "commands"), []
    tried = set(CASES) | {"catalog_buy", "buy_training", "pack_buy", "buy_item_qualification", "add_own_ability",
                         "add_feat", "repair_item", "throw_damage", "creature_attack", "creature_press", "creature_throw"}      # no button of the creation; the price of a throw is no training
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".py") or name == "base.py":
            continue
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            text = f.read()
        for part in re.split(r"(?m)^@command\n", text)[1:]:
            cmd = re.match(r"def (\w+)", part).group(1)
            body = re.split(r"(?m)^(?:def|@)", part[4:])[0]
            if re.search(r"\b(pay_training|_pay|pay_money)\(", body) and cmd not in tried:
                out.append(cmd)
    return out


# ------------------------------------------------------------------ the creation

@S.case("draft: the purse", "a gift costs nothing, a bought level on top costs the price of the step it stands on", (1000, 1, 2, True, 1))
def _():
    s = draft()
    grade(s, given=True)
    free, one = s.character.training, level(s)
    grade(s)
    two, left = level(s), s.character.training
    s.dispatch("remove_gift", key=gifts.of_draft(s)[-1].key)
    return free, one, two, left < 1000, level(s)


@S.case("draft: the order", "a gift given after a purchase lies under it all the same: the score and the price are those of the other order", True)
def _():
    out = []
    for ways in ((True,) * 4 + (False,), (False,) + (True,) * 4):
        s = draft()
        for given in ways:
            (gift if given else buy)(s, "buy_ability", name="str")
        out.append((s.character.ability("str").current, s.character.training))
    return out[0] == out[1] == (15, 1000 - 2 * 150)


@S.case("draft: other race and class", "the gifts of the training stay, what is of no use to the new class too", (True, True, 2))
def _():
    s = draft("ragmal", "otstupnik")
    gift(s, "catalog_buy", **take(s, "class_abilities", "otst_sonic"))
    grade(s, given=True)
    grade(s, given=True)
    s.set_class("volshebnik")
    s.set_race("mordon")
    return any(f.fid == "otst_sonic" for f in s.character.feats), s.character.training == 1000, level(s)


@S.case("draft: many", "more talents than the class allows, armor, a skill, a score, a reaction: nothing is paid", (1000, "light", 1, 11, 8))
def _():
    s = draft("", "otstupnik")
    for eid in ("otst_sonic", "otst_force", "otst_arc", "otst_veil"):
        gift(s, "catalog_buy", **take(s, "class_abilities", eid))
    for command, params in (("buy_armor_grade", {}), ("buy_skill_rank", {"name": "perception"}), ("buy_ability", {"name": "str"}),
                            ("buy_reaction", {})):
        gift(s, command, **params)
    ch = s.character
    return (ch.training, ch.armor_grade, next(x.ranks for x in ch.skills if x.name == "perception"),
            ch.abilities["str"].base, len(gifts.of_draft(s)))


@S.case("draft: a thing", "a thing for nothing, its named mastery on it", (0, 1, []))
def _():
    s = draft()
    gift(s, "catalog_buy", **take(s, "weapons", "dagger"))
    iid = next(i.iid for i in s.character.items if i.iid != "unarmed")
    grade(s, mst.named_id(iid), given=True)
    return s.character.coins, level(s, mst.named_id(iid)), s.built.refused()


@S.case("draft: points", "training and money as a gift raise the purse, stand first, burn with the rest", (1300, 250, 1300, False, 0))
def _():
    s = draft()
    s.dispatch("buy_ability", name="str")
    assert s.dispatch("gift_points", what="training", n=300, note="").ok
    assert s.dispatch("gift_points", what="money", n=250).ok
    paid = s.character.training + s.result(s.draft["steps"][0]["key"]).cost
    money = s.character.coins
    total = s.draft["training"] + gifts.points(s, gifts.TRAINING)
    done = cr.finished(s.character, "", "", "20261225_120000")
    return paid, money, total, hasattr(done, "gifts"), done.training


@S.case("draft: marks", "the gifts of a row are found by it", (1, 0))
def _():
    s = draft()
    gift(s, "buy_ability", name="str")
    found = [r for r in rows.rows(tr, s, "body") if rows.gifts_of(s, r)]
    s.dispatch("remove_gift", key=gifts.of_draft(s)[-1].key)
    return len(found), len([r for r in rows.rows(tr, s, "body") if rows.gifts_of(s, r)])


@S.case("draft: file", "saved, opened, copied: the same; a draft of 87A2 with its level from the GM opens with gifts",
        (True, 1000, 4, 2))
def _():
    s = draft()
    grade(s, given=True)
    grade(s)
    again = DraftSession(REAL, dr.read(dr.keep(REAL, s.draft)))
    old = draft()
    cr.add_step(old.draft, "set_mastery", cr.plain(dict(md.node_params(old, FIST), grades=4)), gm=True)
    cr.add_step(old.draft, "buy_ability", {"name": "str"}, gm=True)
    old.rebuild()
    return again.character.weapons == s.character.weapons, old.character.training, level(old), len(gifts.of_draft(old))


@S.case("words", "the list and the hover: the steps; equal gifts together", ("gift.what.mastery", True, "\u00d72"))
def _():
    s = draft()
    grade(s, given=True)
    g = gifts.of_draft(s)[0]
    twice = draft()
    for _n in range(2):
        gift(twice, "catalog_buy", **take(twice, "weapons", "dagger"))
    return gifts.of(tr, g).split(" ")[0], "\u2192" in gifts.hover(tr, g), gifts.summary(tr, twice)[0].split(" ")[-1]


@S.case("undo", "one press = one undo in the creation too: every change goes back one by one and comes again; a refused press is no "
        "step; the window's draft stays the same object", (True, True, "nothing_to_undo", True, [4, 3, 2, 1, 0]))
def _():
    s = draft()
    held, seen = s.draft, [cr.plain(s.draft)]
    grade(s, given=True)
    seen.append(cr.plain(s.draft))
    grade(s)
    seen.append(cr.plain(s.draft))
    s.remove(gifts.of_draft(s)[0].key)
    seen.append(cr.plain(s.draft))
    s.dispatch("catalog_buy", kind="weapons", entry_id="no_such_thing")
    s.change(level=2)
    seen.append(cr.plain(s.draft))
    last, left, back = s.character, [], []
    for n in range(4, 0, -1):
        left.append(len(s.past))
        s.undo()
        back.append(cr.plain(s.draft) == seen[n - 1])
    left.append(len(s.past))
    end = s.undo().reason
    for _n in range(4):
        s.redo()
    return all(back), s.character == last, end, s.draft is held, left


if __name__ == "__main__":
    sys.exit(S.run())
