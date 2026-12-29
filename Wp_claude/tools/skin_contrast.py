"""Package 97, 6.1: the contrast of every text of the real window, measured on its pixels: the ink of a label or a button against the middle colour of
what lies under it, in every tab, in the fight and in the cards. python Wp_claude/tools/skin_contrast.py [style ...]
Prints the worst ones under 4.5 : 1 (3 : 1 from 19 px bold); nothing below = all can be read."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("WP_SCREEN", "new")
sys.path.insert(0, os.path.join(HERE, "..", "tests", "ui"))
import _ns_kit as nsk  # noqa: E402
from PySide6.QtCore import QPoint, QRect  # noqa: E402
from PySide6.QtWidgets import QCheckBox, QComboBox, QLabel, QLineEdit, QPushButton  # noqa: E402

from wp.theme import contrast as ct  # noqa: E402
from wp.theme import themes  # noqa: E402
from wp.ui import ns_kit as nk  # noqa: E402

TABS = ("skills", "doll", "inventory", "summons", "class", "race", "training", "downtime", "journal", "base")
NEAR = 90                              # a pixel this near to the ink is a part of a letter


def under(im, r, ink):
    """The middle colour of the pixels that are no letter."""
    px = [im.pixelColor(x, y) for x in range(r.left() + 1, r.right(), max(1, r.width() // 24)) for y in range(r.top() + 2, r.bottom() - 1, 2)]
    px = [c for c in px if abs(c.red() - ink.red()) + abs(c.green() - ink.green()) + abs(c.blue() - ink.blue()) > NEAR]
    if len(px) < 6:
        return None
    px.sort(key=lambda c: c.lightness())
    return px[len(px) // 2]


def faults(top, where):
    im, out, seen = top.grab().toImage(), [], 0
    for w in top.findChildren(QLabel) + top.findChildren(QPushButton) + top.findChildren(QCheckBox) + top.findChildren(QComboBox) + top.findChildren(QLineEdit):
        text = w.currentText() if isinstance(w, QComboBox) else w.text()
        if not w.isVisibleTo(top) or not text or w.width() < 8 or w.height() < 10 or w.visibleRegion().isEmpty():
            continue
        ink = w.ink() if isinstance(w, nk.Button) else w.palette().color(w.foregroundRole())
        r = QRect(w.mapTo(top, QPoint(0, 0)), w.size()).intersected(top.rect())
        back = under(im, r, ink)
        seen += 1
        got = 1.0 if back is None else ct.contrast_ratio(ink.name(), back.name())
        px = w.font().pixelSize()
        if got < (3.0 if px >= 19 and w.font().bold() else 4.5):
            out.append((round(got, 2), where, text[:28], ink.name(), back.name() if back is not None else "the same", type(w).__name__))
    return seen, out


def main(styles):
    s, w = nsk.window("full_ranger", (1366, 768), 1.0, fight=True)
    for tid in styles or themes.STYLES[themes.PLAIN] + themes.STYLES[themes.SPECIAL]:
        w.choose_theme(tid)
        nsk.settle(4)
        seen, bad = 0, []
        tabs = next(b for b in w.board.parts.values() if hasattr(b, "show_tab"))
        for tab in TABS:
            tabs.show_tab(tab)
            nsk.settle(4)
            n, found = faults(w, tab)
            seen, bad = seen + n, bad + [f for f in found if f[2:] not in [b[2:] for b in bad]]
        for b in [x for x in w.board.findChildren(nk.Button) if x.isVisibleTo(w.board) and x.property("look") == "open" and x.sign == "down" and x.text()][:9]:
            w.card = None
            b.click()
            card = getattr(w, "card", None)
            if card is not None:
                card.show()
                nsk.settle(2)
                n, found = faults(card, "card " + b.text())
                seen, bad = seen + n, bad + found
                card.close()
        print("%s: %d texts, too weak %d" % (tid, seen, len(bad)))
        for f in sorted(bad)[:14]:
            print("   ", ascii(f) if sys.stdout.encoding.lower() != "utf-8" else f)


if __name__ == "__main__":
    main(tuple(sys.argv[1:]))
