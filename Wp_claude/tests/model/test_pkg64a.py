"""Package 64 (owner answers 2026-12-15) without the window; expected numbers by hand from RULES:
- P1 (Q453 changed, RULES/resources.md "Statuses at hp < 0"): HP dropping below 0 with no state -> the question at once
  (Session.ask_negative_state); "Bez soznaniya" -> resting, a tick -> -1 HP; no answer (quiet) -> dying with the
  warning, a tick -> -2 HP; healed to 0+ -> cleared; already below 0 and hit again -> not asked again; one undo takes
  back the drop and the choice; the question also after a tick, a set value and a quick button; "" below 0 refused.
- P2 (Q448, RULES/resources.md "Journal"): every registered command has its journal text (ru and en); the owner's
  examples; values by name (a removed item still by its name); undo / redo lines; a command without a text falls back
  to a Russian line; a Session walkthrough of Klementin (about 60 commands) has no Latin word in any journal line
  outside the allowlist (spell names stay English, Q445).
Run: python Wp_claude/tests/model/test_pkg64a.py"""
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from _runner import Suite  # noqa: E402

import make_clementine as mk  # noqa: E402
from wp.app import journal_text as jt  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.commands import REGISTRY  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.commands.base import NEGATIVE_DEFAULT  # noqa: E402
from wp.core import effects as ef  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model.character import Character, Feat, LogEntry  # noqa: E402

S = Suite("test_pkg64a")
TMP = tempfile.mkdtemp(prefix="wp_p64a_")
_N = [0]


def session(ch=None, answer=None):
    """A Session with a character (HP 2, balance 0: a hit goes to HP) and the question answered by `answer`
    (None = no window: quiet). Returns (session, the list of the questions asked)."""
    _N[0] += 1
    folder = os.path.join(TMP, "s%d" % _N[0])
    s = Session(os.path.join(folder, "c"), os.path.join(folder, "u"))
    s.new("Hero", ch or Character(hp_current=2, balance_current=0))
    asked = []
    if answer is not None:
        s.ask_negative_state = lambda: asked.append(1) or answer
    return s, asked


def plain(text):
    """The journal text for the report (the console code page has no U+2212): the minus as "-"."""
    return text.replace(MINUS, "-")


MINUS = "\u2212"


def state(s):
    return s.character.hp_current, s.character.negative_state


# ------------------------------------------------------------------ P1: the question at the drop below 0 HP
def _resting():
    s, asked = session(answer="resting")
    s.dispatch("take_damage", amount=5)            # HP 2 - 5 = -3
    first = state(s) + (len(asked),)
    s.dispatch("tick")                             # resting: -1 HP per tick -> -4
    return first, state(s)


S.case("p1-asked-resting", "Q453: HP 2, damage 5 -> HP -3, asked once; 'Bez soznaniya' -> resting; a tick -> -4",
       ((-3, "resting", 1), (-4, "resting")))(_resting)


def _quiet():
    s, _ = session()
    r = s.dispatch("take_damage", amount=5)
    first = state(s) + (tuple(r.info.get("warnings", ())),)
    s.dispatch("tick")                             # dying: -2 HP per tick -> -5
    return first, state(s)


S.case("p1-quiet-dying", "Q453: no window (quiet): HP -3 -> dying with the warning (-2 per tick); a tick -> -5",
       ((-3, "dying", ((NEGATIVE_DEFAULT, 2),)), (-5, "dying")))(_quiet)


def _chosen_dying():
    s, asked = session(answer="dying")
    r = s.dispatch("take_damage", amount=5)
    return state(s), len(asked), tuple(r.info.get("warnings", ()))


S.case("p1-chosen-dying", "the player answers 'Pri smerti': dying, no warning (the player chose)",
       ((-3, "dying"), 1, ()))(_chosen_dying)


def _healed():
    s, _ = session(answer="resting")
    s.dispatch("take_damage", amount=5)
    s.dispatch("restore", resource="hp", amount=4)  # -3 + 4 = 1
    return state(s)


S.case("p1-healed", "resources.md: healed to 1 -> the state is cleared", (1, None))(_healed)


def _again():
    s, asked = session(answer="resting")
    s.dispatch("take_damage", amount=5)
    s.dispatch("take_damage", amount=1)            # already below 0 with a state: not asked again
    return state(s), len(asked)


S.case("p1-not-again", "already below 0 (resting) and hit again -> HP -4, not asked again, still resting",
       ((-4, "resting"), 1))(_again)


def _undo():
    s, _ = session(answer="resting")
    s.dispatch("take_damage", amount=5)
    s.undo()
    return state(s), s.can_undo()


S.case("p1-undo", "one undo takes back the drop and the choice (HP 2, no state, nothing more to undo)",
       ((2, None), False))(_undo)


def _tick_drop():
    bleed = ef.Status("Krovotechenie", per_tick_hp=-3, duration=ef.TICKS, full_ticks=5, remaining=5, active=True)
    s, asked = session(Character(hp_current=1, balance_current=0, statuses=(bleed,)), answer="resting")
    s.dispatch("tick")                             # HP 1 - 3 = -2 in this tick (no state yet: no loss of the state)
    return state(s), len(asked)


S.case("p1-tick-drop", "a tick with bleeding 3 takes HP 1 -> -2: asked at once ('Bez soznaniya' -> resting)",
       ((-2, "resting"), 1))(_tick_drop)


def _set_value():
    s, asked = session(answer="dying")
    s.dispatch("set_value", resource="hp", value=-1)
    return state(s), len(asked)


S.case("p1-set-value", "HP set to -1 by hand: asked too", ((-1, "dying"), 1))(_set_value)


def _quick():
    s, asked = session(answer="resting")
    s.run_quick({"id": "q", "action": {"command": "take_damage", "params": {"amount": 4}}})
    return state(s), len(asked)


S.case("p1-quick-button", "a quick button that takes HP below 0 asks too (one undo step)", ((-2, "resting"), 1))(
    _quick)


def _refused_none():
    try:
        dispatch(Character(hp_current=-3, negative_state="dying"), "set_negative_state", state="")
    except Exception as e:                         # noqa: BLE001 - the refusal reason is the answer
        return getattr(e, "reason", "")
    return None


def _switch():
    confused = ef.Status("Confused", sid="confused", active=False)
    unkillable = Feat(fid="unkillable", title="Unkillable", effects=(ef.Effect("switch:at_negative_hp", 0,
                                                                              note="status:confused"),))
    s, asked = session(Character(hp_rolls=(8,), hp_current=2, balance_current=0, statuses=(confused,),
                                 feats=(unkillable,)), answer="resting")
    s.dispatch("take_damage", amount=5)
    return state(s), len(asked), s.character.statuses[0].active


S.case("p1-race-switch", "a switch at_negative_hp = status:confused (package 36, Azana: INSTEAD of dying) keeps its "
       "rule: confused on, no state, no question (Q456)", ((-3, None), 0, True))(_switch)
S.case("p1-none-refused", "below 0 a state is always needed: '' -> refused negative_state_needed",
       "negative_state_needed")(_refused_none)
S.case("p1-old-file-tick", "an old file (HP -3, no state) ticks as dying: -5", -5)(
    lambda: dispatch(Character(hp_current=-3, balance_current=20), "tick").state.hp_current)


def _journal_p1():
    s, _ = session(answer="resting")
    s.dispatch("take_damage", amount=5)
    return [plain(jt.text(e, "ru")) for e in s.character.log]


S.case("p1-journal", "the journal: the hit names the state the drop set, then the player's choice",
       ["\u041f\u043e\u043b\u0443\u0447\u0435\u043d \u0443\u0440\u043e\u043d: 5; \u0425\u041f -5, \u041e\u0422 +5, \u0431\u043e\u043b\u044c +1; \u0425\u041f \u043d\u0438\u0436\u0435 0: \u043f\u0440\u0438 \u0441\u043c\u0435\u0440\u0442\u0438",
        "\u0421\u043e\u0441\u0442\u043e\u044f\u043d\u0438\u0435 \u043d\u0438\u0436\u0435 0 \u0425\u041f: \u0431\u0435\u0437 \u0441\u043e\u0437\u043d\u0430\u043d\u0438\u044f"])(_journal_p1)


# ------------------------------------------------------------------ P2: the journal in Russian
def _missing():
    out = []
    for lang in ("ru", "en"):
        have = i18n.load(lang)
        out.append(sorted(c for c in tuple(REGISTRY) + jt.UNDO if not have.get(jt.CMD + c)))
    return out


S.case("p2-every-command", "every registered command (and undo / redo) has journal.cmd.<command> in ru and en",
       [[], []])(_missing)


def klementin():
    _N[0] += 1
    folder = os.path.join(TMP, "k%d" % _N[0])
    s = Session(os.path.join(folder, "c"), os.path.join(folder, "u"))
    os.makedirs(s.characters_dir)
    shutil.copy(mk.PATH, os.path.join(s.characters_dir, "clementine.json"))
    s.open("clementine")
    return s


def last(s):
    return plain(jt.text(s.character.log[-1], "ru"))


LITERACY = {"id": "gramotnost", "name": "\u0413\u0440\u0430\u043c\u043e\u0442\u043d\u043e\u0441\u0442\u044c", "price": 100}


def _examples():
    s = klementin()
    s.dispatch("edit_sheet", balance_current=0)
    s.dispatch("take_damage", amount=3, dtype="fire")
    a = last(s)
    s.dispatch("cast_spell", spid="sleep")
    b = last(s)
    s.dispatch("edit_sheet", training=500)
    s.dispatch("buy_training", training=LITERACY)
    return a.split(";")[0], ",".join(b.split(",")[:2]), last(s)


S.case("p2-owner-examples", "Q448 examples: damage 3 fire; Sleep (circle 1: mana 1, magic.md; the line goes on with "
       "the balance, overload, OT, pain paid); Literacy 100",
       ("\u041f\u043e\u043b\u0443\u0447\u0435\u043d \u0443\u0440\u043e\u043d: 3 (\u043e\u0433\u043e\u043d\u044c)", "\u041f\u0440\u043e\u0438\u0437\u043d\u0435\u0441\u0435\u043d\u043e \u0437\u0430\u043a\u043b\u0438\u043d\u0430\u043d\u0438\u0435: Sleep (\u043a\u0440\u0443\u0433 1, \u043c\u0430\u043d\u0430 -1",
        "\u041f\u043e\u043a\u0443\u043f\u043a\u0430: \u0413\u0440\u0430\u043c\u043e\u0442\u043d\u043e\u0441\u0442\u044c (-100 \u0442\u0440\u0435\u043d\u0438\u0440\u043e\u0432\u043a\u0438)"))(_examples)
S.case("p2-minus-sign", "the minus of the lines is the typographic minus U+2212 (as in the owner's examples)", True)(
    lambda: jt.text(LogEntry(command="buy_hp", result={"cost": 50}), "ru") == "\u041f\u043e\u043a\u0443\u043f\u043a\u0430 \u0425\u041f +1 (" + MINUS +
    "50 \u0442\u0440\u0435\u043d\u0438\u0440\u043e\u0432\u043a\u0438)")


def _removed():
    s = klementin()
    s.dispatch("add_own_item", name="\u0412\u0435\u0440\u0451\u0432\u043a\u0430", weight_l=2)
    iid = s.character.items[-1].iid
    s.dispatch("remove_item", iid=iid)
    return last(s)


def _price():
    s = klementin()
    s.dispatch("edit_sheet", training=500)
    s.dispatch("buy_shield_grade")
    return last(s)


S.case("p2-price-number", "a price that is a rule constant is written as its number (training.md: shield grade 100)",
       "\u041f\u043e\u043a\u0443\u043f\u043a\u0430 \u0432\u043b\u0430\u0434\u0435\u043d\u0438\u044f "
       "\u0449\u0438\u0442\u0430\u043c\u0438 (-100 \u0442\u0440\u0435\u043d\u0438\u0440\u043e\u0432\u043a\u0438)")(_price)
S.case("p2-removed-by-name", "a removed item still reads by its name", "\u041f\u0440\u0435\u0434\u043c\u0435\u0442 \u0443\u0434\u0430\u043b\u0451\u043d: \u0412\u0435\u0440\u0451\u0432\u043a\u0430")(_removed)


def _undo_redo():
    s = klementin()
    s.dispatch("take_damage", amount=1)
    s.undo()
    u = last(s)
    s.redo()
    return u, last(s), s.character.log[-1].command


S.case("p2-undo-redo", "undo / redo keep working and read \u00ab\u041e\u0442\u043c\u0435\u043d\u0430: \u041f\u043e\u043b\u0443\u0447\u0435\u043d \u0443\u0440\u043e\u043d\u00bb / \u00ab\u041f\u043e\u0432\u0442\u043e\u0440: \u041f\u043e\u043b\u0443\u0447\u0435\u043d \u0443\u0440\u043e\u043d\u00bb",
       ("\u041e\u0442\u043c\u0435\u043d\u0430: \u041f\u043e\u043b\u0443\u0447\u0435\u043d \u0443\u0440\u043e\u043d", "\u041f\u043e\u0432\u0442\u043e\u0440: \u041f\u043e\u043b\u0443\u0447\u0435\u043d \u0443\u0440\u043e\u043d", "redo"))(_undo_redo)
S.case("p2-fallback", "a command without its own text: a Russian line, never the command id",
       "1. \u0414\u0435\u0439\u0441\u0442\u0432\u0438\u0435: \u0425\u041f = 3")(lambda: jt.line(LogEntry(seq=1, command="no_such_command", params={"hp_current": 3}),
                                              "ru"))
S.case("p2-values-by-name", "values by name: stat, resource, side, injury", (
    "\u041f\u043e\u043a\u0443\u043f\u043a\u0430 \u0445\u0430\u0440\u0430\u043a\u0442\u0435\u0440\u0438\u0441\u0442\u0438\u043a\u0438: \u0421\u0438\u043b\u0430", "\u0412\u043e\u0441\u0441\u0442\u0430\u043d\u043e\u0432\u043b\u0435\u043d\u043e: \u041c\u0430\u043d\u0430 +2", "\u0412\u0437\u044f\u0442\u043e \u0432 \u0440\u0443\u043a\u0438: \u041f\u043e\u0441\u043e\u0445 (\u043b\u0435\u0432\u0430\u044f \u0440\u0443\u043a\u0430)", "\u0422\u0440\u0430\u0432\u043c\u0430: \u0441\u0440\u0435\u0434\u043d\u044f\u044f"))(
    lambda: (jt.text(LogEntry(command="buy_ability", params={"name": "str"}), "ru"),
             jt.text(LogEntry(command="restore", params={"resource": "mana", "amount": 2}), "ru"),
             jt.text(LogEntry(command="equip_hands", params={"iid": "posokh", "side": "left"},
                              names={"iid": "\u041f\u043e\u0441\u043e\u0445"}), "ru"),
             jt.text(LogEntry(command="add_injury", params={"severity": "medium"}), "ru")))

# a Session walkthrough of Klementin: every line in Russian (spell names allowed, Q445)
LATIN = re.compile(r"[A-Za-z][A-Za-z']+")
ROMAN = re.compile(r"^[IVX]+$")              # catalog skill names: "Remeslo (kh) III"


def walk(s):
    ch = s.character
    item = ch.items[0].iid
    run = s.dispatch
    run("start_combat")
    run("set_morale", value=2)
    run("cast_spell", spid="daze")
    run("cast_spell", spid="sleep")
    run("take_damage", amount=3, dtype="slashing")
    run("damage_to_balance", amount=1)
    run("spell_status", spid="mage_armor", index=0)
    run("tick")
    run("spend_actions", n=1)
    run("restore_actions")
    run("end_combat")
    run("edit_ability", name="str", damage=1)
    run("short_rest", spends=(("stat", {"ability": "str"}),))
    run("restore", resource="mana", amount=1)
    run("set_temp_hp", value=3)
    run("adjust_value", resource="spirit", delta=-1)
    run("add_injury", severity="light")
    run("add_status", status=ef.Status("\u0423\u0442\u043e\u043c\u043b\u0451\u043d", duration=ef.TICKS, full_ticks=3), ticks=3, active=True)
    sid = s.character.statuses[-1].sid
    run("set_status_duration", sid=sid, remaining=2)
    run("remove_status", sid=sid)
    run("delete_status", sid=sid)
    run("long_rest")
    run("edit_sheet", training=2000)
    run("buy_ability", name="int")
    run("buy_hp")
    run("buy_skill_rank", name="perception")
    run("learn_spell", name="Shield", circle=1)
    run("buy_training", training=LITERACY)
    run("buy_language", title="\u041c\u043e\u0440\u0441\u043a\u043e\u0439")
    run("add_own_item", name="\u0424\u043b\u044f\u0433\u0430", weight_l=1)
    new = s.character.items[-1].iid
    run("move_item", iid=new, place="base")
    run("equip_hands", iid=item)
    run("unequip_hands", iid=item)
    run("damage_item", iid=new, amount=1)
    run("remove_item", iid=new)
    run("add_pool", name="\u0417\u0430\u043f\u0430\u0441", max=3)
    pid = s.character.pools[-1].pid
    run("spend_pool", pid=pid, n=1)
    run("restore_pool", pid=pid)
    run("remove_pool", pid=pid)
    run("add_experience", amount=1000)
    run("level_up", hp_roll=3)
    run("set_hp_roll", level=1, value=4)
    run("journal_note", text="\u0417\u0430\u043c\u0435\u0442\u043a\u0430 \u0438\u0433\u0440\u043e\u043a\u0430")
    run("set_character_name", name="\u041a\u043b\u0435\u043c\u0435\u043d\u0442\u0438\u043d\u0430")
    run("set_size", size="small")
    run("set_rule_setting", key="overload_enabled", value=False)
    run("reset_rule_setting", key="overload_enabled")
    run("set_negative_state", state="")       # refused at HP 0+ ("" there = nothing): no line
    run("take_damage", amount=40)
    run("set_negative_state", state="stabilized")
    run("restore", resource="hp", amount=50)
    s.undo()
    s.redo()
    return s


def _latin():
    s = walk(klementin())
    spells = set()
    for sp in s.character.spells:
        spells.update(LATIN.findall(sp.name))
    bad = []
    for e in s.character.log:
        words = [w for w in LATIN.findall(jt.text(e, "ru", s.character)) if w not in spells and not ROMAN.match(w)]
        if words:
            bad.append((e.command, words))
    return len(s.character.log) >= 50, bad


S.case("p2-no-latin", "a Session walkthrough of Klementin (50+ journal lines): no Latin word outside the spell names",
       (True, []))(_latin)

if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
