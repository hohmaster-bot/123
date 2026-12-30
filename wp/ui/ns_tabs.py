"""The tabs of the new main screen (package 94; package 95 N1): the groups in two rows of four equal columns, no "More"; under them the
pages of the open group in ONE row when it has several. In a narrow window (layout_spec.json narrow_tabs) the groups are a column at the right edge and a
press opens the tab as a panel over the middle of the screen, with a cross. The pages are those of work_tabs.py. A tab no group
knows (a new one) stands at the end. The page of the characteristics stands in no row: each has its card (tab_in_cards)."""
import importlib

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from wp.i18n import numbers as num
from wp.ui.skins.sheet import Sheet
from wp.ui import gear_logic as gl
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_wide as nw
from wp.ui.layout_spec import SPEC
from wp.ui.tab_pages import is_expanded
from wp.ui.work_tabs import TabsBlock

GROUPS = SPEC["screen_new"]["tab_groups"]
COUNTED = ("doll", "inventory", "pouch", "base")
THINGS = "things"
CROSS = "\u2715"
COLUMNS, IN_CARDS = SPEC["screen_new"]["tab_columns"], tuple(SPEC["screen_new"]["tab_in_cards"])
PAGE_COLUMNS = max(len(tabs) for _g, tabs in GROUPS)      # the pages of a group: one row
LEAST_WORK = 180                       # px at 100 %: the least height of a page


class Panel(Sheet):
    """The open tab over the middle of a narrow window."""

    def __init__(self):
        super().__init__()
        self.setObjectName("block")
        self.lay = QVBoxLayout(self)
        self.hide()


class NewTabs(TabsBlock):
    PAGES_OWN = {"skills": ("wp.ui.ns_skills", "NewSkills"), "spells": ("wp.ui.ns_spells", "NewSpells"),
                 "summons": ("wp.ui.ns_beasts", "NewSummons"), "inventory": ("wp.ui.ns_things", "NewBag"),
                 "pouch": ("wp.ui.ns_things", "NewPouch"), "base": ("wp.ui.ns_things", "NewBase"), "doll": ("wp.ui.ns_things", "NewDoll"),
                 "training": ("wp.ui.ns_training", "NewTraining"), "downtime": ("wp.ui.ns_downtime", "NewDowntime"),
                 "class": ("wp.ui.ns_hero", "NewClass"), "race": ("wp.ui.ns_hero", "NewRace"), "feats": ("wp.ui.ns_hero", "NewFeats"),
                 "injuries": ("wp.ui.ns_life", "NewInjuries"), "drives": ("wp.ui.ns_life", "NewDrives"), "narrative": ("wp.ui.ns_life", "NewNarrative")}

    def __init__(self, pid, item, shell):
        self.things = None                    # the one page of the four places (ns_things_page.py)
        super().__init__(pid, item, shell)
        for w in (self.stack, self.message, self.pin_row):
            self.box.removeWidget(w)
        self.pin_row.setParent(None)
        self.old = nk.store(self)
        self.pin_row.setParent(self.old)
        self.narrow, self.shut, self.scaled = False, True, 1.0
        self.groups_row, self.pages_row = nk.Grid(COLUMNS), nk.Grid(PAGE_COLUMNS)
        self.group_buttons, self.page_buttons, self.last = {}, {}, {}
        for gid, _tabs in GROUPS:
            b = self.group_buttons[gid] = nk.Button("", "b", look=lk.TAB)
            b.setCheckable(True)
            b.clicked.connect(lambda _=False, g=gid: self.open_group(g))
        self.pages_place = QHBoxLayout()
        self.pages_place.setContentsMargins(0, 0, 0, 0)
        self.pages_place.addWidget(self.pages_row, 1)
        self.cross = nk.Button(CROSS, "b", look=lk.OPEN)
        self.cross.sign = ""
        self.cross.clicked.connect(lambda _=False: self.close_panel())
        self.pages_place.addWidget(self.cross)
        self.cross.hide()
        self.body = QWidget()
        self.body.setObjectName("list_inner")
        inner = QVBoxLayout(self.body)
        inner.setContentsMargins(0, 0, 0, 0)
        inner.addLayout(self.pages_place)
        inner.addWidget(self.stack, 1)
        inner.addWidget(self.message)
        self.back = None                      # package 101, B1: the way back while the tab covers the screen
        self.panel = Panel()
        self.box.addWidget(self.groups_row)
        self.box.addWidget(self.body, 1)
        self._groups()

    # ------------------------------------------------------------ the sizes
    def set_scale(self, scale, _tight=False):
        self.scaled = self.scale = scale
        for lay in (self.box, self.panel.lay):
            nk.margins(lay, scale)
            lay.setSpacing(nk.px(scale, "between_y"))
        self.body.layout().setSpacing(nk.px(scale, "between_y"))
        for g in (self.groups_row, self.pages_row):
            g.set_scale(scale)
        self.cross.setFixedWidth(nk.px(scale, "button"))
        self.stale = True

    def set_gap(self, _gap):
        self.set_scale(self.scaled)

    def least_width(self):
        return nk.px(self.scaled, "tabs_narrow" if self.narrow else "card_wide") if self.narrow else round(300 * self.scaled)

    def least_height(self, width):
        self.measure()
        head = self.groups_row.lay.totalMinimumSize().height() + self.frame_height()
        return head + (0 if self.narrow else self.box.spacing() + round(LEAST_WORK * self.scaled))

    def want_height(self, width):
        return self.least_height(width)

    def set_narrow(self, on):
        """The groups as a column at the edge; the page lives in the panel over the middle."""
        if bool(on) == self.narrow:
            return
        self.narrow, self.shut = bool(on), True
        self.panel.setParent(self.parentWidget())
        self.panel.hide()
        if self.narrow:
            self.box.removeWidget(self.body)
            self.panel.lay.addWidget(self.body)
        else:
            self.panel.lay.removeWidget(self.body)
            self.box.addWidget(self.body, 1)
        self.body.show()
        self.box.setAlignment(self.groups_row, Qt.AlignTop if self.narrow else Qt.Alignment())
        self._groups()

    def arranged(self):
        """The board placed everything: the way back stands at the corner of an unfolded tab, the panel follows the middle."""
        self.put_back()
        if not self.narrow or self.parentWidget() is None:
            return
        board = self.parentWidget()
        rects = [r for sid, r in board.done["rects"].items() if sid not in ("header", "tabs", "resources", "quick", "reminders", "strip", "hint")]
        if rects:
            x, y = min(r[0] for r in rects), self.y()
            self.panel.setGeometry(x, y, max(1, self.x() - board.done["sizes"]["gap"] - x), self.height())
        self._panel()

    def put_back(self):
        """"<- To the fight" at the upper right corner; the tabs end before it."""
        on = self._tr is not None and self.win is not None and is_expanded(self)
        if self.back is not None:
            self.back.hide()
            self.back.deleteLater()
            self.back = None
        margin = 0
        if on:
            s = self.scaled
            self.back = nw.back_button(self._tr, self.win.big.escape, s)
            self.back.setParent(self)
            self.back.setFixedHeight(nk.px(s, "tab_high"))
            self.back.move(self.width() - round((nw.BACK + nw.EDGE) * s), self.groups_row.y())
            self.back.show()
            self.back.raise_()
            margin = round((nw.BACK + nw.GAP) * s)
        self.groups_row.lay.setContentsMargins(0, 0, margin, 0)

    def _panel(self):
        self.panel.setVisible(self.narrow and not self.shut and not self.isHidden())
        if self.panel.isVisible():
            self.panel.raise_()

    def close_panel(self):
        self.shut = True
        self._panel()
        self._marks()

    # ------------------------------------------------------------ the groups
    def tabs_of(self, gid):
        known = [t for _g, tabs in GROUPS for t in tabs]
        shown = self.open_tabs()
        mine = [t for t in dict(GROUPS)[gid] if t in shown]
        return mine + ([t for t in shown if t not in known and t not in IN_CARDS] if gid == GROUPS[-1][0] else [])

    def group_of(self, tab):
        return next((g for g, _t in GROUPS if tab in self.tabs_of(g)), GROUPS[0][0])

    def open_group(self, gid):
        """The tab of the group that was open last; in a narrow window a second press closes the panel."""
        tabs = self.tabs_of(gid)
        if self.narrow and not self.shut and self.group_of(self.tab) == gid:
            return self.close_panel()
        self.shut = False
        if tabs:
            keep = self.last.get(gid)
            self.select(keep if keep in tabs else tabs[0])
        self._panel()
        self._marks()
        return None

    def select(self, tab):
        self.shut = False
        got = super().select(tab)
        if tab in COUNTED and self.things is not None and self.tab == tab:
            self.things.go_to(tab)
        self._panel()
        self._marks()
        return got

    def picked(self, tab):
        if not self.narrow and tab not in self.PAGES_OWN:      # a narrow window has the panel instead; the new pages fit into their column
            super().picked(tab)

    twin = None                            # the other panel of tabs (ns_second.py)

    def things_page(self):
        """Package 102, A13: the four places of the things are ONE page with four sections; each keeps its own page object."""
        if self.things is None:
            from wp.ui.ns_things_page import ThingsPage

            def make(tab):
                mod, cls = self.PAGES_OWN[tab]
                page = self.pages[tab] = getattr(importlib.import_module(mod), cls)(self)
                return page
            self.things = ThingsPage(self, make)
            for tab in COUNTED:
                self.areas[tab] = self.things.area
            self.stack.addWidget(self.things.area)
            for tab in COUNTED:
                if self._tr is not None:
                    self.pages[tab].retranslate(self._tr)
                if self.session is not None:
                    self.pages[tab].refresh(self.session)
            self.things.arrange()
        return self.things

    def show_tab(self, tab):
        other, was = self.twin, self.tab
        if tab in COUNTED:
            self.things_page()
            for t in COUNTED:                                # all four are seen together
                if t in self.missed and t != tab:
                    self.missed.discard(t)
                    self.pages[t].refresh(self.session)
        super().show_tab(tab)
        if tab in COUNTED:
            self.things.arrange()
        same = other is not None and (other.tab == tab or tab in COUNTED and other.tab in COUNTED) and was not in ((tab,) + (COUNTED if tab in COUNTED else ()))
        if same and not other.isHidden():       # never the same tab in both
            other.bar.setCurrentIndex(other.tabs.index(was))
        if hasattr(self, "last"):
            self.last[self.group_of(tab)] = tab
            self._groups()

    def _groups(self):
        """The buttons for the character of now: a group without a tab is not there, nor a row of one tab."""
        self.groups_row.at, self.groups_row.things = 0, []
        for b in self.group_buttons.values():
            self.groups_row.lay.removeWidget(b)
            b.hide()
        there = [g for g, _t in GROUPS if self.tabs_of(g)]
        for i in range(COLUMNS):
            self.groups_row.lay.setColumnStretch(i, 1 if not self.narrow or i == 0 else 0)
        for g in there:
            self.groups_row.put(self.group_buttons[g])
            if self.narrow:
                self.groups_row.next_row()
        gid = self.group_of(self.tab)
        tabs = self.tabs_of(gid) if self.group_of(self.tab) != THINGS else []          # one page: its sections have their own headings
        if tuple(self.page_buttons) != tuple(tabs) or not self.page_buttons:
            self.pages_row.clear()
            self.page_buttons = {}
            for i in range(PAGE_COLUMNS):
                self.pages_row.lay.setColumnStretch(i, 1 if i < len(tabs) else 0)
            for t in tabs if len(tabs) > 1 else ():
                b = self.page_buttons[t] = nk.Button("", "small", look=lk.TAB)
                b.setCheckable(True)
                b.clicked.connect(lambda _=False, x=t: self.select(x))
                self.pages_row.put(b)
            self.pages_row.set_scale(self.scaled)
        self.pages_row.setVisible(len(tabs) > 1 or self.narrow)
        self.cross.setVisible(self.narrow)
        self._marks()
        self.stale = True

    def _marks(self):
        tr, gid = self._tr, self.group_of(self.tab)
        for g, b in self.group_buttons.items():
            b.setText(tr("ns.group_tab." + g) if tr else g)
            b.short = tr("ns.group_tab.training.short") if tr and g == "training" else ""
            b.setChecked(g == gid and not (self.narrow and self.shut))
        for t, b in self.page_buttons.items():
            b.setText(self.page_words(t) if tr else t)
            b.setChecked(t == self.tab)

    def page_words(self, tab):
        """"Unload 4 / 10": the places of the things say how full they are."""
        s = self.session
        if tab not in COUNTED or s is None or s.character is None:
            return self._tr("tab." + tab)
        v = s.view("items")
        if tab == "doll":
            return self._tr("ns.things.tab.doll", used=len({i for _e, i in gl.doll_rows(v) if i}))
        used, most = {"pouch": v["gear"]["pouch"][:2], "base": v["gear"]["base"][:2]}.get(tab) or (v["load"]["carried_l"], v["load"]["heavy_max_l"])
        return self._tr("ns.things.tab." + tab, used=num.plain(used), most=num.plain(most))

    # ------------------------------------------------------------ show
    def retranslate(self, tr):
        super().retranslate(tr)
        self._groups()

    def refresh(self, session):
        super().refresh(session)
        if self.tab in COUNTED and self.things is not None:
            for t in COUNTED:
                if t in self.missed:
                    self.missed.discard(t)
                    self.in_place(t, lambda p=self.pages[t]: p.refresh(session))
            self.things.arrange()
        if self.tab not in self.open_tabs() and self.open_tabs():
            QTimer.singleShot(0, self, lambda: self.bar.setCurrentIndex(self.tabs.index(self.open_tabs()[0])))
        self._groups()

    def hideEvent(self, event):
        super().hideEvent(event)
        if self.narrow and nk.alive(self.panel):
            self.panel.hide()
