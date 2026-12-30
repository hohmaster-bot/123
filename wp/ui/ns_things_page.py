"""THE page "Things" (package 102, A13 [OWNER 30 Dec 05:10-05:15]; the drawing ergo/things.html): one column, four sections one under the other: the
doll, the unload, the bag, the base; a press on a heading folds its section, the hero remembers it; one vertical bar for the whole page. The sections
are the pages of ns_things.py (their commands, rows and buttons), the four tab ids stay: "open the bag" = this page at the bag. On top one line of
the brands."""
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QHBoxLayout, QLabel, QScrollArea, QVBoxLayout, QWidget

from wp.app import gear_data as gd
from wp.app import org_data
from wp.i18n import numbers as num
from wp.ui import gear_logic as gl
from wp.ui import hero_memory as hm
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk

SECTIONS = ("doll", "pouch", "inventory", "base")
FOLDED = "screen_things_folded"
MOST = 800                             # px at 100 %: the unfolded page is the same column, not wider


class Head(QWidget):
    """The strip of a section: its name, how full it is in a frame of a number, the sign of folding."""

    def __init__(self, on_press):
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        self.button = nk.Button("", "plain", look=lk.OPEN)
        self.button.setProperty("section", True)
        nk.paint(self.button, "left", True)
        self.button.clicked.connect(lambda _=False: on_press())
        lay.addWidget(self.button)
        self.count = nk.framed("")
        self.count.setParent(self.button)
        self.count.setAttribute(Qt.WA_TransparentForMouseEvents)

    def put(self, text, count, is_open, scale):
        self.button.setText(text)
        self.button.sign = lk.UP if is_open else lk.RIGHT
        self.button.setFixedHeight(nk.px(scale, "button"))
        self.button.setAccessibleName("%s, %s" % (text, count))
        self.count.setText(count)
        self.count.adjustSize()
        x = self.button.fontMetrics().horizontalAdvance(text) + round(28 * scale)
        self.count.move(x, (self.button.height() - self.count.height()) // 2)
        self.count.show()


class ThingsPage(QWidget):
    def __init__(self, tabs, make):
        """make(tab) = the page of a section, built as always."""
        super().__init__()
        self.tabs, self.heads, self.pages, self.shown_now = tabs, {}, {}, ()
        self.area = QScrollArea()
        self.area.setObjectName("list_area")
        self.area.setWidgetResizable(True)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        inner = QWidget()
        inner.setObjectName("list_inner")
        wide = QHBoxLayout(inner)
        wide.setContentsMargins(0, 0, 0, 0)
        self.column = QWidget()
        self.column.setObjectName("list_inner")
        wide.addWidget(self.column, 1)
        wide.addStretch(0)
        self.lay = QVBoxLayout(self.column)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.brands = QLabel()
        self.brands.setProperty("ns", "word")
        self.brands.setTextFormat(Qt.PlainText)
        self.brands.setWordWrap(True)
        self.lay.addWidget(self.brands)
        self.area.setWidget(inner)
        for tab in SECTIONS:
            self.heads[tab] = Head(lambda t=tab: self.turn(t))
            page = self.pages[tab] = make(tab)
            self.lay.addWidget(self.heads[tab])
            self.lay.addWidget(page)
            page.live_in(self.area)
        self.lay.addStretch(1)

    # ------------------------------------------------------------ folding
    def folded(self):
        return tuple(hm.get(self.tabs.session, FOLDED, ()) or ())

    def turn(self, tab, on=None):
        """Fold or unfold (on = True: unfolded)."""
        fold = tab not in self.folded() if on is None else not on
        if fold != (tab in self.folded()):
            hm.turned(self.tabs.win, FOLDED, tab, fold)
        self.arrange()

    def go_to(self, tab):
        """"Open the bag": its section is open and stands at the top."""
        if tab in self.folded():
            self.turn(tab, True)

        def scroll():
            if nk.alive(self) and nk.alive(self.heads[tab]):
                self.area.verticalScrollBar().setValue(self.heads[tab].y())
        self.lay.activate()
        scroll()
        QTimer.singleShot(0, self, scroll)

    # ------------------------------------------------------------ show
    def arrange(self):
        """The headings with their counts, which sections are seen, the line of the brands."""
        tr, s = self.tabs._tr, self.tabs.session
        if tr is None or s is None or s.character is None:
            return
        scale, away, there = float(self.tabs.scaled), self.folded(), self.tabs.open_tabs()
        self.column.setMaximumWidth(round(MOST * scale))
        self.lay.setSpacing(nk.px(scale, "between_y"))
        for tab in SECTIONS:
            self.heads[tab].setVisible(tab in there)
            self.heads[tab].put(tr("ns.things.section." + tab), self.count(tr, s, tab), tab not in away, scale)
            self.pages[tab].setVisible(tab in there and tab not in away)
        self.show_brands(tr, s)

    @staticmethod
    def count(tr, s, tab):
        v = s.view("items")
        if tab == "doll":
            used, most = len({i for _e, i in gl.doll_rows(v) if i}), len(gd.ENTRY_IDS)
        elif tab == "inventory":
            used, most = v["load"]["carried_l"], v["load"]["heavy_max_l"]
        else:
            used, most = v["gear"][tab][:2]
        return tr("ns.of", n=num.plain(used), most=num.plain(most))

    def show_brands(self, tr, s):
        """One brand: its name, how many things, what works now. Two: all of them grey with the warning (RULES/modules.md); never a line for each."""
        text, tip, works = org_data.brand_line(s, tr)
        self.brands.setVisible(bool(text))
        self.brands.setText(text)
        self.brands.setToolTip(tip)
        nk.paint(self.brands, "ns", "line" if works else "word")
