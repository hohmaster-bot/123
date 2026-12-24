"""The Training tab (package 86 T, [OWNER]): only what is bought for training, ONE table, one row after another, under
small headings: abilities and HP, skills and languages, weapons and armor, magic and maneuvers, class, other, and the
two exchanges that GIVE training. A row: what, its choice, the price NOW (a dry run of the command: no second rule),
have, limit, "Buy"; a row that cannot be bought now is grey with the reason in its hover. Catalog trainings whose
purchase has a row are that row; the others (modules, own ones) are rows of the same table, the closed ones behind
"show locked". "Mastery of weapons" stays below or beside. Every change is a Session command (D25).
"""
from PySide6.QtWidgets import (QBoxLayout, QCheckBox, QComboBox, QLineEdit, QPushButton, QSpinBox, QVBoxLayout, QWidget)

from wp.app import actions
from wp.app import module_view
from wp.app import purchase_forms as pf
from wp.app import purchases as pu
from wp.app import ui_data
from wp.commands import CommandError, dispatch
from wp.ui import components as cp
from wp.ui import tab_logic as tl
from wp.ui.action_table import ActionTable, Row, action_rows, muted_color, reason, run_command
from wp.ui.tab_pages import REMOVE, Page, fit_height
from wp.ui.shell_data import SHELL

CAT_COLS = ("name", "choice", "price", "units", "limit", "state")
CATALOG, QUALIFY = "catalog", "qualify"
GROUPS = (("stats", ("buy_ability", "buy_hp", "buy_reaction")),
          ("skills", ("buy_skill_rank", "promote_skill", "buy_language", "make_language_native")),
          ("gear", ("buy_weapon_grade", "buy_combat_basics", "buy_shield_grade", "buy_armor_grade", QUALIFY)),
          ("magic", ("learn_spell", "buy_spell_upgrade", "buy_maneuver")),
          ("class", ("buy_professionalism",)),
          ("other", ("buy_base_slot", "buy_attention_course", "buy_seed", "sprout_seed", CATALOG)))
STRUCTURED = ("learn_spell", "buy_spell_upgrade", "buy_maneuver", "buy_professionalism")   # their inputs: a window
SKILLS = ("buy_skill_rank", "promote_skill")
DRY_TRAINING = 10 ** 9                 # a dry run that cannot fail on the money (to read a price)
PURCHASE, GROUP = "purchase:", "group:"
NL = "\n"
TABLE_LEAST, TABLE_UNDER = 200, 60   # px: the least height of the table and what stands under it (two columns)
UNITS_MAX = 1000                       # the units spin box range (the limit is checked by the command)


class _Purchases:
    """The purchases of the table by their command (what the old purchase row offered to tests and scripts)."""

    def __init__(self, page):
        self.page, self.last = page, ""

    def choose(self, pid, value=""):
        self.last = pid
        self.page.values.setdefault(pid, {})["value"] = value
        self.page._show()

    def buy(self):
        return self.page.press_purchase(self.last)


class TrainingPage(Page):
    TAB = "training"
    COLS = ("name", "qualification", "bought")
    ACTIONS = ("qualify",)
    REMOVABLE = True

    def removable(self):
        """Package 40 P4: the selected catalog training the character has (units > 0)."""
        r = self.catalog.currentRow()
        if not 0 <= r < len(self.cat_rows):
            return None
        tid = self.cat_rows[r][0]
        return ("trainings", tid) if any(t.tid == tid for t in self.session.character.trainings) else None

    def press(self, key):
        if key == REMOVE and self.removable() is None:
            self.say("tabs_page.training.not_taken")             # package 77: a silent button
            return None
        return super().press(key)

    def __init__(self, block):
        super().__init__(block)
        root = self.layout()
        actions_bar = root.takeAt(root.count() - 1).layout()     # the button bar of the page
        actions_bar.setParent(None)
        root.removeWidget(self.table)
        root.removeWidget(self.empty)
        self.table.setParent(self)
        self.table.hide()                                       # the qualifications are rows of the one table
        self.values, self.exchange = {}, {}
        self.columns = QBoxLayout(QBoxLayout.TopToBottom)       # package 79: side by side when the tab is wide
        root.addLayout(self.columns, 1)
        self.left, self.right = QWidget(), QWidget()
        for side in (self.left, self.right):
            box = QVBoxLayout(side)
            box.setContentsMargins(0, 0, 0, 0)
        self.columns.addWidget(self.left, 3)
        self.columns.addWidget(self.right)
        lay = self.left.layout()
        self.show_locked = QCheckBox()
        self.show_locked.toggled.connect(lambda _=False: self._show())
        lay.addWidget(self.show_locked)
        self.search = QLineEdit()
        self.search.textChanged.connect(lambda _=None: self._show())
        lay.addWidget(self.search)
        self.catalog = ActionTable(len(CAT_COLS))
        lay.addWidget(self.catalog)
        lay.addWidget(self.empty)
        lay.addLayout(actions_bar)
        lay.addStretch(1)
        lay = self.right.layout()
        from wp.ui.mastery_panel import MasteryPanel
        self.mastery = MasteryPanel(self)                 # package 78: every weapon group, its level and bonuses
        lay.addWidget(self.mastery)
        self.slots_button = QPushButton()  # package 59 (GP31): the Sources of the base slots
        self.slots_button.setObjectName("small")
        self.slots_button.clicked.connect(lambda _=False: self.open_slot_sources())
        lay.addWidget(self.slots_button)
        lay.addStretch(1)
        self.purchases = _Purchases(self)
        self.cat_rows = []

    def wide(self):
        """Two columns: the tab has the whole window and is wide enough (package 79)."""
        return self.expanded() and self.width() >= SHELL["big_tabs"]["two_columns"] * self.block.scale

    def arrange_columns(self):
        way = QBoxLayout.LeftToRight if self.wide() else QBoxLayout.TopToBottom
        if self.columns.direction() != way:
            self.columns.setDirection(way)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        was = self.columns.direction()
        self.arrange_columns()
        if self.columns.direction() != was or self.wide():
            self._height()

    def sync_expand(self):
        super().sync_expand()
        if hasattr(self, "columns"):
            self.arrange_columns()

    def open_slot_sources(self):
        from wp.ui.sources_dialog import open_sources
        return open_sources(self.block.win, "base_slots") if self.block.win is not None else None

    def show_data(self, tr, s):
        v = s.view("training")
        from wp.app import number_tips as nt      # package 59 (GP31): the base slots hover and Sources
        self.slots_button.setText(tr("tabs_page.base.slots_button"))
        self.slots_button.setToolTip(nt.tip(tr, s, "base_slots"))
        self.summary.setToolTip(nt.tip(tr, s, "base_slots"))
        tp, level, slots, reactions, comfort, attention = tl.training_summary(v)
        self.summary.setText(tr("tabs_page.training.summary", tp=tp, level=level, slots=slots, reactions=reactions,
                                comfort=comfort, attention=attention))
        quals = tl.qualification_rows(s.character.items, s.view("items")["items"])
        self.fill(quals, [(name, top, tr("qualification.level", level=level, top=top))
                          for _iid, name, top, level in quals])
        self.table.hide()
        self.empty.hide()
        self.buttons["qualify"].setVisible(False)
        self.mastery.show_data(tr, s)
        self.show_locked.setText(tr("tabs_page.training.show_locked"))
        self.search.setPlaceholderText(tr("tabs_page.training.search"))
        self._table(tr, s, quals)
        if REMOVE in self.buttons:      # package 77: a press on a row that is not a taken training says so
            self.buttons[REMOVE].setEnabled(True)

    # ------------------------------------------------------------ the rows
    def _table(self, tr, s, quals):
        found = lambda name: tl.name_found(name, self.search.text())       # noqa: E731
        rows, meta = [], []

        texts_of = ui_data.training_texts(s, tr)          # package 55: the text and the price formula on hover
        self.rules = {}                                   # command -> the words of its catalog training
        for tid, *_rest in s.view("trainings"):
            pid = (ui_data.catalog_entry(s, "trainings", tid) or {}).get("purchase")
            if pid and texts_of.get(tid):
                self.rules.setdefault(pid, texts_of[tid])

        def add(row, info):
            rows.append(row)
            meta.append(info)
        for group, ids in GROUPS + (("exchange", ()),):
            here = []
            for pid in ids:
                if pid == CATALOG:
                    here += self._catalog_rows(tr, s, found)
                elif pid == QUALIFY:
                    here += [self._qualify_row(tr, s, q) for q in quals if found(q[1])]
                elif found(tr("purchase." + pid)):
                    here.append(self._purchase_row(tr, s, pid))
            if group == "exchange":
                for row in action_rows(tr, s, self.block.win, "training", self.exchange, self._exchange, self._show):
                    if found(row.cells[0]):
                        row.cells = [row.cells[0], "", row.cells[2], "", "", ""]
                        here.append((row, (row.key, row.cells[0], None, row.cells[2], 0, None, not row.why, ())))
            if here:
                title = tr("training.group." + group)
                add(Row(GROUP + group, [title] + [""] * (len(CAT_COLS) - 1), head=True),
                    (GROUP + group, title, None, "", 0, None, True, ()))
                for row, info in here:
                    add(row, info)
        self.cat_rows = meta
        self.catalog.fill(rows, [tr("tabs_page.col." + c) for c in CAT_COLS], muted_color(s, self.block.win),
                          cp.warning_color(s, self.block.win))
        self._height()

    def _height(self):
        """One column: the table is as tall as its rows (the tab scrolls). Two columns (package 79): it takes the
        height of the tab and scrolls inside, so the search and the mastery stay in sight."""
        if not self.wide():
            fit_height(self.catalog, self.catalog.rowCount())
            return
        area = self.parentWidget()
        while area is not None and not hasattr(area, "verticalScrollBar"):
            area = area.parentWidget()
        if area is not None:
            above = self.catalog.mapTo(self, self.catalog.rect().topLeft()).y()
            self.catalog.setFixedHeight(max(TABLE_LEAST, area.viewport().height() - above - TABLE_UNDER))

    def _have(self, ch, pid, value):
        if pid == "buy_ability" and value in ch.abilities:
            return ch.abilities[value].base
        if pid in ("buy_skill_rank", "promote_skill"):
            return next((x.ranks for x in ch.skills if x.name == value), "")
        return {"buy_reaction": "reactions", "buy_attention_course": "attention_course",
                "buy_professionalism": "professionalism"}.get(pid) and getattr(
            ch, {"buy_reaction": "reactions", "buy_attention_course": "attention_course",
                 "buy_professionalism": "professionalism"}[pid])

    def _choice(self, tr, s, pid):
        mine = self.values.setdefault(pid, {})
        found = pu.choices(s, pid)
        if found is None:                                  # a typed name
            edit = QLineEdit(mine.get("value", ""))
            edit.setPlaceholderText(tr("purchase.name"))
            edit.editingFinished.connect(lambda e=edit: self._chosen(pid, e.text().strip()))
            return edit, mine.get("value", "")
        if not pu.item(pid).get("choices"):
            return None, ""
        box = QComboBox()
        stats = pu.item(pid).get("choices") == "stats"
        for value, text in found:
            word = tr(("stat." if stats else "skill.") + str(value))
            box.addItem(word if stats or pid in SKILLS and word != "skill." + str(value) else text, value)
        box.setCurrentIndex(max(0, box.findData(mine.get("value"))))
        mine["value"] = box.currentData() or ""
        box.activated.connect(lambda _=0, b=box: self._chosen(pid, b.currentData()))
        return box, mine["value"]

    def _chosen(self, pid, value):
        if self.values.setdefault(pid, {}).get("value") != value:
            self.values[pid]["value"] = value
            self._show()

    def _purchase_row(self, tr, s, pid):
        ch, win = s.character, self.block.win
        title = tr("purchase." + pid)
        if pid in STRUCTURED:
            _deltas, refusal = pf.offer(s, pid)
            from wp.app import forms
            why = "" if refusal is None or isinstance(refusal, forms.FormError) else reason(tr, win, refusal)
            have = self._have(ch, pid, "")
            said = tr("purchase.choose_in_dialog")
            row = Row(PURCHASE + pid, [title, "", said, have or "", "", ""], None,
                      lambda p=pid: self.open_window(p), tr("purchase.buy"), why, said)
            return row, (PURCHASE + pid, title, None, said, have or 0, None, not why, ())
        choice, value = self._choice(tr, s, pid)
        price, refusal = pu.offer(s, pid, value)
        said = "" if price is None else str(price)              # the price NOW; its rule is in the hover
        short = 0 if price is None else price - ch.training
        why = reason(tr, win, refusal)
        have = self._have(ch, pid, value)
        have = "" if have is None else have
        row = Row(PURCHASE + pid, [title, "", said, have, "", ""], choice, lambda p=pid: self.press_purchase(p),
                  tr("purchase.buy"), why, NL.join(x for x in (
                      tr("catalog_col.missing", n=short) if short > 0 else "", self.rules.get(pid, "")) if x),
                  (2,) if short > 0 else ())
        return row, (PURCHASE + pid, title, None, said, have, None, not why, ())

    def press_purchase(self, pid):
        value = self.values.get(pid, {}).get("value", "")
        choice_of = pu.item(pid).get("choices")
        return self.run(pid, **pu.params(pid, value, self.session)) if choice_of else self.run(pid)

    def open_window(self, pid):
        from wp.ui.purchase_dialog import open_purchase
        return None if self.block.win is None else open_purchase(self.block.win, pid)

    def _qualify_row(self, tr, s, q):
        iid, name, top, level = q
        title = tr("training.qualify_row", name=name)
        price, short = self._qualify_price(s, iid, level) if level < top else ("", False)
        have = tr("qualification.level", level=level, top=top)
        why = "" if level < top else have
        if short:
            why = tr("catalog_col.missing", n=short)
        row = Row(QUALIFY + ":" + iid, [title, "", price, level, top, ""], None,
                  lambda: self.run("buy_item_qualification", iid=iid, to_level=level + 1), tr("purchase.buy"), why, have)
        return row, (QUALIFY + ":" + iid, title, None, price, level, top, not why, ())

    def _qualify_price(self, s, iid, level):
        """(the price of the next level, the training missing): a dry run of the command."""
        from dataclasses import replace
        ch = replace(s.character, training=DRY_TRAINING)
        try:
            r = dispatch(ch, "buy_item_qualification", iid=iid, to_level=level + 1)
        except CommandError:
            return "", 0
        price = DRY_TRAINING - r.state.training
        return str(price), max(0, price - s.character.training)

    def _catalog_rows(self, tr, s, found):
        out, ch = [], s.character
        links, danger = s.view("links"), cp.danger_color(s, self.block.win)
        texts_of = ui_data.training_texts(s, tr)
        show = self.show_locked.isChecked()
        for tid, name, module, price, units, limit, ok, why in s.view("trainings"):
            entry = ui_data.catalog_entry(s, "trainings", tid)
            if (entry or {}).get("purchase") or not (ok or show or units) or not found(name):
                continue
            said = "" if ok else ui_data.lock_text(s, tr, why)           # names (GP69)
            other = (entry or {}).get("module") not in module_view.COMMON
            mine = self.values.setdefault(tid, {})
            spin = QSpinBox()
            spin.setRange(1, UNITS_MAX)
            spin.setValue(int(mine.get("units") or 1))
            spin.valueChanged.connect(lambda n, m=mine: m.__setitem__("units", n))
            short = price - ch.training if isinstance(price, int) else 0
            tip = tl.link_tooltip(links, "training:" + tid, tr, danger, NL.join(
                x for x in (tr("training.row_module", name=ui_data.module_name(module)) if other else "",
                            tr("catalog_col.missing", n=short) if short > 0 else "", texts_of.get(tid, "")) if x))
            row = Row(tid, [name, "", price, units, "" if limit is None else limit, said or tr("tabs_page.training.open")],
                      spin, lambda t=tid: self.buy_catalog(t), tr("purchase.buy"), said, tip,
                      (2,) if short > 0 else ())
            out.append((row, (tid, name, module, price, units, limit, ok, why)))
        return out

    def _exchange(self, command, params, _aid):
        return run_command(self, command, params)

    # ------------------------------------------------------------ catalog trainings
    def select_training(self, tid):
        self.catalog.selectRow([r[0] for r in self.cat_rows].index(tid))

    def buy_catalog(self, tid, units=None):
        entry = ui_data.catalog_entry(self.session, "trainings", tid)
        n = int(units or self.values.get(tid, {}).get("units") or 1)
        return self.run("buy_training", training=entry, units=n)

    def buy(self, units=None):
        """The selected row, as its button does (keys, tests, the walkthrough)."""
        r = self.catalog.currentRow()
        tid = self.cat_rows[r][0] if 0 <= r < len(self.cat_rows) else GROUP
        if tid.startswith(PURCHASE):
            pid = tid[len(PURCHASE):]
            return self.open_window(pid) if pid in STRUCTURED else self.press_purchase(pid)
        if tid.startswith((GROUP, QUALIFY)) or any(a["id"] == tid for a in actions.ACTIONS):
            self.say("tabs_page.pick_row")
            return None
        return self.buy_catalog(tid, units)

    def act(self, key):
        row = self.selected()
        if row is None:
            return None
        iid, _name, _top, level = row
        return self.run("buy_item_qualification", iid=iid, to_level=level + 1)
