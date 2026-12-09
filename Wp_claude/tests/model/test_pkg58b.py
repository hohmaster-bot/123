"""Package 58 P1 / P2 numbers (by hand from RULES):
- P1 (races.md "Combat pressure" = defense.md "Morale (battle)"): set_morale only in combat; the scale -10..+10; the
  bonus = trunc(scale / 2): 3 -> +1, -4 -> -2, -1 -> 0, 10 -> +5; +1 from 10 stays 10 with the warning morale_clamped;
  set -15 -> -10 (warned); out of combat refused (morale_out_of_combat); the end of combat resets 0; the combat view
  names the stored scale, the effects, the bonus, the mood (<= -5 losing, >= 5 winning).
- P2 (injuries.md "Healing rating"): remove_injury of a healed injury costs no OT and gives no OT back; a permanent
  injury is removed with the warning injury_permanent (warn, never block); add_injury with too little OT: not_enough_ot.
Run: python Wp_claude/tests/model/test_pkg58b.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.app import views  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.core.injuries import Injury  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402

S = Suite("test_pkg58b")


def reason(ch, cmd, **kw):
    try:
        dispatch(ch, cmd, **kw)
    except CommandError as e:
        return e.reason
    return "allowed"


def fight():
    return dispatch(ck.hero(), "start_combat").state


def scale_bonus(ch, **kw):
    r = dispatch(ch, "set_morale", **kw)
    return r.state.morale_scale, dv.morale_bonus(r.state), tuple(r.info.get("warnings", ()))


S.case("bonus-3", "scale 3 -> bonus +1", (3, 1, ()))(lambda: scale_bonus(fight(), value=3))
S.case("bonus-minus-4", "scale -4 -> bonus -2", (-4, -2, ()))(lambda: scale_bonus(fight(), value=-4))
S.case("bonus-minus-1", "scale -1 -> bonus 0 (towards 0)", (-1, 0, ()))(lambda: scale_bonus(fight(), delta=-1))
S.case("bonus-10", "scale 10 -> bonus +5", (10, 5, ()))(lambda: scale_bonus(fight(), value=10))
S.case("clamp-up", "+1 from 10 stays 10, warned", (10, 5, ("morale_clamped",)))(
    lambda: scale_bonus(dispatch(fight(), "set_morale", value=10).state, delta=1))
S.case("clamp-down", "set -15 -> -10 (bonus -5), warned", (-10, -5, ("morale_clamped",)))(
    lambda: scale_bonus(fight(), value=-15))
S.case("out-of-combat", "out of combat: refused", "morale_out_of_combat")(
    lambda: reason(ck.hero(), "set_morale", delta=1))


def _end():
    ch = dispatch(fight(), "set_morale", value=6).state
    return dispatch(ch, "end_combat").state.morale_scale


S.case("end-resets", "the end of combat resets the scale to 0", 0)(_end)


def _view():
    out = []
    for n in (-5, -4, 4, 5):
        m = views.combat(dispatch(fight(), "set_morale", value=n).state)["morale"]
        out.append((m["stored"], m["scale"], m["bonus"], m["mood"], m["min"], m["max"]))
    return out


S.case("view", "the combat view: stored, scale, bonus, the mood at -5 / 5, the limits -10 / 10",
       [(-5, -5, -2, "losing", -10, 10), (-4, -4, -2, "", -10, 10), (4, 4, 2, "", -10, 10),
        (5, 5, 2, "winning", -10, 10)])(_view)


def _heal():
    ch = replace(ck.hero(), trauma=7)
    ch = dispatch(ch, "add_injury", severity="light").state
    jid = ch.injuries[-1].jid
    r = dispatch(ch, "remove_injury", injury_id=jid)
    return ch.trauma, len(r.state.injuries), r.state.trauma, tuple(r.info.get("warnings", ()))


S.case("heal-no-ot", "OT 7, a light injury (-2 = 5); healed: removed, OT stays 5, no warning", (5, 0, 5, ()))(_heal)


def _permanent():
    ch = dispatch(replace(ck.hero(), injuries=(Injury("scar", "heavy", 1, permanent=True),)), "start_combat").state
    jid = ch.injuries[0].jid
    r = dispatch(ch, "remove_injury", injury_id=jid)
    return len(r.state.injuries), tuple(r.info.get("warnings", ()))


S.case("permanent-warns", "a permanent injury: removed with the warning (never blocked)", (0, ("injury_permanent",)))(
    _permanent)
S.case("not-enough-ot", "a medium injury at OT 3: not_enough_ot", "not_enough_ot")(
    lambda: reason(replace(ck.hero(), trauma=3), "add_injury", severity="medium"))

# ------------------------------------------------------------------ P3 add an item, P4 skills
def _own_item():
    r = dispatch(ck.hero(), "add_own_item", name="rope", weight_l=3, quantity=2, slot="belt")
    it = r.state.items[-1]
    pouch = dispatch(ck.hero(), "add_own_item", name="flask", weight_l=12, place="pouch")
    return ((it.weight_l, it.quantity, it.slot, it.carried, it.source), tuple(pouch.info["warnings"]),
            reason(ck.hero(), "add_own_item", name="x", weight_l=-1),
            reason(ck.hero(), "add_own_item", name="x", quantity=0))


S.case("own-item", "add_own_item: rope 3 L x 2, slot belt, carried, own; a 12 L flask in the unload (10 L, consumables) warns twice; "
       "weight -1 / quantity 0 refused", ((3, 2, "belt", True, "own"), ("pouch_over", "pouch_not_consumable"), "out_of_range",
                                          "out_of_range"))(_own_item)


def _skill_sources():
    from wp.model import sources
    from wp.model.character import Skill
    from wp.core.effects import Effect, Status
    ch = replace(ck.hero(), skills=(Skill("know_magic", tier="advanced", ranks=1, stat="int"),))
    st = Status("lore", effects=(Effect("skill:know_magic", 2, "competence"),))
    ch = dispatch(ch, "add_status", status=st, active=True).state
    v = sources.view(ch, "skill:know_magic")
    rows = [(r["name"], r["value"]) for r in v["rows"] if r["value"]]
    return v["total"], dv.skill_bonus(ch, "know_magic"), rows, sources.known(ch, "skill:nope")


S.case("skill-sources", "skill sources: ranks 1 + advanced 3 + the status 'lore' +2 competence (+ Int mod of the "
       "hero) = the skill bonus, the status named; an unknown skill is not a number",
       (6 + dv.ability_mod(ck.hero(), "int"), 6 + dv.ability_mod(ck.hero(), "int"),
                                  [("source.skill_ranks", 1), ("source.skill_tier", 3), ("lore", 2)]
                                  + ([("stat.int", dv.ability_mod(ck.hero(), "int"))]
                                     if dv.ability_mod(ck.hero(), "int") else []), False))(_skill_sources)


def _remove_skill():
    from wp.model.character import Skill
    ch = replace(ck.hero(), skills=(Skill("know_magic", tier="advanced", ranks=1, stat="int"), Skill("search", stat="int")))
    r = dispatch(ch, "remove_taken", collection="skills", oid="know_magic")
    return tuple(s.name for s in r.state.skills), r.state.training == ch.training


S.case("remove-skill", "remove_taken of a skill: only that skill goes, no training refunded", (("search",), True))(
    _remove_skill)

# ------------------------------------------------------------------ P5 notes, P8 warnings
def _delete_note():
    from wp.core.triggers import TriggerNote
    ch = replace(ck.hero(), trigger_notes=(TriggerNote("tn1", "pack:x", "prof_1", "manual", "a"),
                                           TriggerNote("tn2", "pack:x", "prof_2", "manual", "b")), trigger_counter=2)
    r = dispatch(ch, "delete_trigger_note", nid="tn1")
    return tuple(n.nid for n in r.state.trigger_notes), r.state.trigger_counter, reason(ch, "delete_trigger_note",
                                                                                        nid="tn9")


S.case("delete-note", "delete_trigger_note: the note goes, the counter stays (ids never reused); unknown refused",
       (("tn2",), 2, "not_found"))(_delete_note)


class _Session:
    def __init__(self, ch):
        self.character = ch

    def catalog(self, kind):
        from wp.catalog import store as cs
        return cs.load_shipped(kind)


def _warning_texts():
    from wp.app import ui_data
    from wp.model.character import Feat
    ch = replace(ck.hero(), feats=(Feat("a1", title="Alpha", group="g1"), Feat("b1", title="Beta", group="g1")))
    tr = lambda key, values=(), **kw: "%s|%s" % (key, ",".join(str(v) for v in values))  # noqa: E731
    return ui_data.warning_texts(_Session(ch), tr, ("base_over", ("group_over", "g1", 2, 1), ("needs", "a1", "b1"),
                                                    ("prof_over_level", 2, 1)))


S.case("warning-texts", "P8: warnings by names: an id stays a key; a group shows the names of its abilities; needs "
       "names both abilities; numbers kept", ["warning.base_over|", "warning.group_over|Alpha, Beta,2,1",
                                             "warning.needs|Alpha,Beta", "warning.prof_over_level|2,1"])(_warning_texts)

# ---------------------------------------------------------------- P7 (GP60): not enough training has its own reason
def _poor():
    from wp.i18n import i18n
    out = []
    for cmd, kw in (("buy_ability", {"name": "str"}), ("buy_reaction", {})):
        try:
            dispatch(ck.hero(training=100), cmd, **kw)
        except CommandError as e:
            out.append((e.reason, tuple(e.params["values"]), i18n.text_for(e, "ru")))
    return out


# Str 10 -> 11: 150 x max(1, new mod 0) = 150 (training.md); a 2nd reaction: 200 x 2 = 400; both > 100
S.case("not-enough-training", "GP60: buying with 100 training: Str +1 (150) and a reaction (400) are refused with "
       "not_enough_training, the price and the balance in the Russian text",
       [("not_enough_training", (150, 100), "\u041d\u0435 \u0445\u0432\u0430\u0442\u0430\u0435\u0442 \u0442\u0440\u0435\u043d\u0438\u0440\u043e\u0432\u043a\u0438: \u043d\u0443\u0436\u043d\u043e 150, \u0435\u0441\u0442\u044c 100"),
        ("not_enough_training", (400, 100), "\u041d\u0435 \u0445\u0432\u0430\u0442\u0430\u0435\u0442 \u0442\u0440\u0435\u043d\u0438\u0440\u043e\u0432\u043a\u0438: \u043d\u0443\u0436\u043d\u043e 400, \u0435\u0441\u0442\u044c 100")])(_poor)


if __name__ == "__main__":
    sys.exit(S.run())
