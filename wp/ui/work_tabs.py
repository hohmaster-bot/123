"""The work area of the main window (package 70, stage 4; UI/DESIGN_SYSTEM.md 10.10): the row of the tabs and under it
the page of the open tab.

The tabs stand in ONE row in the order of layout_spec.json ("tab_order"); the ones that do not fit go under the button
"More", which exists only then (the owner) and also opens the windows Catalog and Settings. The open tab always stands in
the row. A tab without data is not there (no spells and no mana -> no "Spells"; the editor mode shows it). The profile field
tab_rows (> 0, the editor mode) pins a number of rows instead: every tab is visible then.
A page is built at its first opening and scrolls inside the area; the window itself never scrolls because of a page.
The pages read views and run commands through this block (run, step, win, item: the host of a page, D25)."""
import importlib

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QMenu, QPushButton, QScrollArea, QStackedWidget, QWidget

from wp.i18n import i18n
from wp.ui import combat_logic as cl
from wp.ui import components as cp
from wp.ui import dialog_logic as dl
from wp.ui import layout_need as need
from wp.ui.blocks import Block
from wp.ui.layout_spec import SPEC

PAGE_TOPICS = ("log", "items", "training", "injuries", "notebook", "rest", "skills", "combat", "defense", "statuses",
               "sheet", "resources", "attacks", "maneuvers", "summons",
               "catalogs")     # pages; package 58 (GP12b): a catalog (file) change refreshes the Training tab list
SETTLE_MS = 60                         # package 88: a page made again is laid out by then
PAGES = {"journal": ("wp.ui.tab_journal", "JournalPage"), "injuries": ("wp.ui.tab_pages", "InjuriesPage"),
         "drives": ("wp.ui.tab_pages", "DrivesPage"), "inventory": ("wp.ui.tab_gear", "InventoryPage"),
         "training": ("wp.ui.tab_training", "TrainingPage"),
         "downtime": ("wp.ui.tab_downtime", "DowntimePage"), "summons": ("wp.ui.tab_summons", "SummonsPage"), "skills": ("wp.ui.tab_pages2", "SkillsPage"),
         "feats": ("wp.ui.tab_pages2", "FeatsPage"), "narrative": ("wp.ui.tab_narrative", "NarrativePage"),
         "race": ("wp.ui.tab_race", "RacePage"), "spells": ("wp.ui.tab_spells", "SpellsPage"),
         "doll": ("wp.ui.tab_doll", "DollPage"), "base": ("wp.ui.tab_base", "BasePage"),
         "pouch": ("wp.ui.tab_pouch", "PouchPage"), "class": ("wp.ui.tab_class", "ClassPage"),
         "abilities": ("wp.ui.tab_abilities", "AbilitiesPage")}       # package 62
WINDOWS = (("catalogs", "menu.catalog"), ("settings", "menu.settings"))          # the same windows as in the top menu
SPELLS = "spells"
ARROW = " \u25be"


class TabFlow(QWidget):
    """Checkable tab buttons (the API of a tab bar: count, tabText, setCurrentIndex): one row with "More", or pinned rows."""
    currentChanged = Signal(int)
    picked = Signal(int)          # package 79: the player pressed a tab (the open one too)

    def __init__(self, on_height=None, on_more=None):
        super().__init__()
        self.buttons, self.pinned, self.gap, self.current, self.hidden_tabs = [], 0, 0, 0, frozenset()
        self.on_height, self.row_list, self.over = on_height, [], ()
        self.more = QPushButton(self)
        self.more.setObjectName("tab")
        self.more.clicked.connect(lambda: on_more() if on_more is not None else None)
        self.more.hide()

    def addTab(self, text):
        b = QPushButton(text, self)
        b.setObjectName("tab")
        b.setCheckable(True)
        b.clicked.connect(lambda _=False, i=len(self.buttons): self.click(i))
        self.buttons.append(b)

    def click(self, i):
        self.setCurrentIndex(i)
        self.buttons[i].setChecked(True)     # a second press of the open tab does not uncheck it
        self.picked.emit(i)

    def count(self):
        return len(self.buttons)

    def tabText(self, i):
        return self.buttons[i].text()

    def setTabText(self, i, text):
        self.buttons[i].setText(text)

    def currentIndex(self):
        return self.current

    def setCurrentIndex(self, i):
        changed = i != self.current
        self.current = i
        for k, b in enumerate(self.buttons):
            b.setChecked(k == i)
        if changed:
            self.relayout()
            self.currentChanged.emit(i)

    def set_pinned(self, rows):
        if int(rows or 0) != self.pinned:
            self.pinned = int(rows or 0)
            self.relayout()

    def set_hidden(self, places):
        if frozenset(places) != self.hidden_tabs:
            self.hidden_tabs = frozenset(places)
            self.relayout()

    def set_gap(self, gap):
        self.gap = gap
        self.relayout()

    def shown_tabs(self):
        return [i for i in range(len(self.buttons)) if i not in self.hidden_tabs]

    def rows_for(self, width):
        """(the rows of places, the places under "More")."""
        ids = self.shown_tabs()
        if self.pinned:
            return [[ids[k] for k in r] for r in dl.pinned_rows(len(ids), self.pinned)], ()
        ws = [self.buttons[i].sizeHint().width() for i in ids]
        row, over = need.fit_tabs(ws, width, self.gap, self.more.sizeHint().width(),
                                  ids.index(self.current) if self.current in ids else -1)
        return [[ids[k] for k in row]], tuple(ids[k] for k in over)

    def relayout(self):
        self.row_list, self.over = self.rows_for(max(1, self.width()))
        y, shown = 0, set()
        for r in self.row_list:
            x = 0
            h = max([self.buttons[i].sizeHint().height() for i in r] or [0])
            for i in r:
                w = self.buttons[i].sizeHint().width()
                self.buttons[i].setGeometry(x, y, w, h)
                shown.add(i)
                x += w + self.gap
            if self.over:
                self.more.setGeometry(x, y, self.more.sizeHint().width(), h)
            y += h + self.gap
        for i, b in enumerate(self.buttons):
            b.setVisible(i in shown)
        self.more.setVisible(bool(self.over))
        self.setFixedHeight(max(0, y - self.gap))
        if self.on_height is not None:
            self.on_height()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if event.size().width() != event.oldSize().width():
            self.relayout()


class TabsBlock(Block):
    PAGES_OWN = {}                     # package 94B: a page the new main screen shows in the place of the common one

    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.title.hide()                        # the row of the tabs is its own title
        self.tabs = [t for t in cl.tab_list(item, SPEC["tab_order"]) if t in PAGES]
        self.bar = TabFlow(self.measured, self.open_more)
        for _ in self.tabs:
            self.bar.addTab("")
        self.tab = self.tabs[0]
        self.bar.setCurrentIndex(0)
        self.bar.currentChanged.connect(self.choose)
        self.bar.picked.connect(lambda i: self.picked(self.tabs[i]))
        self.box.addWidget(self.bar)
        self.pin_row = QWidget()                 # editor mode only: pin the rows (profile field tab_rows)
        pr = QHBoxLayout(self.pin_row)
        pr.setContentsMargins(0, 0, 0, 0)
        self.pin_buttons = {}
        for key in ("pin", "fewer", "more"):
            b = self.pin_buttons[key] = QPushButton()
            b.setObjectName("small")
            b.clicked.connect(lambda _=False, k=key: self.pin(k))
            pr.addWidget(b)
        pr.addStretch(1)
        self.pin_row.hide()
        self.box.addWidget(self.pin_row)
        self.stack = QStackedWidget()
        self.box.addWidget(self.stack, 1)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        self.message.hide()
        self.box.addWidget(self.message)
        self.pages, self.areas, self.menu = {}, {}, None
        self.missed = set()                       # pages nobody sees that missed a change (package 77)
        self.session = self._tr = None
        self.reads = tuple(self.reads) + PAGE_TOPICS
        self.scale = 1.0

    def measured(self):
        self.stale = True

    # ------------------------------------------------------------ the sizes
    def least_height(self, width):
        """The row of the tabs and the smallest work area (layout_spec.json min_work); the board gives the rest."""
        return (self.bar.height() + self.frame_height() + self.box.spacing()
                + int(SPEC["blocks"]["tabs"]["min_work"] * self.scale))

    def want_height(self, width):
        return self.least_height(width) + int((SPEC["blocks"]["tabs"]["want_work"] - SPEC["blocks"]["tabs"]["min_work"])
                                              * self.scale)

    def least_width(self):
        widest = max([b.sizeHint().width() for b in self.bar.buttons] or [0])
        return widest + self.bar.more.sizeHint().width() + self.bar.gap + self.width() - self.room(self.width())

    def set_gap(self, gap):
        super().set_gap(gap)
        self.bar.set_gap(max(1, gap // 4))

    # ------------------------------------------------------------ tabs
    def rows(self):
        return len(self.bar.row_list)

    def open_tabs(self):
        """The ids this character has (a tab without data is not there)."""
        return [self.tabs[i] for i in self.bar.shown_tabs()]

    def _hidden(self):
        s = self.session
        if s is None or s.character is None or s.editor_mode:
            return ()
        empty = not s.character.spells and not s.view("resources")["mana"]["max"]
        return [i for i, t in enumerate(self.tabs) if t == SPELLS and empty]

    def pin(self, key):
        """Editor mode: pin the current number of rows / one row fewer / more; pin again = automatic (0)."""
        if self.session is None or self.win is None:
            return None
        prof = self.session.profile("classic")
        now = int(prof.get("tab_rows", 0) or 0)
        if key == "pin":
            rows = 0 if now else self.rows()
        else:
            rows = max(1, (now or self.rows()) + (1 if key == "more" else -1))
        return self.win.session_settings("profile_set", mode="classic", pid=prof.get("id"), tab_rows=rows)

    def select(self, tab):
        """Show one tab by its id; False when there is no such tab."""
        if tab not in self.tabs:
            return False
        i = self.tabs.index(tab)
        if i == self.bar.currentIndex():
            self.show_tab(tab)
        else:
            self.bar.setCurrentIndex(i)
        self.picked(tab)
        return True

    def picked(self, tab):
        if self.win is not None:           # package 79: a big tab takes the whole small window
            self.win.big.chosen(self, tab)

    def choose(self, index):
        self.show_tab(self.tabs[index])

    def show_tab(self, tab):
        self.tab = tab
        if tab not in self.pages:
            mod, cls = self.PAGES_OWN.get(tab) or PAGES[tab]
            page = self.pages[tab] = getattr(importlib.import_module(mod), cls)(self)
            area = self.areas[tab] = QScrollArea()
            area.setObjectName("list_area")
            area.setWidgetResizable(True)
            area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
            area.setWidget(page)
            self.stack.addWidget(area)
            if self._tr is not None:
                page.retranslate(self._tr)
            if self.session is not None:
                page.refresh(self.session)
        elif tab in self.missed:
            self.missed.discard(tab)
            self.pages[tab].refresh(self.session)
        self.stack.setCurrentWidget(self.areas[tab])
        self.say("")
        if self.win is not None:               # package 38: the notes of a tab show with their tab
            from wp.ui import note_marks
            note_marks.sync(self.win)

    def tab_page(self, tab):
        """The page of a tab (built when first needed; tests)."""
        if tab not in self.pages:
            keep = self.tab
            self.show_tab(tab)
            self.show_tab(keep)
        return self.pages.get(tab)

    def open_more(self):
        """The menu "More": the tabs that do not fit, then the windows Catalog and Settings; returns {key: action}."""
        if self._tr is None:
            return {}
        tr, menu, acts = self._tr, QMenu(self), {}
        menu.setAttribute(Qt.WA_DeleteOnClose)
        for i in self.bar.over:
            acts[self.tabs[i]] = menu.addAction(tr("tab." + self.tabs[i]))
            acts[self.tabs[i]].triggered.connect(lambda _=False, t=self.tabs[i]: self.select(t))
        menu.addSeparator()
        for page, key in WINDOWS:
            acts[page] = menu.addAction(tr(key))
            acts[page].triggered.connect(lambda _=False, p=page: self.open_window(p))
        if self.win is not None and not self.win.quiet:
            menu.popup(self.bar.more.mapToGlobal(self.bar.more.rect().bottomLeft()))
        self.menu = menu
        return acts

    def open_window(self, page):
        from wp.ui.page_window import open_page
        return None if self.win is None else open_page(self.win, page)

    # ------------------------------------------------------------ show
    def retranslate(self, tr):
        super().retranslate(tr)
        self._tr = tr
        for i, t in enumerate(self.tabs):
            self.bar.setTabText(i, tr("tab." + t))
        self.bar.more.setText(tr("layout.block.more") + ARROW)
        self.bar.more.setToolTip(tr("tabs.more_hint"))
        pinned = bool(self.session is not None and self.session.profile("classic").get("tab_rows", 0))
        self.pin_buttons["pin"].setText(tr("tabs.auto") if pinned else tr("tabs.pin"))
        self.pin_buttons["fewer"].setText(tr("tabs.fewer"))
        self.pin_buttons["more"].setText(tr("tabs.more"))
        self.bar.relayout()
        if self.tab not in self.pages:
            self.show_tab(self.tab)
        for page in self.pages.values():
            page.retranslate(tr)

    def refresh(self, session):
        super().refresh(session)
        self.session = session
        cp.outdated(self.message, session.character)
        self.pin_row.setVisible(bool(session.editor_mode))
        self.bar.set_pinned(session.profile("classic").get("tab_rows", 0))
        self.bar.set_hidden(self._hidden())
        for tab, page in self.pages.items():     # only the page in front: the others catch up when they are opened (package 77:
            if tab == self.tab or self.win is None or self.win.quiet:      # after a walk over all tabs a click took 0.7 s)
                self.in_place(tab, lambda p=page: p.refresh(session))
            else:
                self.missed.add(tab)

    def in_place(self, tab, change):
        """Package 88: a page that makes its cards again stays where it was scrolled to (a "+1" low on the class tab threw the
        page to its top, so the second one had to be looked for)."""
        area = self.areas.get(tab)
        at = area.verticalScrollBar().value() if area is not None else 0
        change()
        if at:
            back = lambda: area.verticalScrollBar().setValue(at)
            back()
            for ms in (0, SETTLE_MS):          # the new cards get their height, the old ones and their focus go after this
                QTimer.singleShot(ms, area, back)

    def apply_look(self, colors, scale, session):
        self.session, self.scale = session, float(scale)
        self.bar.set_pinned(session.profile("classic").get("tab_rows", 0))
        for page in self.pages.values():
            page.refresh(session)

    # ------------------------------------------------------------ the host of the pages
    def say(self, text, state=""):
        cp.say(self.message, text, state)
        self.message.setVisible(bool(self.message.text()))
        cp.outdated(self.message, self.session.character if self.session is not None else None)

    def _result(self, r):
        if not r.ok:
            text = i18n.text_for(r, self.win.lang() if self.win is not None else i18n.BASE)
            self.say(text, cp.ERROR)
            if self.win is not None:
                self.win.messages.append(text)
        else:                          # package 52: the warnings of a command (warn, never block) in the message line
            warns = (getattr(r, "info", None) or {}).get("warnings", ())
            from wp.app import ui_data         # package 58 (P8, GP30): the class view warnings too, by names
            self.say("; ".join(ui_data.warning_texts(self.session, self.win.tr, warns))
                     if warns and self.win is not None else "", cp.WARNING)
        return r

    def run(self, command, **params):
        return self._result(self.session.dispatch(command, **params))

    def step(self, result):
        """Undo / redo of the Journal tab: a refusal shows its text."""
        return self._result(result)
