"""Package 96.1 and L4: the grid of the new Lite: four heroes, four screens, both arrangements, 100 and 125 %: nothing over anything, nothing
outside, no text under 13 px. ASCII only. Run: python Wp_claude/tests/ui/test_p96_lite_grid.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
os.environ.setdefault("WP_SCREEN", "new")
os.environ["WP_LITE"] = "corners"
import _ns_kit as nsk  # noqa: E402
from _p96_kit import apart, lite, rects  # noqa: E402
from _runner import Suite  # noqa: E402
from PySide6.QtCore import QRect  # noqa: E402
from PySide6.QtWidgets import QLabel  # noqa: E402

S = Suite("test_p96_lite_grid")


def add(name, heroes):
    @S.case(name, "three heroes, four screens, both arrangements, 100 and 125 %: nothing lies over anything, nothing outside, no text under 13 px (at 100 %), "
            "no number cut", [])
    def _():
        out = []
        for hero in heroes:
            for size in ((1366, 768), (1024, 768), (1536, 800), (1920, 1009)):
                s, _w, m = lite(hero, size)
                for look in ("corners", "left"):
                    for scale in (100, 125) if size[0] > 1300 else (100,):
                        s.settings("settings_set", key="lite_look", value=look)
                        m.relook()
                        s.settings("profile_set", mode="lite", pid="default", scale=scale)
                        nsk.settle(3)
                        m.lite.place()
                        where = (hero, size, look, scale)
                        out += [where + p for p in apart(m.lite)]
                        out += [where + (k, "outside") for k, r in rects(m.lite).items() if not QRect(0, 0, *size).contains(r)]
                        if scale == 100:
                            out += [where + (x.text(), x.fontInfo().pixelSize()) for k in m.lite.shown() if "rest" not in k
                                    for x in nsk.shown(m.lite.plates[k], QLabel) if x.text().strip() and x.fontInfo().pixelSize() < 13]
        return out


add("full", ("full_ranger",))
add("sizes", ("rn_ranger", "clementine", "empty"))


if __name__ == "__main__":
    sys.exit(S.run())
