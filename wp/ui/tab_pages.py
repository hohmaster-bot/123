"""The content tabs of the right column (package 35 P4; UI_WISHES "Classic screen v2" point 9), in the style of the
combat tab: Injuries, Drives, Rest, Inventory, Training, Skills, Feats, Catalogs. Each page reads views through the
Session (tab_logic arranges the rows: no game number is computed here) and changes the character only with existing
Session commands (D25): add_injury, drive_buy_up / drive_buy_down, short_rest / long_rest, equip_item /
unequip_item, buy_item_qualification, buy_skill_rank, set_favorite (a feat), nothing in Catalogs (read-only). A view
with nothing to show gives the empty state. Heavy tabs (Skills, Inventory, Training, Catalogs) have "Expand": the
window hides the other blocks for a while and NEVER rewrites the saved profile (window.expand_block).
Race and Class stay placeholders (game-module neutrality: no class, race or weapon-group content now).
"""
from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtWidgets import (QComboBox, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                               QVBoxLayout, QWidget)

from wp.ui import components as cp
from wp.ui import quick_drag
from wp.ui import rule_links_ui as rlu
from wp.ui import tab_logic as tl
from wp.ui import tube_logic
from wp.ui.flow_layout import FlowLayout, fill_width, fit_columns
from wp.ui.shell_data import SHELL

SEVERITIES = ("light", "medium", "heavy")
DRAIN_COLS = ("stat", "points", "when", "drain_source")      # package 62: the drain section of the Injuries tab
OT_FIELD_W = 90                        # px, the OT field (UI)
DRAIN_TABLE_H = 140                    # px, the drain table height (UI)
LINE_CHARS = SHELL["big_tabs"]["line_chars"]


REMOVE = "remove_taken"                # package 40 P4 (decision 5): the editor-mode Remove button
EDIT = "edit_record"                   # package 41 P2: the editor-mode Edit button (the generic form, D40)
FREE = ("new_item", "new_base_item", "drop_bag", "add_own", "own_class", "class_magic", "add_drive", "new_file", "new_entry",
        "export_file", "import_file", "paste_code", "class_card", "set_name")     # need no row


def fit_height(table, most):
    """The table as tall as its rows, at most `most` of them (then it scrolls): package 79, part 0.6."""
    height = table.horizontalHeader().sizeHint().height() + table.frameWidth() + table.frameWidth()
    height += sum(table.rowHeight(i) for i in range(min(most, table.rowCount())))
    table.setFixedHeight(height + (table.horizontalScrollBar().sizeHint().height()
                                   if table.horizontalScrollBar().isVisible() else 0))
    return height


def expand_button(slot):
    b = QPushButton()
    b.setObjectName("small")
    b.clicked.connect(lambda _=False: slot())
    return b


def is_expanded(block):
    win = block.win
    return bool(win is not None and getattr(win, "expanded", None) == block.item.get("id", block.pid))


def toggle(block, tab):
    """"Expand" / "Fold" of a page: the player's own word (package 79: remembered for the tab)."""
    win = block.win
    if win is None:
        return None
    expanding = not is_expanded(block)
    win.big.pressed(tab, expanding)
    return win.expand_block(block.item.get("id", block.pid) if expanding else None)


class _ShortLines(QObject):
    """A wrapped text of a page that has the whole window breaks at about 90 signs (package 79): the rest of its place
    stays empty on the right (a margin, so the text stays where it is)."""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

    def fit(self, label):
        limit = label.fontMetrics().averageCharWidth() * LINE_CHARS
        right = max(0, label.width() - limit) if is_expanded(self.page.block) else 0
        if label.contentsMargins().right() != right:
            label.setContentsMargins(0, 0, right, 0)

    def eventFilter(self, label, event):
        if event.type() == QEvent.Resize:
            self.fit(label)
        return False


def limit_lines(page):
    if not hasattr(page, "short_lines"):
        page.short_lines = _ShortLines(page)
    for label in page.findChildren(QLabel):
        if label.wordWrap():
            label.installEventFilter(page.short_lines)
            page.short_lines.fit(label)


class Page(QWidget):
    TAB = ""
    COLS = ()
    ACTIONS = ()
    REMOVABLE = False                  # package 40 P4: the page has the editor-mode Remove (removable() says what)
    EDITABLE = False                   # package 41 P2: the page has the editor-mode Edit (target() says what)
    FREE = ()                          # package 77: more buttons that need no picked row
    EDITOR_ACTIONS = ()                # package 41 P2: action buttons shown only in the editor mode

    def __init__(self, block):
        super().__init__()
        self.block, self.session, self._tr, self.rows = block, None, None, []
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        top = QHBoxLayout()
        self.summary = QLabel()
        self.summary.setWordWrap(True)
        top.addWidget(self.summary, 1)
        side = top
        if self.TAB in tl.HEAVY and rlu.rl.links_for(self.TAB):   # package 69: two buttons beside the summary cut a word
            side = FlowLayout()
        self.rule_buttons = rlu.add_buttons(side, self.TAB)   # package 61: the owner's rule documents of the tab
        self.expand_button = None
        if self.TAB in tl.HEAVY:
            self.expand_button = expand_button(self.toggle_expand)
            side.addWidget(self.expand_button)
        lay.addLayout(top)
        if side is not top:
            lay.addLayout(side)
        self.extra = FlowLayout()                    # package 87A: a narrow tab wraps the row, nothing is cut off
        lay.addLayout(self.extra)
        self.table = QTableWidget(0, len(self.COLS))
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        lay.addWidget(self.table, 1)
        self.empty = QLabel()
        self.empty.setObjectName("muted")
        self.empty.setWordWrap(True)
        lay.addWidget(self.empty)
        bar = FlowLayout()                 # package 60 P6: the buttons wrap; a Russian word is never cut
        self.buttons = {}
        for key in self.ACTIONS + ((EDIT,) if self.EDITABLE else ()) + ((REMOVE,) if self.REMOVABLE else ()):
            b = cp.by_key(QPushButton(), key)
            b.clicked.connect(lambda _=False, k=key: self.press(k))
            self.buttons[key] = b
            bar.addWidget(b)
        bar.addStretch(1)
        lay.addLayout(bar)
        self.bar = bar

    # ------------------------------------------------------------ common
    def retranslate(self, tr):
        self._tr = tr
        self.table.setHorizontalHeaderLabels([tr("tabs_page.col." + c) for c in self.COLS])
        for k, b in self.buttons.items():
            b.setText(tr("tabs_page." + k) if k in (REMOVE, EDIT) else tr("tabs_page.%s.%s" % (self.TAB, k)))
        self.sync_expand()
        rlu.retranslate(self.rule_buttons, tr)
        limit_lines(self)
        self._show()

    def refresh(self, session):
        self.session = session
        self._show()

    def expanded(self):
        return is_expanded(self.block)

    def sync_expand(self):
        """The text of the button after the block was expanded or folded (by the player or by itself)."""
        if self.expand_button is not None and self._tr is not None:
            self.expand_button.setText(self._tr("tabs_page.collapse" if self.expanded() else "tabs_page.expand"))
        if hasattr(self, "short_lines"):
            limit_lines(self)

    def toggle_expand(self):
        return toggle(self.block, self.TAB)

    def selected(self):
        r = self.table.currentRow()
        return self.rows[r] if 0 <= r < len(self.rows) else None

    def select(self, index):
        self.table.selectRow(index)

    def run(self, command, **params):
        return self.block.run(command, **params)

    def open_effects(self, collection="", oid="", catalog=None):
        """Package 38 P5: the effect editor for one carrier (or one catalog entry)."""
        from wp.ui.effect_dialog import open_effects
        win = self.block.win
        return None if win is None else open_effects(win, catalog, collection, oid)

    def fill(self, rows, texts):
        self.rows = rows
        self.table.setRowCount(len(rows))
        for i, row in enumerate(texts):
            for c, v in enumerate(row):
                it = QTableWidgetItem(str(v))
                it.setFlags(it.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(i, c, it)
        self.decorate()                  # before the widths: one measuring of a long list (package 79b)
        fit_columns(self.table)
        fill_width(self.table)
        self.empty.setText(self._tr("tabs_page.%s.empty" % self.TAB) if not rows else "")
        self.empty.setVisible(not rows)
        for key, b in self.buttons.items():    # an editor Add works on an empty table too (package 50, GP11)
            b.setEnabled(bool(rows) or not self.NEEDS_ROW or key in self.EDITOR_ACTIONS)

    NEEDS_ROW = True

    def decorate(self):
        """What a page adds to the cells it has just filled (the catalog: hovers, colours, header rows)."""

    def _show(self):
        if self._tr is None or self.session is None or self.session.character is None:
            return
        self.show_data(self._tr, self.session)
        self.block.win is None or quick_drag.page_source(self)
        for k in (REMOVE, EDIT) + self.EDITOR_ACTIONS:
            if k in self.buttons:
                self.buttons[k].setVisible(bool(getattr(self.session, "editor_mode", False)))

    def press(self, key):
        """A button: Remove (package 40 P4) runs remove_taken on what removable() names, the others act(key)."""
        if key == EDIT:
            r = self.edit_selected()
        elif key != REMOVE:
            r = self.act(key)
        else:
            target = self.removable()
            r = None if target is None else self.run(REMOVE, collection=target[0], oid=target[1])
        if r is None and self.rows and key not in FREE + self.FREE and self.selected() is None:     # package 77: never a silent button
            self.say("tabs_page.pick_row")
        return r

    def say(self, key):
        """A line of the message place under the page (package 77: a button that did nothing says why)."""
        self.block.message.setText(self._tr(key))
        self.block.message.setVisible(True)

    def removable(self):
        """(collection, id) of the selected taken record, or None."""
        return None

    def target(self):
        """(collection, id) of the selected record the Edit form opens (default: what Remove removes)."""
        return self.removable()

    def edit_selected(self):
        """Package 41 P2: the generic form of the selected record (editor mode only, D40)."""
        t = self.target()
        win = self.block.win
        if t is None or win is None:
            return None
        from wp.ui.form_dialog import open_form
        return open_form(win, t[0], t[1], title=self._tr("tabs_page.edit_record"))

    def show_data(self, tr, s):
        raise NotImplementedError

    def act(self, key):
        raise NotImplementedError


def yes(tr, v):
    return tr("tabs_page.yes") if v else ""


class InjuriesPage(Page):
    TAB = "injuries"
    EDITABLE = True

    def target(self):
        row = self.selected()
        return None if row is None else ("injuries", row[0])

    COLS = ("name", "severity", "heal_rating", "permanent", "charges")
    ACTIONS = ("take", "heal", "effects")
    NEEDS_ROW = False

    def __init__(self, block):
        super().__init__(block)
        self.ot_row = QHBoxLayout()        # package 70 D: OT is typed here; a click on OT anywhere comes to this field
        self.ot_label, self.ot_edit, self.ot_button = QLabel(), QLineEdit(), QPushButton()
        self.ot_edit.setMaximumWidth(OT_FIELD_W)
        self.ot_edit.returnPressed.connect(self.save_ot)
        self.ot_button.setObjectName("small")
        self.ot_button.clicked.connect(self.save_ot)
        for w in (self.ot_label, self.ot_edit, self.ot_button):
            self.ot_row.addWidget(w)
        self.ot_row.addStretch(1)
        self.layout().insertLayout(1, self.ot_row)
        self.severity = QComboBox()
        for sv in SEVERITIES:
            self.severity.addItem(sv, sv)
        self.extra.addWidget(self.severity)
        self.extra.addStretch(1)
        self.table.itemSelectionChanged.connect(self.heal_hint)
        self._drain_section()
        from wp.ui.action_rows import ActionRows
        self.downtime = ActionRows(self, "injuries")       # package 86 T3: the same actions where they belong
        self.layout().addWidget(self.downtime)

    def edit_ot(self):
        """The current number selected: the typed one replaces it."""
        self.ot_edit.setText(str(self.session.view("injuries")["trauma"]) if self.session is not None
                             and self.session.character is not None else "")
        self.ot_edit.selectAll()
        self.ot_edit.setFocus()
        return self.ot_edit

    def save_ot(self):
        """A number, "+N" or "-N" (like a resource); never below 0."""
        try:
            kind, n = tube_logic.parse_edit(self.ot_edit.text())
        except tube_logic.EditError as e:
            return self.block.win.message(self._tr(e.key, text=e.text))
        now = self.session.view("injuries")["trauma"]
        r = self.run("edit_sheet", trauma=max(0, now + n if kind == tube_logic.ADD else n))
        self.edit_ot()
        return r

    def _drain_section(self):
        """Package 62 (owner 2026-12-14): "Ability drain": one row per drained ability (ability, points, when, the
        text the player typed) and "Remove drain..." (points back to the max and the current; no balance back)."""
        self.dialog = None
        self.drain_title = QLabel()
        self.drain_title.setObjectName("block_title")
        self.drains = QTableWidget(0, len(DRAIN_COLS))
        self.drains.verticalHeader().setVisible(False)
        self.drains.setSelectionBehavior(QTableWidget.SelectRows)
        self.drains.setSelectionMode(QTableWidget.SingleSelection)
        self.drains.setMaximumHeight(DRAIN_TABLE_H)
        self.drain_button = QPushButton()
        self.drain_button.setObjectName("small")
        self.drain_button.clicked.connect(self.remove_drain)
        lay = self.layout()
        lay.addWidget(self.drain_title)
        lay.addWidget(self.drains)
        row = QHBoxLayout()
        row.addWidget(self.drain_button)
        row.addStretch(1)
        lay.addLayout(row)
        self.drain_rows = []

    def show_drains(self, tr, v):
        self.drain_title.setText(tr("tabs_page.injuries.drain_title"))
        self.drains.setHorizontalHeaderLabels([tr("tabs_page.col." + c) for c in DRAIN_COLS])
        self.drain_rows = list(v.get("drains", ()))
        self.drains.setRowCount(len(self.drain_rows))
        from wp.app import ability_hits as ah
        for i, (a, n, at, text) in enumerate(self.drain_rows):
            for c, val in enumerate((tr("stat." + a), n, ah.when_text(at) or "-", text or "-")):
                it = QTableWidgetItem(str(val))
                it.setFlags(it.flags() & ~Qt.ItemIsEditable)
                self.drains.setItem(i, c, it)
        fit_columns(self.drains)
        for part in (self.drain_title, self.drains, self.drain_button):     # package 79: nothing drained = no section
            part.setVisible(bool(self.drain_rows))
        self.drain_button.setText(tr("tabs_page.injuries.drain_remove"))
        self.drain_button.setToolTip(tr("tabs_page.injuries.drain_remove_hint"))
        self.drain_button.setEnabled(bool(self.drain_rows))
        self.drain_title.setToolTip(tr("tabs_page.injuries.drain_none") if not self.drain_rows else "")

    def remove_drain(self):
        from wp.app import ability_hits as ah
        from wp.ui import tab_abilities as tab
        r = self.drains.currentRow()
        ability = self.drain_rows[r][0] if 0 <= r < len(self.drain_rows) else (
            self.drain_rows[0][0] if self.drain_rows else None)
        return tab.open_hit(self, ah.UNDRAIN, ability)

    def heal_hint(self):
        """Package 58 (GP21, RULES/injuries.md "Healing rating"): the heal button only with a row; its hover names the
        rule (d12 rolled outside the program, <= the healing rating = healed; a permanent one: narrative only)."""
        b, row, tr = self.buttons["heal"], self.selected(), self._tr
        b.setEnabled(row is not None)
        if tr is None:
            return
        if row is None:
            b.setToolTip(tr("tabs_page.injuries.heal_hint_none"))
            return
        _jid, name, _sev, rl, permanent, _charges = row
        b.setToolTip(tr("tabs_page.injuries.heal_hint_permanent" if permanent else "tabs_page.injuries.heal_hint",
                        name=name, rl=rl))

    def show_data(self, tr, s):
        self.downtime.show_data(tr, s)
        v = s.view("injuries")
        rows = tl.injury_rows(v)
        self.summary.setText(tr("tabs_page.injuries.summary", ot=v["trauma"], n=len(rows)))
        self.ot_label.setText(tr("number.ot"))
        self.ot_button.setText(tr("tabs_page.injuries.ot_save"))
        self.ot_edit.setToolTip(tr("tabs_page.injuries.ot_hint"))
        if not self.ot_edit.hasFocus():
            self.ot_edit.setText(str(v["trauma"]))
        for i, sv in enumerate(SEVERITIES):
            self.severity.setItemText(i, tr("tabs_page.severity." + sv))
        sev_text = {sv: tr("tabs_page.severity." + sv) for sv in SEVERITIES}     # pkg 58: "light" -> its Russian word
        self.fill(rows, [(sev_text.get(name, name), sev_text.get(sev, sev), heal, yes(tr, perm),
                          charges) for _jid, name, sev, heal, perm, charges in rows])
        self.heal_hint()
        self.show_drains(tr, v)

    def act(self, key):
        if key == "effects":
            row = self.selected()
            return self.open_effects("injuries", row[0] if row else "")
        if key == "heal":                  # package 58 (GP21): the core command remove_injury, no OT price
            row = self.selected()
            return None if row is None else self.run("remove_injury", injury_id=row[0])
        return self.run("add_injury", severity=self.severity.currentData())


class DrivesPage(Page):
    TAB = "drives"
    EDITABLE = True
    REMOVABLE = True

    def target(self):
        row = self.selected()
        return None if row is None else ("drives", row[0])

    def press(self, key):
        """Package 41 P2: in the editor mode a drive is added (then its form opens), edited and removed."""
        if key == "remove_taken":
            t = self.target()
            return None if t is None else self.run("remove_drive", did=t[1])
        if key == "add_drive":
            r = self.run("add_drive", name=self._tr("tabs_page.drives.new_name"))
            if r is not None and r.ok and self.block.win is not None:
                from wp.ui.form_dialog import open_form
                did = self.session.character.drives[-1].did
                return open_form(self.block.win, "drives", did, title=self._tr("tabs_page.edit_record"))
            return r
        if key == "quest" and self.target() is not None and self.block.win is not None:      # package 77: taken, closed, its text
            from wp.ui.form_dialog import open_form
            return open_form(self.block.win, "drives_quest", self.target()[1], title=self._tr("tabs_page.drives.quest_title"))
        return super().press(key)

    COLS = ("name", "type", "level", "principle", "quest", "comfort_received")
    ACTIONS = ("quest", "up", "down", "add_drive")
    EDITOR_ACTIONS = ("add_drive",)

    def __init__(self, block):
        super().__init__(block)
        self.quests = {}
        self.table.cellClicked.connect(self.cell_clicked)

    def show_data(self, tr, s):
        v = s.view("notebook")
        rows = tl.drive_rows(v)
        dist, start, rem = tl.drive_summary(v)
        comfort = s.view("training")["comfort"]
        lines = [tr("tabs_page.drives.summary", dist=dist, start=start, comfort=comfort["current"])]
        lines += [tr(k, values=tuple(vals)) for k, vals in rem]
        self.summary.setText("\n".join(lines))
        self.fill(rows, [(name + (" !" if remind else ""), dtype, level, principle, tr("choice.quest_state." + quest), yes(tr, got))
                         for _did, name, dtype, level, principle, quest, got, remind in rows])
        self.quests = {d["did"]: d["quest"] for d in s.view("notebook")["drives"]}
        for r, row in enumerate(rows):
            text = self.quests.get(row[0]) or tr("tabs_page.drives.no_quest")
            self.table.item(r, self.COLS.index("quest")).setToolTip(text)

    def quest_text(self, row):
        """The quest of a drive (a click on its quest state; owner, package 36 P1.4)."""
        return self.quests.get(self.rows[row][0], "") if 0 <= row < len(self.rows) else ""

    def cell_clicked(self, row, col):
        if col == self.COLS.index("quest") and self.block.win is not None and self._tr is not None:
            self.block.win.info(self._tr("tabs_page.drives.quest_title"),
                                self.quest_text(row) or self._tr("tabs_page.drives.no_quest"))

    def act(self, key):
        row = self.selected()
        if row is None or key not in ("up", "down"):
            return None
        return self.run("drive_buy_up" if key == "up" else "drive_buy_down", did=row[0])


class RestPage(Page):
    TAB = "rest"
    COLS = ("option", "bp_cost")
    ACTIONS = ("short", "long")
    NEEDS_ROW = False

    def show_data(self, tr, s):
        v = s.view("rest")
        rows = tl.rest_rows(v)
        res = s.view("resources")
        from wp.ui.rest_dialog import notes, rest_actions
        said = (tr("tabs_page.rest.summary", heal=v["free_heal"], bp=res["bp"]["current"], bp_max=res["bp"]["max"]),)
        fill = tuple(tr("tabs_page.rest.pool", name=name, n=row["current"], max=row["max"])
                     for _pid, name, row, _act, _back in rest_actions(s))     # package 89B: the fuel is no option of the list
        self.summary.setText("\n".join(said + fill + notes(tr, v)))
        self.fill(rows, [(tr("tabs_page.rest.option." + o), c) for o, c in rows])

    def act(self, key):
        if key == "short":                 # package 62: the BP options are bought in the dialog (rest_dialog)
            from wp.ui.rest_dialog import open_short_rest
            return open_short_rest(self)
        from wp.ui.rest_dialog import run_long_rest
        return run_long_rest(self)
