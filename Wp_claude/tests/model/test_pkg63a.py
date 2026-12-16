"""Package 63 (owner answers 2026-12-14 to QUESTIONS_RC.md), numbers by hand from RULES:
- P1 (Q440 changed, stats.md / resources.md "Balance"): ability damage (2 x per point) and drain (3 x) lower the balance
  like a hit: the part below 0 -> OT and +1 pain; HP untouched. Balance 5, Str damage 1 -> 3, no pain; balance 3,
  damage 2 (needs 4) -> 0, OT 1, pain 1; balance 2, drain 1 (needs 3) -> 0, OT 1, pain 1; restoring gives nothing back.
- P2 (Q441 changed, gear.md "Weight"): the heavy load -2 only to the Str / Dex skills: athletics (Str) -2, acrobatics
  (Dex) -2, perception (Wis) 0; the Sources of perception have no heavy load row.
- P3 (Q446 changed, rest.md "Short rest"): every option once per short rest, except the heal: pain twice -> refused,
  heal 3 picks -> 3 BP paid; Str and Dex damage in one rest -> refused; mana twice -> refused; the window message.
- P4 (Q444 changed, rest.md "Long rest"): Utomlyon 12 rounds -> gone after the long rest; the same with the flag
  keep_on_long_rest -> stays; an until-ended status -> stays; the info lists what ended; the rage of the catalog example
  (aftermath fatigued x lasted) ended by the long rest: the fatigue does not stay on.
- P6 (Q426): set_negative_state: HP -3 dying -> a tick -> HP -5; resting -> -4; stabilized -> -3 (a warning: the roll);
  HP 2 -> refused; healed to 0 -> cleared; the status window "active now" shows it (place "state").
Run: python Wp_claude/tests/model/test_pkg63a.py"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from _runner import Suite  # noqa: E402

from wp.app import ability_hits as ah  # noqa: E402
from wp.app import status_window as sw  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.commands.base import CommandError  # noqa: E402
from wp.core import effects as ef  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.core.skills import Skill  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import sources as so  # noqa: E402
from wp.model.character import Ability, Character, Item  # noqa: E402

S = Suite("test_pkg63a")
TMP = tempfile.mkdtemp(prefix="wp_p63a_")


def hero(balance=10, **kw):
    ab = dict(Character().abilities)
    ab["con"] = Ability(base=18)               # a balance max above 10
    kw.setdefault("hp_current", 10)
    return Character(abilities=ab, balance_current=balance, **kw)


def hit(ch, kind, n, ability="str"):
    return dispatch(ch, "edit_ability", **ah.params(ch, ability, n, kind))


def vit(ch):
    """(balance, OT, pain, HP)"""
    return ch.balance_current, ch.trauma, dv.pain_total(ch), ch.hp_current


def refused(fn):
    try:
        fn()
    except CommandError as e:
        return e.reason
    return None


# ------------------------------------------------------------------ P1: ability damage / drain -> OT and pain
S.case("p1-no-overflow", "stats.md: balance 5, Str damage 1 -> balance 3, no OT, no pain, HP 10", (3, 0, 0, 10))(
    lambda: vit(hit(hero(5), ah.DAMAGE, 1).state))
S.case("p1-damage-overflow", "Q440 changed: balance 3, damage 2 (needs 4) -> balance 0, OT 1, pain 1, HP 10",
       (0, 1, 1, 10))(lambda: vit(hit(hero(3), ah.DAMAGE, 2).state))
S.case("p1-drain-overflow", "Q440 changed: balance 2, drain 1 (needs 3) -> balance 0, OT 1, pain 1, HP 10",
       (0, 1, 1, 10))(lambda: vit(hit(hero(2), ah.DRAIN, 1).state))
S.case("p1-at-zero", "resources.md (+1 pain per hit even at balance 0): balance 0, damage 1 -> OT 2, pain 1",
       (0, 2, 1, 10))(lambda: vit(hit(hero(0), ah.DAMAGE, 1).state))
S.case("p1-one-hit", "Q450: one entry = one hit: balance 0, damage 3 -> OT 6, pain 1 (not 3)", (0, 6, 1))(
    lambda: vit(hit(hero(0), ah.DAMAGE, 3).state)[:3])
S.case("p1-restore", "stats.md: damage 2 on balance 3 -> 0 / OT 1; restore 2 -> no balance back, OT and pain stay",
       (0, 1, 1, 10))(lambda: vit(hit(hit(hero(3), ah.DAMAGE, 2).state, ah.RESTORE, 2).state))
OT_TEXT = u"\u041e\u0422 +1"
PAIN_TEXT = u"\u0431\u043e\u043b\u044c +1"
S.case("p1-text", "the message: balance -3, OT +1, pain +1 (the Russian text names the overflow)", True)(
    lambda: (lambda t: OT_TEXT in t and PAIN_TEXT in t)(
        ah.hit_text(lambda k, **kw: i18n.t(k, "ru", **kw), hit(hero(3), ah.DAMAGE, 2).info)))
S.case("p1-pain-source", "the Sources of pain name the entry by its i18n key (no English)", "source.pain_ability")(
    lambda: so.PAIN_SOURCES["ability damage overflow"])

# ------------------------------------------------------------------ P2: heavy load only Str / Dex skills
SKILLS = (Skill("athletics", "str", armor_penalty_applies=True), Skill("acrobatics", "dex", armor_penalty_applies=True),
          Skill("perception", "wis"))


def loaded(load_l=80, **kw):
    """Str 10: light max 59 L (gear.md), 80 L = the heavy load."""
    return Character(items=(Item("rock", "rock", slot="back", weight_l=load_l),), skills=SKILLS, **kw)


S.case("p2-str-dex-wis", "Q441 changed: 80 L -> athletics (Str) -2, acrobatics (Dex) -2, perception (Wis) 0",
       (-2, -2, 0))(lambda: tuple(dv.skill_bonus(loaded(), n) for n in ("athletics", "acrobatics", "perception")))
S.case("p2-wis-armor-flag", "Q441: a Wis skill that takes the armor penalty: no load -2 (only the items part)", 0)(
    lambda: dv.skill_bonus(Character(items=(Item("rock", "rock", slot="back", weight_l=80),),
                                     skills=(Skill("perception", "wis", armor_penalty_applies=True),)), "perception"))
S.case("p2-light", "59 L (light): athletics 0", 0)(lambda: dv.skill_bonus(loaded(59), "athletics"))
S.case("p2-sources", "Sources: athletics has the heavy load row -2, perception none",
       (-2, False))(lambda: (lambda c: (
           sum(r["value"] for r in so.view(c, "skill:athletics")["rows"] if r["name"] == "source.heavy_load"),
           any(r["name"] == "source.heavy_load" for r in so.view(c, "skill:perception")["rows"])))(loaded()))


# ------------------------------------------------------------------ P3: short rest options once each
def rester(**kw):
    """Level 3 (heal 2 + 3 = 5), HP 1/62 (hp_bonus 50), BP 5 (kept over the max: keep_overcap), pain 2, Str / Dex
    damage 1."""
    from wp.core.pain import PainEntry
    ab = dict(Character().abilities)
    ab["str"] = Ability(base=12, damage=1)
    ab["dex"] = Ability(base=12, damage=1)
    ab["con"] = Ability(base=18)
    base = dict(level=3, abilities=ab, hp_current=1, bp_current=5, pain=(PainEntry(2, "hit"),), hp_bonus=50)
    base.update(kw)
    return Character(**base)


def rest(ch, *spends):
    return dispatch(ch, "short_rest", spends=tuple(spends), keep_overcap=True)


S.case("p3-pain-twice", "rest.md (Q446 changed): pain twice in one rest -> refused rest_option_taken",
       "rest_option_taken")(lambda: refused(lambda: rest(rester(), ("pain", {}), ("pain", {}))))
S.case("p3-pain-once", "pain once: pain 2 -> 1, BP 5 + 1 - 1 = 5", (1, 5))(
    lambda: (lambda c: (dv.pain_total(c) - __import__("wp.core.pain", fromlist=["x"]).pain_from_hp(c.hp_current),
                        c.bp_current))(rest(rester(hp_current=62), ("pain", {})).state))
S.case("p3-heal-three", "the heal any number of times: 3 picks -> BP 5 + 1 - 3 = 3, HP 1 + 5 x 4 = 21", (3, 21))(
    lambda: (lambda c: (c.bp_current, c.hp_current))(rest(rester(), ("heal", {}), ("heal", {}), ("heal", {})).state))
S.case("p3-stat-two", "ability damage: one point of ONE ability: Str then Dex -> refused", "rest_option_taken")(
    lambda: refused(lambda: rest(rester(), ("stat", {"stat": "str"}), ("stat", {"stat": "dex"}))))
S.case("p3-stat-one", "ability damage once: Str damage 1 -> 0, Dex stays 1", (0, 1))(
    lambda: (lambda c: (c.abilities["str"].damage, c.abilities["dex"].damage))(
        rest(rester(), ("stat", {"stat": "str"})).state))
S.case("p3-core-taken", "the core: option_taken after one pain, never for the heal", (True, False))(
    lambda: (lambda r: (__import__("wp.core.rest", fromlist=["x"]).option_taken(r, "pain"),
                        __import__("wp.core.rest", fromlist=["x"]).option_taken(r, "heal")))(_core_rest()))


def _core_rest():
    from wp.core import rest as rs
    from wp.model import bridge
    r = rs.start_short_rest(bridge.to_rest(rester()))
    return rs.spend(rs.spend(r, rs.OPT_PAIN), rs.OPT_HEAL)


S.case("p3-reason-text", "the refusal has a Russian text", True)(
    lambda: i18n.t("reason.rest_option_taken", "ru") != "reason.rest_option_taken")


# ------------------------------------------------------------------ P4: round statuses end at the long rest
def statuses(*sts):
    return Character(statuses=tuple(sts))


TIRED = ef.Status("Utomlyon", sid="tired", duration=ef.TICKS, full_ticks=12, remaining=12, active=True)


def after_long(ch):
    r = dispatch(ch, "long_rest")
    return {s.sid: s.active for s in r.state.statuses}, r.info


S.case("p4-tired-gone", "rest.md (Q444 changed): Utomlyon 12 rounds -> gone after the long rest", False)(
    lambda: after_long(statuses(TIRED))[0]["tired"])
S.case("p4-flag-stays", "the same with keep_on_long_rest -> stays (12 rounds left)", (True, 12))(
    lambda: (lambda r: (r.state.statuses[0].active, r.state.statuses[0].remaining))(
        dispatch(statuses(ef.Status("Utomlyon", sid="tired", duration=ef.TICKS, full_ticks=12, remaining=12,
                                    active=True, keep_on_long_rest=True)), "long_rest")))
S.case("p4-until-ended", "an until-ended status -> stays", True)(
    lambda: after_long(statuses(ef.Status("Metka", sid="mark", duration=ef.INFINITE, active=True)))[0]["mark"])
S.case("p4-info", "the info lists what ended (Utomlyon only)", ("Utomlyon",))(
    lambda: tuple(after_long(statuses(TIRED, ef.Status("Metka", sid="mark", active=True)))[1]["ended"]))
S.case("p4-inactive", "an inactive round status: nothing ended, no info", {})(
    lambda: after_long(statuses(ef.deactivate(TIRED)))[1])


def _rage():
    """The catalog rage example (6 rounds, aftermath fatigued x lasted) on, 3 ticks run, then the long rest."""
    from wp.model import aftermath
    from wp.catalog import convert
    e = aftermath.catalog_entry("rage_example")
    ch = Character(statuses=(convert.status_from_entry(e, "rage"),))
    ch = dispatch(ch, "activate_status", sid="rage").state
    for _ in range(3):
        ch = dispatch(ch, "tick").state
    r = dispatch(ch, "long_rest")
    on = sorted(s.name for s in r.state.statuses if s.active)
    return on, len(r.info["ended"]) >= 1


S.case("p4-rage", "Q452: the rage (rounds) ended by the long rest; its aftermath fatigue (rounds) passes in the rest",
       ([], True))(_rage)
S.case("p4-form-field", "the status forms and the catalog schema have the field keep_on_long_rest", (True, True, True))(
    lambda: _fields())


def _fields():
    import json
    root = os.path.join(HERE, "..", "..", "..", "wp")
    forms = json.load(open(os.path.join(root, "app", "data", "forms.json"), encoding="utf-8"))
    schema = json.load(open(os.path.join(root, "catalog", "data", "catalog_schemas.json"), encoding="utf-8"))
    f = forms["forms"]
    st = [x["name"] for x in schema["statuses"]] if "statuses" in schema else \
        [x["name"] for x in schema["kinds"]["statuses"]]
    return ("keep_on_long_rest" in f["statuses"]["fields"], "keep_on_long_rest" in f["statuses_own"]["fields"],
            "keep_on_long_rest" in st)


def _spell_block():
    from wp.commands.catalog_take_cmds import status_block
    rows = status_block({"status_block": [{"name": "a", "keep_on_long_rest": True}, {"name": "b"},
                                          {"name": "c", "keep_on_long_rest": "false"}]})
    return tuple(r.keep_on_long_rest for r in rows)


S.case("p4-catalog-entry", "a status catalog entry with the flag gives a sheet status with it; without it: off",
       (True, False))(lambda: tuple(__import__("wp.catalog.convert", fromlist=["x"]).status_from_entry(
           dict({"id": "x", "name": "x"}, **kw)).keep_on_long_rest for kw in ({"keep_on_long_rest": True}, {})))
S.case("p4-spell-block", "the spell status block row keeps the flag as yes / no (not the text 'False')",
       (True, False, False))(_spell_block)


# ------------------------------------------------------------------ P6: the state below 0 HP
def low(hp=-3):
    return Character(hp_current=hp, balance_current=20)


def tick_hp(state, hp=-3):
    ch = dispatch(low(hp), "set_negative_state", state=state).state
    return dispatch(ch, "tick").state.hp_current


S.case("p6-ticks", "resources.md: HP -3, a tick: dying -> -5, resting -> -4, stabilized -> -3; package 64 (Q453 "
       "changed): none below 0 -> refused negative_state_needed, an old file with none ticks as dying -> -5",
       (-5, -4, -3, "negative_state_needed", -5))(
    lambda: (tick_hp("dying"), tick_hp("resting"), tick_hp("stabilized"), refused(lambda: tick_hp("")),
             dispatch(low(), "tick").state.hp_current))
S.case("p6-refused-hp", "HP 2, dying -> refused (negative_state_hp)", "negative_state_hp")(
    lambda: refused(lambda: dispatch(low(2), "set_negative_state", state="dying")))
S.case("p6-unknown", "an unknown state -> refused", "negative_state_unknown")(
    lambda: refused(lambda: dispatch(low(), "set_negative_state", state="dead")))
S.case("p6-stabilize-warns", "stabilized without auto-stabilize: set, with the warning stabilize_roll",
       ("stabilized", ("stabilize_roll",)))(
    lambda: (lambda r: (r.state.negative_state, tuple(r.info.get("warnings", ()))))(
        dispatch(low(), "set_negative_state", state="stabilized")))
S.case("p6-healed-clears", "healed to 0 -> the state is cleared", None)(
    lambda: dispatch(dispatch(low(), "set_negative_state", state="dying").state, "edit_sheet", hp_current=0
                     ).state.negative_state)


def _window():
    folder = os.path.join(TMP, "sw")
    shutil.rmtree(folder, ignore_errors=True)
    s = Session(os.path.join(folder, "c"), os.path.join(folder, "s"))
    s.new("Hero", low())
    s.dispatch("set_negative_state", state="resting")
    rows = sw.rows(s, sw.ACTIVE)
    st = [r for r in rows if r.place == sw.STATE]
    return (len(st), st[0].name, st[0].remaining, sw.actions(st[0])) if st else None


S.case("p6-window", "status window 'active now': one row, place state, resting, 1 HP per tick, no buttons",
       (1, "resting", 1, ()))(_window)
S.case("p6-view", "the combat view: the HP loss per state (2, 1, 0) and the HP", ({"dying": 2, "resting": 1,
                                                                                    "stabilized": 0}, -3))(
    lambda: (lambda v: (v["negative_loss"], v["hp_current"]))(__import__("wp.app.views", fromlist=["x"]).combat(low())))

if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
