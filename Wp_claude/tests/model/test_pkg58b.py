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


def reason(ch, name, **kw):
    try:
        dispatch(ch, name, **kw)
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

if __name__ == "__main__":
    sys.exit(S.run())
