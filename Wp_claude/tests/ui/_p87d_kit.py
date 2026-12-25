"""The hero of package 87D in the window: a group of the catalog at a level, its weapons in the hands, a combat."""
import re
import sys
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (HERE, HERE.parent / "core", HERE.parent / "model", HERE.parents[2]):
    sys.path.insert(0, str(p))

import _p74_kit as kit  # noqa: E402,F401
import test_p87d_weapons as t  # noqa: E402
from test_p79be import strong  # noqa: E402

from wp.app import strikes as st  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.ui import roll_copy as rc  # noqa: E402

tr = lambda key, **kw: i18n.t(key, "ru", **kw)
STR = 3                                    # the modifier of the strength of this hero: score 16, dexterity 10


ONE = []


def window(name, gid, level, kinds=(), fight=True, off=""):
    """(session, window) with a hero who has the group at the level; kinds = the things in the hands, each with its attack."""
    s, w = ONE[0] if ONE else strong("one")
    ONE[:] = [(s, w)]                      # one window for a whole suite: a new one a case is slow
    ch = t.hero(gid, level, kinds).character
    score = {k: replace(ch.abilities[k], base=v) for k, v in (("str", 16), ("dex", 10))}
    s.new(name, replace(ch, abilities=dict(ch.abilities, **score)))
    w.character_changed()
    for it in [x for x in s.character.items if x.iid.startswith("w")]:
        if it.kind == "weapon" and not any(a.item == it.iid and a.group == gid for a in s.character.attacks):
            r = s.dispatch("add_attack", iid=it.iid, group=gid, grip="two" if it.hands > 1 else "one")
            assert r.ok, (r.reason, r.params)
    st.forget(s)
    w.answer_choice, w.answer_int = "", 1
    s.character = replace(s.character, balance_bonus=60, balance_current=60, in_combat=False)
    if fight:
        assert s.dispatch("start_combat").ok
    w.character_changed()
    return s, w


def text(w):
    return w.clipboard.text


def rolls(w):
    """The formulas of the copied text: ["1d20cs>20+3", "2d4+4"]."""
    return re.findall(r"/r (\S+)", text(w))


def press(w, mid, **kw):
    w.clipboard.text = ""
    rc.copy_maneuver(w, mid, **kw)
    return rolls(w)
