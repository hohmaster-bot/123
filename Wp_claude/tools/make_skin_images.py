"""Package 97: the pictures of the skins that lie in wp/theme/data/skins, made once by the painters themselves (never at the start of the program):
<skin>/<state>.png = an ordinary button 60 x 28 at three times its size, its ends 9 px (qss_template.json "skin": border-image), and
neon_honeycomb.png. The wood, the paper and the weave came with the drawings. Run again after a change of a painter or of its colours.
python Wp_claude/tools/make_skin_images.py"""
import math
import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))

from PySide6.QtCore import QRect, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPainter, QPen  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from wp.theme import qss, themes  # noqa: E402
from wp.ui import skins  # noqa: E402
from wp.ui.skins.base import polygon  # noqa: E402
from wp.ui.skins.textures import FOLDER  # noqa: E402

TIMES, WIDE, HIGH = 3, 60, 28
STATES = {"button": {}, "over": {"over": True}, "down": {"down": True}, "on": {"on": True}, "off": {"off": True}, "focus": {"focus": True},
          "on_focus": {"on": True, "focus": True}, "main": {"main": True}, "main_over": {"main": True, "over": True},
          "main_down": {"main": True, "down": True}, "main_focus": {"main": True, "focus": True}, "danger": {"danger": True},
          "danger_over": {"danger": True, "over": True}}
CELL, ROWS, COLUMNS = 11, 8, 20        # the honeycomb: the side of a cell, how many make the tile


def buttons(entry):
    look = skins.dress(qss.scaled(entry), 1.0)
    folder = os.path.join(FOLDER, entry["skin"])
    os.makedirs(folder, exist_ok=True)
    for name, st in STATES.items():
        im = QImage(WIDE * TIMES, HIGH * TIMES, QImage.Format_ARGB32_Premultiplied)
        im.fill(Qt.transparent)
        p = QPainter(im)
        p.scale(TIMES, TIMES)
        look.button(p, QRect(0, 0, WIDE, HIGH), "act", skins.State(**st))
        p.end()
        im.save(os.path.join(folder, name + ".png"))


def honeycomb():
    wide, high = round(CELL * math.sqrt(3) * COLUMNS), CELL * 3 * ROWS // 2
    im = QImage(wide, high, QImage.Format_ARGB32_Premultiplied)
    im.fill(Qt.transparent)
    p = QPainter(im)
    p.setRenderHint(QPainter.Antialiasing)
    line = QColor("#2fe0f5")
    line.setAlphaF(0.10)
    p.setPen(QPen(line, 0.8))
    step = wide / COLUMNS
    for j in range(-1, ROWS + 2):
        for i in range(-1, COLUMNS + 2):
            x, y = i * step + (j % 2) * step / 2, j * CELL * 1.5
            p.drawPath(polygon([(x + CELL * math.cos(math.radians(30 + 60 * t)), y + CELL * math.sin(math.radians(30 + 60 * t))) for t in range(4)], False))
    p.end()
    im.save(os.path.join(FOLDER, "neon_honeycomb.png"))


def main():
    app = QApplication.instance() or QApplication([])
    skins.fonts()
    for e in themes.shipped().entries:
        if e.get("skin"):
            buttons(e)
    honeycomb()
    size = sum(os.path.getsize(os.path.join(f, n)) for f, _d, names in os.walk(FOLDER) for n in names)
    print("skins: %.1f MB" % (size / 1e6))
    return app


if __name__ == "__main__":
    main()
