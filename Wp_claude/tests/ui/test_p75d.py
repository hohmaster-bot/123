"""Package 75 B2: the resource bars have one readable thickness (UI/DESIGN_SYSTEM.md 12.3: the big one 20 = HP, the medium
one 14 = every other); the player changes it by group in the editor mode; it is kept in the design profile."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))

from _runner import Suite  # noqa: E402
from _p74_kit import SHOTS, hero, settle  # noqa: E402

from wp.app import bar_sizes as bs  # noqa: E402

S = Suite("test_p75d")


def heights(w):
    return {rid: r.tube.bar_height for rid, r in w.blocks["resources"].rows.items()}


@S.case("uniform", "HP 20, every other bar 14, the class resources and the group Uchyot too", ([20], [14], True))
def _():
    s, w, _p = hero("uniform", size=(1920, 1080))
    h = heights(w)
    w.grab().save(os.path.join(SHOTS, "bars_even_dark.png"))
    return [h.pop("hp")], sorted(set(h.values())), any(k.startswith("pool:") for k in h) and "comfort" in h


@S.case("editor", "outside the editor mode there is no control; in it the group and its thickness: the class resources 22, the "
        "others stay; the design profile of the character keeps it", (True, False, [22], 14, 20, [280, 22]))
def _():
    s, w, _p = hero("editor", size=(1920, 1080))
    b = w.blocks["resources"].bars
    before = b.isHidden()
    s.set_editor_mode(True)
    settle()
    shown = b.isHidden()
    b.group.setCurrentIndex(b.group.findData(bs.POOL))
    b.size.setValue(22)
    settle()
    w.grab().save(os.path.join(SHOTS, "bars_editor_dark.png"))
    h = heights(w)
    return before, shown, sorted({v for k, v in h.items() if k.startswith("pool:")}), h["mana"], h["hp"], \
        list(s.setting(bs.SETTING)["pool"])


@S.case("locked", "the control does nothing outside the editor mode, even called directly", (None, 14))
def _():
    s, w, _p = hero("locked")
    return w.blocks["resources"].bars.change(30), heights(w)["mana"]


@S.case("ticks", "the marks every 5 points stay (12 mana: at 5 and 10), the bars keep an outline and the glass", (2, "glass", "glass"))
def _():
    from wp.ui import tube_logic as tl
    s, w, _p = hero("ticks")
    rows = w.blocks["resources"].rows
    return len(tl.ticks(12, dict(s.setting("resource_segments"))["mana"])), rows["hp"].tube.style_name, rows["comfort"].tube.style_name


sys.exit(S.run())
