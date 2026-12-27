"""Package 89A A4, A5, A7: playing one's own creature. Owner: "the program must be able to handle one's own creature".
Numbers by hand from the cards below.
Run: python Wp_claude/tests/model/test_p89a_play.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from dataclasses import replace  # noqa: E402

from wp.app import creature_rolls as cr_  # noqa: E402
from wp.app import fight_text  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.core.effects import END_OF_COMBAT, TICKS, Effect, Status  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import races  # noqa: E402
from wp.model import summons as sm  # noqa: E402
from wp.model.character import Ability, Character  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_p89a_play")
TMP = tempfile.mkdtemp(prefix="wp_p89a_")
WOLF = {"name": "Wolf", "tier": "companion", "hp_max": "13", "ac": "14", "touch": "12", "flat_footed": "12",
        "saves": {"fort": "5", "ref": "5", "will": "1"}, "cmd": "14", "cmb": "2",
        "attacks": [{"name": "Bite", "kind": "melee", "bonus": "2", "damage": "1d6+1", "dtype": "piercing"}],
        "skills": [{"name": "Perception", "bonus": "8"}]}
HAWK = dict(WOLF, name="Hawk", tier="simple", hp_max="4", rounds=2,
            attacks=[{"name": "Claw", "bonus": "5", "damage": "1d3"}])


def tr(key, **kw):
    return i18n.t(key, "en", **kw)


def refused(ch, cmd, **kw):
    try:
        dispatch(ch, cmd, **kw)
    except CommandError as e:
        return e.reason
    return None


def made(*cards, ch=None):
    ch = ch or Character()
    for c in cards:
        ch = dispatch(ch, "create_creature", fields=dict(c)).state
    return ch


def head(ch, n=0):
    return sm.view(ch)["creatures"][n]["head"]


def fighting(*cards):
    return dispatch(made(*cards), "start_combat").state


def _throws():
    b = sm.view(made(WOLF))["creatures"][0]
    return (cr_.strike(tr, b, 0).text, cr_.damage_label(b, 0), cr_.hurt(tr, b, 0).text, cr_.save(tr, b, "will").text,
            cr_.skill(tr, b, 0).text, cr_.cmb(tr, b).text)


# bite +2, 1d6+1 piercing; will +1; perception +8; CMB +2: every one with the name of the creature
S.case("throws", "every number of the card throws under the name of the creature",
       ("/r 1d20cs>20+2 \\ Wolf: Bite: %s" % tr("roll.attack", crit="20", mult=2), "1d6+1",
        "/r 1d6+1 \\ Wolf: Bite: %s, %s" % (tr("roll.word.damage"), tr("damage_type.piercing")),
        "/r 1d20+1 \\ Wolf: %s" % tr("number.will"), "/r 1d20+8 \\ Wolf: Perception",
        "/r 1d20+2 \\ Wolf: %s" % tr("creature.cmb")))(_throws)


def _actions():
    ch, seen = fighting(WOLF), []
    for _ in range(4):
        r = dispatch(ch, "creature_attack", cid="cr1", attack=0)
        ch = r.state
        seen.append((head(ch)["actions"], head(ch)["penalty"], bool(r.info.get("warnings"))))
    owner = ch.actions_current, ch.iterative_count
    back = head(dispatch(ch, "tick").state)
    return seen, owner, (back["actions"], back["penalty"])


# three actions of its own; its row 0, -5, -10, -20 beside the owner's; the fourth press is warned, not refused
S.case("actions", "its own 3 actions and its own row of attacks, back at the zero initiative; the owner's untouched",
       ([(2, -5, False), (1, -10, False), (0, -20, False), (0, -20, True)], (None, 0), (3, 0)))(_actions)


def _owners():
    ch = dispatch(fighting(dict(HAWK, actions=0)), "creature_attack", cid="cr1", attack=0).state
    return head(ch)["actions_max"], ch.actions_current, ch.iterative_count, head(ch)["attacks_made"]


# package 93: only a creature whose card says 0 has none of its own: the press takes 1 of the owner's 3; the row of attacks stays its own
S.case("owner-actions", "0 actions of its own = the owner spends his", (0, 2, 0, 1))(_owners)


def _statuses():
    bless = Status("Bless", "bless", (Effect("attack", 1), Effect("ac", 2, "dodge"), Effect("hp_max", 5)), duration=TICKS)
    burn = Status("Burn", "burn", per_tick_hp=-2, duration=TICKS)
    ch = made(WOLF)
    ch = dispatch(ch, "creature_add_status", cid="cr1", status=bless, ticks=2).state
    ch = dispatch(ch, "creature_add_status", cid="cr1", status=burn, ticks=2).state
    n = sm.numbers(ch, ch.creatures[0])
    first = (n["attacks"][0]["bonus"], n["ac_cells"]["2"], n["touch"], n["flat_footed"], n["hp_max"])
    hp, on = [], []
    for _ in range(3):
        ch = dispatch(ch, "tick").state
        hp.append(ch.creatures[0].hp_current)
        on.append([s.active for s in ch.creatures[0].statuses])
    return first, hp, on, ch.hp_current == Character().hp_current, len(ch.statuses)


# +1 attack, +2 dodge (AC 16, touch 14, flat-footed 12), HP max 18; burn 2 x 2 ticks: 11, 9, 9
S.case("statuses", "a status on the creature counts on its card, burns it each round and ends; the owner is untouched",
       ((3, 16, 14, 12, 18), [11, 9, 9], [[True, True], [False, False], [False, False]], True, 0))(_statuses)


def _damage():
    guard = Status("Guard", "guard", (Effect("dr", 3),))
    ch = dispatch(made(WOLF), "creature_add_status", cid="cr1", status=guard).state
    ch = dispatch(ch, "creature_damage", cid="cr1", amount=5).state
    hit = ch.creatures[0].hp_current
    ch = dispatch(ch, "creature_heal", cid="cr1", amount=1).state
    return hit, ch.creatures[0].hp_current


S.case("damage", "5 damage against DR 3: 13 - 2 = 11; heal 1: 12", (11, 12))(_damage)


def _fight():
    """Three rounds with the character and two creatures through the Session; one line cancelled alone."""
    s = Session(os.path.join(TMP, "f", "characters"), os.path.join(TMP, "f", "settings"))
    s.settings("settings_set", key="language", value="en")
    s.new("Hero", made(WOLF, HAWK))
    s.dispatch("start_combat")
    s.dispatch("creature_attack", cid="cr1", attack=0)
    s.dispatch("creature_damage", cid="cr1", amount=4)
    hit = s.fight_lines()[-1].lid
    s.dispatch("creature_damage", cid="cr2", amount=1)
    s.dispatch("tick")
    s.dispatch("creature_attack", cid="cr1", attack=0)
    s.dispatch("creature_heal", cid="cr1", amount=1)
    rows = [(r["what"], r["changes"]) for r in reversed(fight_text.view(s, tr))]
    s.fight_turn_line(hit)
    after = [(c.name, c.hp_current, c.actions_used, c.attacks_made) for c in s.character.creatures]
    s.fight_turn_line(s.fight_lines()[0].lid)          # the attack of the first round: its round is over
    late = s.character.creatures[0].actions_used, s.character.creatures[0].attacks_made
    s.dispatch("tick")
    hawk = s.character.creatures[1]
    return rows[0][0], rows[1][1], after, late, (hawk.active, hawk.rounds_left), len(s.character.trigger_notes)


# wolf 13 - 4 + 1 = 10, the cancelled 4 back: 14 -> never above ... 13 is its maximum; hawk 4 - 1 = 3; its 2 rounds end
S.case("fight", "the log says the name; a hit is cancelled alone; a spent action of a past round does not come back",
       ("Wolf: attack \u201cBite\u201d (in the row: 1); actions: 1", ("Wolf: HP \u22124",), [("Wolf", 13, 1, 1), ("Hawk", 3, 0, 0)], (1, 1),
        (False, 0), 1))(_fight)

DOLL = {"id": "maker", "name": "Maker", "creatures": [
    {"id": "doll", "name": "Doll", "card": "reference", "hp_max": "5 * level + 10 * taken:strong", "ac": "12 + level",
     "attacks": [{"name": "Blast", "damage": "{2 + level / 2}d6", "dtype": "fire", "save": "ref",
                  "dc": "10 + level / 2 + int_mod"}]},
    {"id": "alpha", "name": "Alpha", "tier": "companion", "hp_max": "7 * level", "stats": {"str": "14"}, "bab": "level",
     "attacks": [{"name": "Fist", "from_bab": True, "bonus": "own:str_mod", "damage": "1d8+{own:str_mod}"}]}],
    "actives": [{"id": "call", "name": "Call", "summons": "doll", "actions": 1}, {"id": "on", "name": "On", "summons": "alpha"}]}


def maker(level=4):
    ch = Character(level=level, abilities=dict(Character().abilities, int=Ability(16)))
    return replace(ch, feats=(races.ability_feat("", DOLL, source="class:x"),))


def _reference():
    ch = maker()
    for _ in range(3):
        ch = dispatch(ch, "use_active", fid="maker", aid="call").state
    b = sm.view(ch)["creatures"][0]
    text = cr_.hurt(tr, b, 0).text
    less = dispatch(ch, "creature_count", cid="cr1", delta=-1).state
    gone = dispatch(ch, "creature_dismiss", cid="cr1").state
    one = dispatch(dispatch(less, "creature_count", cid="cr1").state, "creature_count", cid="cr1").state
    return (len(ch.creatures), b["head"]["count"], b["head"]["hp_max"], b["defence"]["ac_cells"]["2"], text,
            less.creatures[0].count, len(gone.creatures), len(one.creatures), sm.status_rows(ch))


# level 4, Int 16 (+3): HP 20, AC 16, explosion 4d6 fire, DC 10 + 2 + 3 = 15; three presses = one card of 3 pieces
S.case("reference", "a reference card: one card with a number, its numbers from the owner now",
       (1, 3, 20, 16, "/r 4d6 \\ Doll: Blast: %s, %s (%s)" % (tr("roll.word.damage"), tr("damage_type.fire"), tr(
           "throw.dc", save=tr("throw.save.ref"), dc=15)), 2, 0, 0, ()))(_reference)


def _follow():
    ch = dispatch(maker(), "use_active", fid="maker", aid="on").state
    out = [(head(ch)["hp"], head(ch)["hp_max"], head(ch)["actions"])]
    a = sm.view(ch)["creatures"][0]["attack"]["attacks"][0]
    out.append((a["bonus"], a["damage"]))                                      # BAB 4 + Str 2; 1d8+2
    up = replace(ch, level=5)
    out.append(head(up)["hp_max"])
    mine = dispatch(up, "edit_creature", cid="cr1", fields={"hp_max": "50"}).state
    out.append((head(mine)["hp_max"], head(mine)["changed"], mine.creatures[0].changed))
    new = dict(DOLL, creatures=[DOLL["creatures"][0], dict(DOLL["creatures"][1], hp_max="9 * level", ac="20")])
    grown = replace(mine, feats=(races.ability_feat("", new, source="class:x"),))
    out.append((head(grown)["hp_max"], sm.view(grown)["creatures"][0]["defence"]["ac_cells"]["2"]))
    out.append(head(dispatch(grown, "creature_follow", cid="cr1").state)["hp_max"])
    strong = Status("Strong", "strong", (Effect("stat:str", 4),))
    b = sm.view(dispatch(ch, "creature_add_status", cid="cr1", status=strong).state)["creatures"][0]
    out.append((b["attack"]["attacks"][0]["bonus"], b["attack"]["attacks"][0]["damage"]))
    back = cio.loads(cio.dumps(mine))
    return out + [back == mine, refused(replace(mine, feats=()), "creature_follow", cid="cr1"),
                  head(replace(mine, feats=()))["hp_max"], refused(ch, "creature_dismiss", cid="cr1")]


# 7 x 4 = 28; level 5: 35 on read; by hand 50; the ability becomes 9 x 5 = 45 and AC 20: the hand stays, the AC follows;
# taken back: 45; Str 14 + 4 = 18: +4 -> 4 + 4 = 8, 1d8+4; the ability gone: the stored card (50)
S.case("follow", "a card of an ability reads the owner now, follows the ability, keeps the hand changes and gives them back",
       [(28, 28, 3), (6, "1d8+2"), 35, (50, ("hp_max",), ("hp_max",)), (50, 20), 45, (8, "1d8+4"), True, "creature_no_link",
        50, "creature_dismiss_card"])(_follow)


def _charges():
    howl = dict(DOLL, creatures=[DOLL["creatures"][0], dict(DOLL["creatures"][1], abilities=[
        {"id": "howl", "name": "Howl", "usage": {"charges": 3, "recharge": "long_rest"}}])])
    ch = replace(maker(), feats=(races.ability_feat("", howl, source="class:x"),))
    ch = dispatch(ch, "use_active", fid="maker", aid="on").state
    ch = dispatch(ch, "creature_charge", cid="cr1", fid="howl", value=1).state
    up = replace(ch, level=5)
    return sm.view(up)["creatures"][0]["abilities"][0]["charges"], head(up)["hp_max"]


S.case("charges", "a card that follows its ability keeps the charges it has left: 1 of 3, and the HP of level 5", ((1, 3), 35))(_charges)


def _ends():
    rage = Status("Rage", "rage", duration=END_OF_COMBAT)
    ch = dispatch(fighting(WOLF), "creature_add_status", cid="cr1", status=rage).state
    ch = dispatch(ch, "creature_attack", cid="cr1", attack=0).state
    over = dispatch(ch, "end_combat").state.creatures[0]
    slow = Status("Slow", "slow", duration=TICKS)
    rest = dispatch(dispatch(made(WOLF), "creature_add_status", cid="cr1", status=slow, ticks=9).state, "long_rest").state
    return ch.creatures[0].statuses[0].active, over.statuses[0].active, over.actions_used, rest.creatures[0].statuses[0].active


S.case("ends", "the end of the combat and the long rest end what they end for the character", (True, False, 0, False))(_ends)


def _bad():
    ch = made(WOLF)
    return (refused(ch, "creature_attack", cid="cr1", attack=3), refused(ch, "creature_attack", cid="x"),
            refused(ch, "edit_creature", cid="cr1", fields={"attacks": [{"name": "x", "damage": "{level +}d6"}]}),
            refused(ch, "set_creature_actions", cid="cr1", left=4),
            dispatch(ch, "set_creature_actions", cid="cr1", left=1).state.creatures[0].actions_used)


S.case("refusals", "a wrong attack, creature, formula, number are said", ("not_found", "not_found", "bad_formula",
                                                                         "out_of_range", 2))(_bad)

if __name__ == "__main__":
    sys.exit(S.run())
