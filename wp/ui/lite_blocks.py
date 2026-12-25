"""What stands on the plates of the Lite mode (package 75 D, UI/DESIGN_SYSTEM.md 9). No second logic: every plate is the block
or the page of the main window itself (the same commands, the same dialogs, the same quick access panel), only with the Lite
sizes and without the parts Lite does not need.

LifeBlock = the name, the abilities, the resources with "Damage" and "Heal"; FightBlock = the round, the squares, Zero
initiative; StatusBlock = the statuses with their rounds; PageBlock = any tab page (skills, doll ...); QuickLite = the quick
access panel; BarBlock = the page buttons, "Fold", the menu, the message line (the editor mode: "+ Panel", "Pages..."); PillBlock =
the folded Lite. More of them: lite_panels.py (package 76).
Every one of them has .lite = the window (wp/ui/lite_window.py)."""
import importlib

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QMenu, QPushButton, QWidget

from wp.app import journal_text
from wp.app import key_table as kt
from wp.app import lite_data as ld
from wp.i18n import numbers as num
from wp.ui import components as cp
from wp.ui.start_strip import StartStrip
from wp.ui.state_line import ScoreLine
from wp.ui import header_block as hb
from wp.ui import page_window
from wp.ui import work_tabs
from wp.ui import xp_window
from wp.ui.blocks import Block
from wp.ui.combat_tab import CombatBlock
from wp.ui.flow_layout import FlowLayout
from wp.ui.layout_spec import SPEC
from wp.ui.quick_block import QuickBlock
from wp.ui.resources_block import ResourcesBlock
from wp.ui.status_list import StatusesBlock

LITE = SPEC["lite"]
PAGE = "page"
PAGES = dict(work_tabs.PAGES, rest=page_window.PAGES["rest"])
RESOURCES = "resources"
HP, BALANCE, ENERGY = "hp", "balance", "energy"
NO_SHELL = {"strips": ()}
HEAL = "heal"
HP_BUTTONS = {"take_damage": "layout.lite.damage", HEAL: "layout.lite.heal"}


def make(cls, lite, pid):
    """A block of the main window on a plate of Lite."""
    b = cls(pid, {"id": pid, "size": (1, 1)}, NO_SHELL)
    b.lite = lite
    b.attach(lite.win)
    return b


class OnPlate:
    """What a block does another way on a plate: its size changes this window, not the main one."""
    lite = None

    def changed(self):
        self.stale = True
        if self.lite is not None:
            self.lite.adapt_soon()


class LifeBlock(OnPlate, ResourcesBlock):
    THIN = False                           # the numbers of Lite are from 16 px: no thin rows

    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.name = QLabel()
        self.name.setObjectName("title")
        self.name.setWordWrap(True)
        self.stats = hb.Stats(self.open_ability)
        self.xp_button = cp.by_key(QPushButton(), "xp_add")            # package 87B B-1.3
        self.xp_button.clicked.connect(lambda _=False: xp_window.open_window(self.win))
        head = QHBoxLayout()
        head.addWidget(self.name, 1)
        head.addWidget(self.xp_button)
        self.box.insertLayout(0, head)
        self.box.insertWidget(1, self.stats)
        self.title.hide()
        self.reads = tuple(self.reads) + ("sheet", "training")

    def open_ability(self, a):
        from wp.ui import tab_abilities as tab
        return tab.open_sources(self.win, a)

    def _show(self):
        super()._show()
        if self._tr is None or self.session is None or self.session.character is None:
            return
        sheet = self.session.view("sheet")
        self.name.setText(sheet.get("name", ""))
        hb.fill_stats(self.stats, self._tr, self.session, sheet.get("ability_table") or {})
        xp = self.session.view("training")["experience"]
        self.xp_button.setText(self._tr("xp.add"))
        self.xp_button.setToolTip(self._tr("xp.add_tip", total=xp["total"], goal=xp["next_level_at"]))
        self.bars.hide()                   # the thickness of the bars is chosen in the main window
        self.account.hide()                # the counts of the day are not for a fight
        for b, text in HP_BUTTONS.items():
            self.rows[HP].button_widgets[b].setText(self._tr(text))
        self.stale = True

    def flask(self, kind):
        """A bar of Lite is as wide as the plate."""
        _w, h = super().flask(kind)
        return float(LITE["bar_w"]) * self.scale, h

    def press(self, rid, button):
        """"Heal" of Lite = the click on the HP number: "+5", "-3", a number, the temporary HP."""
        return self.open_editor(HP) if button == HEAL else super().press(rid, button)

    def say(self, text, state=""):
        """A cell or a key works through this block on a page without it: the words go to the message line of Lite."""
        super().say(text, state)
        if text and not self.isVisible():
            self.lite.say(text, state)

    def least_width(self):
        self.stats.show_mode(hb.THREE)
        return super().least_width()

    def least_height(self, width):
        """Six abilities in a row, or 3 + 3 on a narrow plate."""
        six = self.stats.width_of(hb.SIX) <= self.room(width)
        self.stats.show_mode(hb.SIX if six else hb.THREE)
        return super().least_height(width)


class FightBlock(OnPlate, CombatBlock):
    """The first row of the combat block; the rest of it stands on the other plates and in the main window."""

    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.round.setObjectName("value")
        self.score = ScoreLine(self)           # package 84: round, pain, morale, OT at the top of the page
        self.strip = StartStrip(self)          # package 83 D3: here when the page has no "Reminders" panel
        self.box.insertWidget(0, self.score)
        self.box.insertWidget(1, self.strip)

    def _show(self):
        super()._show()
        here = self.lite is not None and "reminders" not in self.lite.page()["panels"]
        if here and self._tr is not None and self.session is not None and self.session.character is not None:
            self.strip.fill(self._tr, self.session)
        else:
            self.strip.hide()
        for key, b in self.buttons.items():
            b.setVisible(key in ("combat", "zero", "log", "move", "ways"))
        if self._tr is not None and self.session is not None and self.session.character is not None:
            self.score.show_data(self._tr, self.session)
            self.round.setVisible(not self.session.view("combat")["in_combat"])
        for w in (self.pressure, self.defense_row, self.attacks_title, self.area, self.attack_list.side):
            w.hide()            # package 84: the buttons of the series stand beside the attacks only


class StatusBlock(OnPlate, StatusesBlock):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.folded = True                 # one filter button

    def open_item(self, it):
        from wp.app import status_list as sl
        if it.what == sl.ITEM and self.lite is not None:
            return self.lite.show_kind(ld.DOLL)
        return super().open_item(it)


class PageBlock(OnPlate, Block):
    """A tab page of the main window; this block is its host (win, session, item, pid, run, step)."""

    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.kind, self.page, self.session, self._tr = "", None, None, None
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        self.message.hide()

    def build(self, kind):
        module, cls = PAGES[kind]
        self.kind = kind
        self.page = getattr(importlib.import_module(module), cls)(self)
        if getattr(self.page, "expand_button", None) is not None:
            self.page.expand_button.hide()
        self.box.addWidget(self.scrolling(self.page, LITE[PAGE]["least"]), 1)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.box.addWidget(self.message)
        self.reads = work_tabs.PAGE_TOPICS
        return self

    def retranslate(self, tr):
        self._tr = tr
        self.title.setText(tr("tab." + self.kind))
        self.page.retranslate(tr)
        self.stale = True

    def refresh(self, session):
        super().refresh(session)
        self.session = session
        cp.outdated(self.message, session.character)
        self.page.refresh(session)

    def apply_look(self, colors, scale, session):
        self.session = session
        self.page.refresh(session)

    def select(self, tab):
        """A page asks for another one (the unload tile of the doll)."""
        return self.lite.show_kind(tab)

    def say(self, text, state=""):
        cp.say(self.message, text, state)
        self.message.setVisible(bool(text))
        cp.outdated(self.message, self.session.character if self.session is not None else None)      # package 90
        self.changed()

    def _result(self, r):
        from wp.ui.page_window import result_text
        self.say(result_text(self.win, r), cp.WARNING if r.ok else cp.ERROR)
        return r

    def run(self, command, **params):
        return self._result(self.session.dispatch(command, **params))

    step = _result


class QuickLite(OnPlate, QuickBlock):
    """The same panel as in the main window: the same cells, keys and commands."""

    @property
    def blocks(self):
        """Whose dialogs the commands of a cell open (wp/ui/quick_run.py)."""
        return {RESOURCES: self.lite.ready(ld.LIFE)}

    def show_result(self, r):
        return self.lite.show_result(r)

    def say(self, text):
        self.win.messages.append(text)
        self.lite.say(text, cp.WARNING)

    def wide(self):
        """One row of all its columns."""
        step = self.panel.side + self.panel.gap
        return self.panel.data["columns"] * step + self.panel.tail() + self.frame_height()


class BarBlock(OnPlate, Block):
    """The pages of Lite as buttons with their keys, "Fold", the menu (the same one as at the clock), the message line."""

    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.title.hide()
        self.reads, self.pages = (), {}
        self.row = FlowLayout()
        self.box.addLayout(self.row)
        self.fold, self.more, self.undo = QPushButton(), QPushButton(), QPushButton()
        self.undo.clicked.connect(lambda: self.lite.session.undo())     # package 84 L3
        self.fold.clicked.connect(lambda: self.lite.mode.fold())
        self.more.clicked.connect(self.open_menu)
        self.add, self.edit, self.menu = QPushButton(), QPushButton(), None      # the editor mode only (package 76)
        self.add.clicked.connect(self.open_kinds)
        self.edit.clicked.connect(lambda: self.lite.mode.editor_pages())
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        self.message.hide()
        self.box.addWidget(self.message)
        self.roll = self.strip = None      # package 86 R: the mark "Roll20"

    def retranslate(self, tr):
        self.stale = True

    def tail(self):
        if self.roll is None and getattr(self.lite.win, "roll20", None) is not None:
            self.roll = self.lite.win.roll20.new_mark()
        return [b for b in (self.roll,) if b is not None] + [self.undo, self.fold, self.more, self.add, self.edit]

    def creatures(self):
        """Package 89A A0: the portraits of the companions in their own row of the bar."""
        keeper = getattr(self.lite.win, "creatures", None)
        if keeper is not None and self.strip is None:
            self.strip = keeper.strip_for_lite(self.lite, self)
            self.box.insertWidget(1, self.strip)

    def show_pages(self, tr, pages, now):
        self.creatures()
        want = tuple(p["id"] for p in pages)
        if tuple(self.pages) != want:
            for b in list(self.pages.values()) + self.tail():
                self.row.removeWidget(b)
            for b in self.pages.values():
                b.hide()
                b.deleteLater()
            self.pages = {pid: QPushButton() for pid in want}
            for pid, b in self.pages.items():
                b.setCheckable(True)
                b.setObjectName("tab")
                b.clicked.connect(lambda _=False, p=pid: self.lite.show_page(p))
            for b in list(self.pages.values()) + self.tail():
                self.row.addWidget(b)
                b.show()
        if self.roll is not None:
            self.lite.win.roll20.show_marks()
        for p in pages:
            b = self.pages[p["id"]]
            b.setText(" ".join(x for x in (kt.key_of(self.lite.session, kt.PAGE + p["id"]), ld.page_name(tr, p)) if x))
            b.setChecked(p["id"] == now)
        self.fold.setText(tr("lite.act.fold"))
        self.fold.setToolTip(self.lite.mode.tip("fold"))
        self.more.setText(tr("lite.menu"))
        self.show_undo(tr)
        self.add.setText(tr("lite.pages.add_panel"))
        self.edit.setText(tr("lite.pages.open"))
        for b in (self.add, self.edit):
            b.setVisible(self.lite.editing())
        self.stale = True

    def show_undo(self, tr):
        """'Undo' with what it takes back in the hover."""
        s = self.lite.session
        self.undo.setText(tr("lite.undo"))
        self.undo.setEnabled(s.can_undo())
        name = journal_text.command_name(s.undo_command(), s.setting("language")) if s.can_undo() else ""
        self.undo.setToolTip(tr("lite.undo_tip", name=name) if name else tr("lite.undo_none"))

    def wide(self):
        """All the buttons in one row."""
        self.measure()
        items = [self.row.itemAt(i).widget() for i in range(self.row.count())]
        items = [w for w in items if not w.isHidden()]
        return sum(w.sizeHint().width() for w in items) + (len(items) + 1) * LITE["gap"] + self.frame_height()

    def open_menu(self):
        menu = self.lite.mode.tray.menu
        menu.setStyleSheet(self.lite.styleSheet())        # package 90: the menu of the tray has no window whose look it takes
        if self.win is not None and not self.win.quiet:
            menu.popup(self.more.mapToGlobal(self.more.rect().bottomLeft()))
        return menu

    def open_kinds(self):
        """The panels that are not on this page: {kind: action}; a click puts one on it."""
        self.menu, acts, page = QMenu(self), {}, self.lite.page()
        self.menu.setAttribute(Qt.WA_DeleteOnClose)
        for kind in ld.KINDS:
            if kind not in page["panels"]:
                acts[kind] = self.menu.addAction(ld.kind_name(self.win.tr, kind))
                acts[kind].triggered.connect(lambda _=False, k=kind: self.lite.set_panels(list(page["panels"]) + [k]))
        if self.win is not None and not self.win.quiet:
            self.menu.popup(self.add.mapToGlobal(self.add.rect().bottomLeft()))
        return acts


class PillBlock(OnPlate, Block):
    """The folded Lite at the edge of the screen: the name, HP, the balance (the energy where the rule set has it)."""

    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.title.hide()
        self.setCursor(Qt.PointingHandCursor)
        self._tr = self.session = None
        self.name, self.captions, self.values = QLabel(), {}, {}
        self.name.setObjectName("title")
        self.reads = tuple(self.reads) + ("sheet",)
        line = QWidget()
        row = QHBoxLayout(line)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(self.name, 1)
        for rid, name in ((HP, "value_main"), (BALANCE, "value")):
            self.captions[rid], self.values[rid] = QLabel(), QLabel()
            self.captions[rid].setObjectName("muted")
            self.values[rid].setObjectName(name)
            row.addWidget(self.captions[rid])
            row.addWidget(self.values[rid])
        self.box.addWidget(line)

    def retranslate(self, tr):
        self._tr = tr
        self._show()

    def refresh(self, session):
        super().refresh(session)
        self.session = session
        self._show()

    def _show(self):
        if self._tr is None or self.session is None or self.session.character is None:
            return
        v = self.session.view("resources")
        self.name.setText(self.session.view("sheet").get("name", ""))
        energy = bool(v.get("mechanics", {}).get(ENERGY))
        for rid, lab in self.values.items():
            lab.setText(num.of(int(v[rid]["current"]), int(v[rid]["max"])))
            self.captions[rid].setText(self._tr("resource." + (ENERGY if energy and rid == BALANCE else rid)))
        self.setToolTip(self.lite.mode.tip("fold"))
        self.stale = True

    def wide(self):
        self.measure()
        return self.layout().totalSizeHint().width()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.lite.mode.fold(False)
