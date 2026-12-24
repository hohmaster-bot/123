"""Weapon mastery in the window (package 78; RULES/weapons.md): the table of the Training tab (every group of the sheet:
name, level in words, the price of the next grade, the button of the mastery bonuses) and the dialog that chooses the
bonus of each open slot. Every change is a command of the session (journal, undo).
"""
from PySide6.QtCore import QRect, Qt, QTimer
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QAbstractItemView, QComboBox, QLabel, QPushButton, QTableWidget, QTableWidgetItem,
                               QVBoxLayout, QWidget)

from wp.app import icons as ic
from wp.app import create as cr
from wp.app import creation_gm as gifts
from wp.app import mastery_data as md
from wp.model import mastery as mst
from wp.ui import components as cp
from wp.ui import icons as ui_icons
from wp.ui.dialogs import _Base
from wp.ui.flow_layout import ROW_AIR, fill_width, fit_columns
from wp.ui.group_boxes import ManeuverForm

COLS = ("name", "level", "price", "bonuses", "maneuver")
BONUSES, LEVEL, PRICE = COLS.index("bonuses"), COLS.index("level"), COLS.index("price")


class MasteryPanel(QWidget):
    def __init__(self, page):
        super().__init__()
        self.page = page
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.title = QLabel()
        self.title.setObjectName("block_title")
        lay.addWidget(self.title)
        self.table = QTableWidget(0, len(COLS))
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionMode(QAbstractItemView.NoSelection)
        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        lay.addWidget(self.table)
        self.rows, self.buttons = (), {}
        self.shown, self.narrow, self.need = None, False, 0

    def show_data(self, tr, session):
        self.shown = (tr, session)
        self._show(False)
        self._form()

    def _form(self):
        """Package 87A: a table that does not fit its tab puts the level under the name and the two buttons in one cell."""
        room = self.width() - self.table.frameWidth() - self.table.frameWidth()
        if self.narrow and self.need <= room:
            self._show(False)
        if not self.narrow and self.need > room:
            self._show(True)
        elif self.narrow:
            self._narrow_sizes()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.shown is not None and event.oldSize().width() != event.size().width():
            self._form()
            self._height()

    def _show(self, narrow):
        tr, session = self.shown
        self.narrow = narrow
        self.title.setText(tr("mastery.title"))
        self.rows = md.rows(session)
        self.setVisible(bool(self.rows))                   # package 79: no weapon group on the sheet = no empty table
        self.table.setHorizontalHeaderLabels([tr("mastery.col." + c) for c in COLS])
        self.table.setRowCount(len(self.rows))
        self.buttons, self.add_buttons, self.levels = {}, {}, {}
        toks, side = ui_icons.tokens(self.page.block.win, session)
        self.table.setIconSize(ui_icons.size(side))
        for i, (wid, name, _level, level_text, price, free, opened) in enumerate(self.rows):
            first = name if not narrow else ", ".join(x for x in (
                "%s (%s)" % (name, level_text), "" if price is None else "%s %s" % (tr("mastery.col.price"), price)) if x)
            for c, text in enumerate((first, level_text, "" if price is None else price, "", "")):
                it = QTableWidgetItem(str(text))
                it.setFlags(it.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(i, c, it)
            self.table.item(i, 0).setIcon(ui_icons.icon(ic.weapon(session, "", (wid,)), toks, side))   # package 79b D
            self.table.item(i, 0).setToolTip("\n".join(md.taken_texts(session, wid).values()))
            short = 0 if price is None else price - session.character.training
            if short > 0:                                  # package 79b: not enough training = the warning colour
                cell = self.table.item(i, 0 if narrow else PRICE)
                cell.setForeground(QColor(cp.warning_color(session, self.page.block.win)))
                cell.setToolTip(tr("catalog_col.missing", n=short))
            self.table.removeCellWidget(i, BONUSES)
            self.table.removeCellWidget(i, len(COLS) - 1)
            if md.entry(session, wid) is not None:          # package 79b: a group of the catalog can be given maneuvers
                add = cp.by_key(QPushButton(tr("mastery.add_maneuver")), "add")
                add.setToolTip(tr("mastery.add_maneuver_tip"))
                add.clicked.connect(lambda _=False, w=wid: self.add_maneuver(w))
                if not narrow:
                    self.table.setCellWidget(i, len(COLS) - 1, add)
                self.add_buttons[wid] = add
            if opened:
                b = cp.by_key(QPushButton(tr("mastery.button", n=free)), "choose")
                b.setToolTip(tr("mastery.button_tip"))
                b.clicked.connect(lambda _=False, w=wid: self.open_bonuses(w))
                if not narrow:
                    self.table.setCellWidget(i, BONUSES, b)
                self.buttons[wid] = b
            both = [x for x in (self.buttons.get(wid), self.add_buttons.get(wid)) if x is not None]
            editing = getattr(session, "editor_mode", False)
            if editing:                                    # package 87A2 B5: the level by hand, nothing is paid
                both = [self.level_list(tr, session, wid)] + (both if narrow else both[:1] if opened else [])
            if (narrow or editing) and both:
                cell = QWidget()
                lay = QVBoxLayout(cell)
                lay.setContentsMargins(0, 0, 0, 0)
                for x in both:
                    lay.addWidget(x)
                self.table.setCellWidget(i, BONUSES, cell)
                if not narrow:
                    self.table.setRowHeight(i, lay.sizeHint().height())
        for c in (LEVEL, PRICE, len(COLS) - 1):
            self.table.setColumnHidden(c, narrow)
        fit_columns(self.table)
        if hasattr(self.table, "filler"):
            self.table.filler.busy = False
        fill_width(self.table)
        self.table.filler.busy = narrow
        if narrow:
            self._narrow_sizes()
        else:                            # measured anew every time: the style may have come since
            base = self.table.filler.base
            self.need = sum(base.values()) - base.get(0, 0) + self.table.filler.least_first()
        self._height()

    def level_list(self, tr, session, wid):
        """"Level from the GM" (editor mode): the bought grades become what gives this level."""
        combo = self.levels[wid] = QComboBox()
        combo.setToolTip(tr("creation.gm.level"))
        for n, name in gifts.levels(tr):
            combo.addItem(name, n)
        n = mst.node(session.character, wid)
        by_itself = mst.own_level(session.character, wid)
        combo.setCurrentIndex(max(0, combo.findData(by_itself)))
        below = 0 if n is None else max(0, by_itself - n.weapon.grades)          # the basics of its parents
        combo.activated.connect(lambda _=0: QTimer.singleShot(0, self, lambda: self.page.run(
            "set_mastery", grades=max(0, combo.currentData() - below), **md.node_params(session, wid))))
        return combo

    def _narrow_sizes(self):
        """The buttons whole, the name takes what is left and wraps."""
        head, side, fm = self.table.horizontalHeader(), self.table.verticalHeader(), self.table.fontMetrics()
        cells = [self.table.cellWidget(i, BONUSES) for i in range(len(self.rows))]
        wide = max([c.layout().sizeHint().width() for c in cells if c is not None] + [head.sectionSizeHint(BONUSES)])
        wide += 1                                 # the line of the grid
        left = self.width() - self.table.frameWidth() - self.table.frameWidth() - wide
        head.resizeSection(BONUSES, wide)
        head.resizeSection(0, left)
        room = left - self.table.iconSize().width() - ROW_AIR - ROW_AIR
        for i, cell in enumerate(cells):
            need = fm.boundingRect(QRect(0, 0, room, side.maximumSectionSize()), Qt.TextWordWrap,
                                   self.table.item(i, 0).text()).height() + ROW_AIR
            side.resizeSection(i, max(need, cell.layout().sizeHint().height() if cell is not None else 0))

    def _height(self):
        height = self.table.horizontalHeader().sizeHint().height() + self.table.frameWidth() + self.table.frameWidth()
        self.table.setFixedHeight(height + sum(self.table.rowHeight(i) for i in range(len(self.rows))))

    def add_maneuver(self, wid):
        """The small maneuver form; what it gives goes into the group (catalog entry and sheet)."""
        win = self.page.block.win
        if win is None:
            return None

        def done(row):
            results = cr.add_to_group(win.session, wid, "granted_maneuvers", row)
            bad = next((r for r in results if not r.ok), None)
            if bad is not None:
                win.refusal(bad)
                return False
            return True
        dlg = ManeuverForm(win, {}, done, win.tr("mastery.add_maneuver"), group=wid)
        win.group_dialog = dlg
        if not win.quiet:
            dlg.open()
        return dlg

    def open_bonuses(self, wid):
        win = self.page.block.win
        if win is None:
            return None
        dlg = BonusDialog(win, wid)
        win.mastery_dialog = dlg
        if not win.quiet:
            dlg.open()
        return dlg


class BonusDialog(_Base):
    """One line per open slot: a list of the bonuses allowed there. In play a free slot can be filled; a filled one is
    changed or cleared only in the editor mode."""

    def __init__(self, win, wid):
        tr = win.tr
        super().__init__(win, tr("mastery.dialog", name=md.group_name(win.session, wid)), tr)
        self.win, self.session, self.wid = win, win.session, wid
        self.combos = {}
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        self.layout().insertWidget(1, self.message)
        self.build()
        self.setup_size(win, "mastery")

    def build(self):
        while self.form.rowCount():
            self.form.removeRow(0)
        self.combos = {}
        tr, lang = self.tr_, self.win.lang()
        editor = bool(self.session.editor_mode)
        taken = md.taken_texts(self.session, self.wid)
        for slot, chosen, allowed in md.pick_rows(self.session, self.wid):
            box = QComboBox()
            box.addItem(taken.get(slot, tr("mastery.none")), "")      # package 85: an empty slot shows what it takes
            for bonus in allowed:
                box.addItem(md.bonus_text(bonus, lang), bonus)
                note = md.bonus_note(bonus, lang)
                if note:
                    box.setItemData(box.count() - 1, note, Qt.ToolTipRole)
            box.setCurrentIndex(max(0, box.findData(chosen)))
            if chosen and not editor:
                box.setEnabled(False)
                box.setToolTip(tr("mastery.locked"))
            else:
                box.setToolTip(md.bonus_note(chosen, lang) if chosen else "")
            box.activated.connect(lambda _=0, s=slot, b=box: self.choose(s, b.currentData()))
            self.combos[slot] = box
            self.form.addRow(tr("mastery.slot", level=md.level_text(slot, lang)), box)
        if not self.combos:
            self.form.addRow(QLabel(tr("mastery.no_slots")))

    def choose(self, slot, bonus):
        now = next((c for s, c, _a in md.pick_rows(self.session, self.wid) if s == slot), "")
        if now == (bonus or ""):
            return None
        r = self.session.dispatch("set_mastery_pick", wid=self.wid, slot=slot, bonus=bonus or "")
        from wp.i18n import i18n
        cp.say(self.message, "" if r.ok else i18n.text_for(r, self.win.lang()), cp.ERROR)
        self.build()
        return r
