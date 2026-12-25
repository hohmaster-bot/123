"""Package 87D part K2: every technique of the twelve documents pressed in the window by a hero of its level with its weapon: the price
is the one of the entry, a text comes, one undo brings everything back.
Run: python Wp_claude/tests/ui/test_p87d_press.py"""
import os
import sys
from dataclasses import replace

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _p87d_kit as kit  # noqa: E402
from _runner import Suite  # noqa: E402

from wp.ui import weapon_ask  # noqa: E402

S, t = Suite("test_p87d_press"), kit.t
text, press = kit.text, kit.press


@S.case("press-all", "every technique: its price is paid, a text comes, ONE undo brings everything back", ())
def _():
    wrong, n = [], 0
    for gid, tid, name, kinds, level, what, pair in t.every():
        if what != "maneuver":
            continue
        held = t.hold(gid, kinds, what, pair)
        lv = max(level, t.need_of(gid, held[0]) if held else 0)
        s, w = kit.window("k%s_%s" % (gid, tid), gid, lv, held)
        w.answer_choice = weapon_ask.ANYWAY
        raw = next(m for m in t.GROUPS[gid]["granted_maneuvers"] if m["id"] == tid)
        was = s.character
        got = press(w, "%s.%s" % (gid, tid)) or text(w)
        now, n = s.character, n + 1
        paid = (was.balance_current - now.balance_current, 3 - (3 if now.actions_current is None else now.actions_current),
                1 if now.reactions_current is not None else 0)
        want = (raw.get("cost_balance", 0), raw.get("actions", 1), raw.get("cost_reactions", 0))
        assert s.undo()
        back = replace(s.character, log=(), log_seq=0) == replace(was, log=(), log_seq=0)
        if paid != want or not got or not back:
            wrong.append((gid, name, "paid", paid, "want", want, "text", bool(got), "back", back))
    for x in wrong:
        print("   ", *x)
    print("    techniques pressed", n)
    return tuple(wrong)


if __name__ == "__main__":
    sys.exit(S.run())
