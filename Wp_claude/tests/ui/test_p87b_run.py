"""Package 87B B-1.13: 5000 random steps over the wheel of the attacks, the list, the doll and Lite: turn, change, drop, delete,
break, double attack, attack, damage, boost, undo, new round, end of the combat, the key let go in the middle of a change. After
every step: no error, at most two hands used, a change of the equipment never changes the actions; at the end the undo leads back
to the character of the start. In processes side by side: 400 steps, with --full the 5000 of the package (some minutes).
Run: python Wp_claude/tests/ui/test_p87b_run.py [--full]"""
import json
import os
import random
import subprocess
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

S = Suite("test_p87b_run")
PART, FULL, PARTS, STEPS, FULL_STEPS = "--part", "--full", 10, 40, 500
SHOWN = 12                                             # the window is drawn again after so many steps at the latest


def world(tag):
    """A fighter with everything: two blades, a dagger, a staff, a shield, a bow with two arrows, a tail, paired techniques."""
    from dataclasses import replace
    from _p87_kit import fighter
    from test_p79be import weapon
    from wp.core.effects import Status
    from wp.model.character import Maneuver, Special
    s, w, one, two = fighter(tag, techniques=2, fight=False)
    more = [weapon(s, w, "Dagger", hand=False, damage_medium="1d4"),
            weapon(s, w, "Staff", hand=False, damage_medium="1d6", hands="2"),
            weapon(s, w, "Axe", hand=False, damage_medium="1d8")]
    ch = s.character
    boosts = (Status("Enemy", sid="enemy", active=False, strike={"hit": 2, "flat": 2}),
              Status("Scout", sid="scout", active=False, strike={"dice": "1d8", "condition": "moved_ge:1"}))
    pair = (Maneuver("two", "Two of a kind", special=Special(with_what="any", pair_kinds=("any",), pair_less=2)),
            Maneuver("fists", "Two fists", required_tags=("unarmed",), special=Special(with_what="unarmed", pair_kinds=("unarmed",),
                                                                                      pair_free=True)))
    s.character = replace(ch, statuses=ch.statuses + boosts, maneuvers=ch.maneuvers + pair, items=tuple(
        replace(it, double=True) if it.name == "Staff" and hasattr(it, "double") else it for it in ch.items))
    w.character_changed()
    return s, w, [x.iid for x in [one, two] + more]


def run(seed, steps=STEPS):
    """[errors]: (step, what, the last line of the error)."""
    from _p87_kit import Key, kit, sw
    from wp.ui import lite_mode
    from PySide6.QtWidgets import QPushButton
    rng = random.Random(seed)
    s, w, things = world("run%d" % seed)
    w.ask_int = lambda *_a, **_k: 2
    bad, caught = [], []
    sys.excepthook = lambda *e: caught.append("".join(traceback.format_exception(*e))[-600:])
    del s._undo[:], s._redo[:]                         # the start of the run is the first state
    first = s.character
    keys = {"now": None}

    def actions():
        c = s.view("combat")["actions"]
        return c["current"], c["max"]

    def wheel(do=None):
        k = keys["now"]
        if k is None or w.radial is not k.m:
            keys["now"] = k = Key(w)
        m = k.m
        what = do or rng.choice(("arm", "arm", "press", "press", "press", "turn", "middle", "release", "cancel", "point"))
        if what == "arm":
            m.next_arm(rng.choice((1, -1)))
        elif what == "turn":
            m.turn()
        elif what in ("press", "point", "release") and m.cells:
            i = rng.randrange(len(m.cells))
            cell, d = m.cells[i], m.disc
            spots = [sw.polar((d.inner + d.big) / 2, i * d.step)]
            spots += [sw.polar((d.big + d.halves) / 2, sum(x) / 2) for x in sw.half_spans(d, i, cell).values()]
            spots += [sw.polar((d.ring + d.reach) / 2, sum(x) / 2) for x in sw.ring_spans(d, i, cell)]
            k.go(*spots[0])
            x, y = rng.choice(spots)
            k.click(x, y) if what == "press" else k.go(x, y)
            if what == "release":
                k.up()
                keys["now"] = None
        elif what == "middle":
            k.click(*k.middle(rng.choice((sw.BOTH, sw.HIT, sw.HURT))))
        elif what == "cancel":
            m.cancel()
            keys["now"] = None
        if keys["now"] is not None and rng.random() < 0.2:
            m.detail(), m.grab()

    def listed():
        """A press in the list of the attacks (the full window, or Lite when it is on)."""
        lite = lite_mode.of(w)
        found = [b for v in w.blocks["combat"].attack_list.widgets.values() for b in v.values() if isinstance(b, QPushButton) and b.isEnabled()]
        if lite.on and lite.lite is not None:
            found = [b for b in lite.lite.findChildren(QPushButton) if b.isEnabled() and b.objectName() == "small"] or found
        if found:
            rng.choice(found).click()

    def equip():
        """The doll: into the hands, off; the actions stay as they were."""
        was = actions()
        iid = rng.choice(things)
        s.dispatch(rng.choice(("equip_hands", "unequip_hands")), iid=iid)
        if s.character.in_combat and actions() != was:
            bad.append((n, "equip changed the actions", str((was, actions()))))

    def spoil():
        """A thing breaks, is mended or is deleted, also while the wheel is open."""
        iid = rng.choice(things)
        if rng.random() < 0.15:
            s.dispatch("remove_item", iid=iid)
        else:
            s.dispatch("set_item_hp", iid=iid, value=rng.choice((0, 1, 50)))

    def time_():
        s.dispatch(rng.choice(("next_round", "next_turn", "start_combat", "start_combat", "end_combat", "move", "restore_actions")))

    def undo():
        for _n in range(rng.randrange(1, 4)):
            s.undo()

    def lite():
        w.actions["lite"].trigger()

    kinds = (wheel,) * 9 + (listed,) * 4 + (equip,) * 3 + (undo,) * 2 + (time_,) * 2 + (spoil,)
    for n in range(steps):
        step = lite if n % 199 == 198 else rng.choice(kinds)
        try:
            step()
            if step is not wheel or n % SHOWN == 0:
                w.character_changed()
                kit.settle(1)
        except Exception:                              # noqa: BLE001 - whatever falls is the finding
            bad.append((n, step.__name__, traceback.format_exc()[-900:]))
            keys["now"] = None
        for x in caught:
            bad.append((n, step.__name__ + " (slot)", x))
        del caught[:]
        if w.messages and any("Traceback" in m or "Error" in m for m in w.messages):
            bad.append((n, step.__name__ + " (said)", w.messages[-1]))
            del w.messages[:]
        held = s.view("items")["gear"].get("hands_used", 0) if isinstance(s.view("items")["gear"], dict) else 0
        if isinstance(held, (int, float)) and held > 2:
            bad.append((n, step.__name__, "hands %s" % held))
        if len(bad) > 5:
            break
    if w.radial is not None:
        w.radial.cancel()
    while s.can_undo():
        s.undo()
    return bad, first, s.character


def same(a, b):
    """The fields in which two characters differ (the log and what an undo never takes back are not asked)."""
    from dataclasses import fields
    from wp.app import session
    skip = set(session.KEEP_CURRENT) | {"log"}
    return [f.name for f in fields(a) if f.name not in skip and getattr(a, f.name) != getattr(b, f.name)]


def part(seed, steps):
    bad, first, last = run(seed, steps)
    return [list(map(str, x)) for x in bad] + [["end", "undo", f] for f in same(first, last)]


@S.case("random", "random steps: no error, no third hand, no lost action, the undo leads back to the start", [])
def _():
    steps = FULL_STEPS if FULL in sys.argv else STEPS
    runs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), PART, str(i), str(steps)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            for i in range(PARTS)]
    got = [json.loads(r.communicate()[0].decode("ascii").strip().splitlines()[-1]) for r in runs]
    return [b for bad in got for b in bad][:5]


if __name__ == "__main__":
    if PART in sys.argv:
        print(json.dumps(part(int(sys.argv[-2]), int(sys.argv[-1]))))
        sys.exit(0)
    sys.exit(S.run())
