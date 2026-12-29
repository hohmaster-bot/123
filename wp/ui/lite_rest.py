"""The window "Everything else" of Lite (package 96.1; drawing ergo_lite_more.html 1): all the tabs of the full window in 452 x 464, the
last one is remembered. It is closed ONLY by its cross, by its button or by its key [OWNER]: no press beside it, no list of targets, no
other card closes it. RestTabs = the block of the tabs itself, RestPart = its plate."""
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout

from wp.ui import hero_memory as hm
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui.lite_parts import Part, px
from wp.ui.ns_tabs import CROSS, NewTabs

MEMORY = "screen_lite_tab"
EXPANDED = "tabs"


class RestTabs(NewTabs):
    """The tabs on the plate; whoever chooses a tab (a card, a wheel) opens the window."""
    lite = None

    def changed(self):
        self.stale = True
        if self.lite is not None:
            self.lite.adapt_soon()

    def picked(self, tab):
        pass                                   # there is no small window that grows by itself here

    def select(self, tab):
        got = super().select(tab)
        if got and self.lite is not None:
            hm.put(self.win, MEMORY, tab)
            self.lite.open_rest(True)
        return got

    def say(self, text, state=""):
        super().say(text, state)
        if text and self.lite is not None and not self.isVisible():
            self.lite.say(text, state)


class RestPart(Part):
    KIND = "rest"

    def __init__(self, lite):
        super().__init__(lite)
        self.setObjectName("lite_rest")
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.lay.setSpacing(0)
        self.top = QHBoxLayout()
        self.words = nk.label("", "title")
        self.sheet, self.cross = nk.Button("", "b", look=lk.OPEN), nk.Button(CROSS, "b", look=lk.OPEN)
        self.sheet.sign, self.cross.sign = lk.RIGHT, ""
        self.sheet.clicked.connect(lambda _=False: self.open_sheet())
        self.cross.clicked.connect(lambda _=False: lite.open_rest(False))
        self.top.addWidget(self.words, 1)
        self.top.addWidget(self.sheet)
        self.top.addWidget(self.cross)
        self.lay.addLayout(self.top)
        self.tabs = lite.engine["tabs"]
        self.lay.addWidget(self.tabs, 1)

    def here(self):
        return self.lite.rest_open

    def open_sheet(self):
        from wp.ui import sheet_window
        return sheet_window.open_sheet(self.win)

    def fill(self, tr, session):
        s = self.scale
        self.words.setText(tr("lite.corner.rest"))
        self.sheet.setText(tr("lite.corner.sheet"))
        self.cross.setToolTip(tr("lite.corner.close"))
        self.top.setContentsMargins(px(s, "pad_x"), px(s, "pad_y"), px(s, "pad_x"), 0)
        self.top.setSpacing(nk.px(s, "between_x"))
        self.sheet.setFixedWidth(round(90 * s))
        self.cross.setFixedWidth(nk.px(s, "button"))

    def begin(self):
        """The tab that was open last on this hero."""
        want = hm.get(self.session, MEMORY, "")
        tabs = self.tabs
        if want in tabs.open_tabs() and want != tabs.tab:
            tabs.bar.setCurrentIndex(tabs.tabs.index(want))

    def want(self, _room):
        return tuple(px(self.scale, "rest_whole" if self.win.expanded == EXPANDED else "rest"))
