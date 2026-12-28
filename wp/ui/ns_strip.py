"""The strip of the creatures in the row of the menu of the new main screen (package 94 B.1): a cell for the hero and for each creature
(Portrait), "More" for the fifth and the rest, "+"."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QFrame, QHBoxLayout

from wp.app import creature_view as cv
from wp.i18n import numbers as num
from wp.ui import creature_play as play
from wp.ui import layout_spec as ls
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import tube_logic as tl
from wp.ui.tube import color

SPEC = ls.SPEC["screen_new"]
MOST = SPEC["px"]["creatures_most"]


class Portrait(QFrame):
    """One cell of the strip, 132 x 26: the name, the HP, under them a thin bar; the open one is marked."""

    def __init__(self, strip, cid, name, hp, tone=""):
        super().__init__()
        self.cid, self.hp, self.strip = cid, hp, strip
        self.setProperty("ns", "cell")
        self.setProperty("look", lk.TAB)            # it changes only what is seen
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(strip.px(SPEC["px"]["creature_w"]), strip.px(SPEC["px"]["creature_h"]))
        self.bar = strip.px(SPEC["px"]["creature_bar"])
        lay = QHBoxLayout(self)
        lay.setContentsMargins(strip.px(6), 0, strip.px(6), self.bar + strip.px(1))
        self.name, self.number = nk.Elided(name, "line"), nk.label(tl_words(hp), "word", Qt.AlignRight)
        nk.paint(self.number, "tone", tone)
        lay.addWidget(self.name, 1)
        lay.addWidget(self.number)

    def text(self):
        return "%s %s" % (self.name.full, self.number.text())

    def setChecked(self, on):
        nk.paint(self, "chosen", bool(on))

    def isChecked(self):
        return bool(self.property("chosen"))

    def click(self):
        self.strip.pick(self.cid)

    def paintEvent(self, event):
        super().paintEvent(event)
        have, most = self.hp
        if not most:
            return
        p, side = QPainter(self), self.strip.px(6)
        r = self.rect().adjusted(side, self.height() - self.bar - 2, -side, -2)
        p.fillRect(r, color(self.strip.win.tokens.get("tube_empty")))
        r.setWidth(int(r.width() * tl.fill(have, most)))
        p.fillRect(r, color(self.strip.win.tokens.get("hp")))
        p.end()

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        if not self.rect().contains(event.position().toPoint()):
            return
        if event.button() == Qt.LeftButton:
            self.click()
        elif event.button() == Qt.RightButton and self.cid:
            self.strip.keeper.apart(self.cid)


def tl_words(hp):
    return num.of(int(hp[0]), int(hp[1])) if hp[1] else "\u2014"


def room(strip):
    """How many cells fit beside the menu, "More" counted: a small window shows fewer, the menu is never covered."""
    bar, px = strip.win.menuBar(), SPEC["px"]
    font = bar.fontMetrics()
    menu = sum(font.horizontalAdvance(a.text().replace("&", "")) + strip.px(px["menu_pad"]) for a in bar.actions() if a.isVisible())
    free = strip.win.width() - menu - strip.px(px["creature_h"] + 2 * px["outer_x"])
    return max(2, min(MOST, free // strip.px(px["creature_w"] + px["creature_gap"])))


def short_names(names):
    """Without the word of a sample before the name and the bracket after it; equal names get a number: "Wolf", "Wolf 2"."""
    out, seen = [], {}
    for name in names:
        word = name.partition(": ")[2] if name.startswith(cv.SAMPLES) else name
        word = word.partition(" (")[0].strip() or name
        word = word[:1].upper() + word[1:]
        seen[word] = seen.get(word, 0) + 1
        out.append(word if seen[word] == 1 else "%s %d" % (word, seen[word]))
    return out


def fill_strip(strip, found, hero, now):
    """The hero, at most four cells, "More", "+"; no creature = nothing here."""
    tr, cells = strip.win.tr, []
    if not found:
        return
    strip.lay.setSpacing(strip.px(SPEC["px"]["creature_gap"]))
    names = short_names([b["head"]["name"] for b in found])
    for at, block in enumerate((None,) + tuple(found)):
        if block is None:
            p = Portrait(strip, "", *hero)
            p.setToolTip(p.name.full)
        else:
            h = block["head"]
            name = names[at - 1] + (" \u00d7%d" % h["count"] if h["count"] > 1 else "")
            p = Portrait(strip, h["id"], name, (h["hp"], h["hp_max"]), "danger" if h["down"] else "")
            p.setToolTip(cv.line(tr, block) + "\n" + tr("creature.strip_tip"))
        cells.append(p)
    most = strip.fitted = room(strip)
    shown = cells if len(cells) <= most else cells[:most - 1]
    chosen = next((c for c in cells if c.cid == now), None)
    if chosen is not None and chosen not in shown:             # the open one is always in sight
        shown = shown[:-1] + [chosen]
    for p in cells:
        p.setChecked(p.cid == now)
        strip.portraits[p.cid] = p
        if p in shown:
            strip.lay.addWidget(p)
        else:
            p.setParent(strip)
        p.setVisible(p in shown)
    rest = [c for c in cells if c not in shown]
    if rest:
        more = strip.more = nk.Button(tr("creature.strip_more", n=len(rest)), "b", look=lk.OPEN)
        more.setFixedSize(strip.px(SPEC["px"]["creature_w"]), strip.px(SPEC["px"]["creature_h"]))
        more.clicked.connect(lambda _=False: nc.actions(strip.win, more, tr("ns.group_tab.creatures"), [
            (c.cid, c.text(), lambda k=c.cid: strip.pick(k)) for c in rest]))
        strip.lay.addWidget(more)
        more.show()
    plus = strip.plus = nk.Button("+", "b", look=lk.OPEN)
    plus.sign = ""
    plus.setToolTip(tr("creature.strip_plus"))
    plus.setFixedSize(strip.px(SPEC["px"]["creature_h"]), strip.px(SPEC["px"]["creature_h"]))
    plus.clicked.connect(lambda _=False: add_card(strip.win, plus))
    strip.lay.addWidget(plus)
    plus.show()


def add_card(win, at):
    """"+": call one, or a new one."""
    from wp.ui.creature_form import open_creature_form
    run = win.creatures.host.run
    return nc.actions(win, at, win.tr("ns.group_tab.creatures"), (
        ("call", win.tr("creature.call"), lambda: play.call(win, run)),
        ("new", win.tr("creature.new"), lambda: open_creature_form(win, run, ""))))
