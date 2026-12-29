"""The catalog window of the new screen (package 95 point 9, catalog_prompt.md; the drawings catalog.html, catalog_weapons.html): the kinds in
rows without arrows, at the left the search and the filters (no counts), in the middle the list in plain words, at the right the card of the
chosen entry with ONE main button that names the act and its price. The commands, the undo and the former page (tab_catalogs.py, its hidden
buttons) stay: this is only another face. The card: ns_catalog_card.py."""
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLineEdit, QScrollArea, QTableWidget, QVBoxLayout, QWidget

from wp.app import catalog_columns as cc
from wp.app import catalog_spells as cs
from wp.app import catalog_words as cw
from wp.app import module_view as mv
from wp.app import ui_data
from wp.ui import components as cp
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_parts as np
from wp.ui import ns_width as nw
from wp.ui.flow_layout import FlowLayout
from wp.ui.ns_catalog_card import EntryCard
from wp.ui.tab_catalogs import CatalogsPage

ORDER = ("", "weapons", "armor_shields", "items", "spells", "feats", "skills", "weapon_groups", "trainings", "statuses", "summon_templates",
         ui_data.PACKS, "race_abilities", "class_abilities", "classes", "drive_types", "mechanics", "organizations", "damage_types", "doll_slots", "templates")
LEFT_W, CARD_W, LEAST_H = 222, 336, 520      # px at 100 %
STRIP_MOST = 12                        # a filter of more values is a button with a list
GRID3, NINE = 3, 9
SPELLS = "spells"
FIRST_VIEW = {"items": "thing", "armor_shields": "armor", "feats": "feat", "statuses": "buff", "weapon_groups": "group"}   # the others stand in the form
WIDTHS = {"circle": 56, "dist": 72, "price": 76, "type": 130, "weight": 56, "hands": 48, "crit": 84, "damage": 96, "level": 124, "ac": 48, "max_dex": 72,
          "skill": 72, "penalty": 90, "category": 84, "slot": 110, "mark": 96, "scale": 72, "difficulty": 84, "mana": 56, "time": 110}
RIGHT = ("circle", "dist", "price", "weight", "hands", "ac", "max_dex", "skill", "scale", "difficulty", "mana")


class Choice(QWidget):
    """One of several under one another (look "pick"); more than twelve = a button with a list."""

    def __init__(self, on_pick):
        super().__init__()
        self.setObjectName("list_inner")
        self.on_pick, self.parts, self.now = on_pick, {}, None
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.lay.setSpacing(0)

    def put(self, parts, now):
        if tuple(k for k, _t in parts) != tuple(self.parts):
            nk.clear(self.lay)
            self.parts = {}
            for key, _text in parts:
                b = self.parts[key] = nk.Button("", "b", look=lk.PICK)
                b.setCheckable(True)
                nk.paint(b, "left", True)
                b.clicked.connect(lambda _=False, k=key: self.press(k))
                self.lay.addWidget(b)
        for key, text in parts:
            self.parts[key].setText(text)
            self.parts[key].setChecked(key == now)
        self.now = now

    def press(self, key):
        same, self.now = key == self.now, key
        for k, b in self.parts.items():
            b.setChecked(k == key)
        if not same:
            self.on_pick(key)


class NewCatalog(CatalogsPage):
    def __init__(self, block):
        super().__init__(block)
        self.chosen, self.kept, self.kind_buttons, self.shown_rows, self.said = {}, "", {}, [], ""
        self.cls, self.circle_now, self.school_now, self.class_set = "", None, "", False
        self.compare, self.stamps = None, {}
        self.old = QWidget(self)               # the former controls: alive (their methods work), never seen
        self.old.hide()
        self._put_away()
        top = self.top = QWidget()
        self.kinds_row = FlowLayout()
        self.kinds_row.setContentsMargins(0, 0, 0, 0)
        top.setLayout(self.kinds_row)
        body = QHBoxLayout()
        self.left = QWidget()
        self.left.setObjectName("list_inner")
        self.left_lay = QVBoxLayout(self.left)
        self.left_lay.setContentsMargins(0, 0, 0, 0)
        self.find = QLineEdit()
        self.find.setProperty("ns", "field")
        self.find.textChanged.connect(lambda _t: self.again())
        self.find.returnPressed.connect(lambda: None)          # Enter never buys
        self.filters = QWidget()
        self.filters.setObjectName("list_inner")
        self.filter_lay = QVBoxLayout(self.filters)
        self.filter_lay.setContentsMargins(0, 0, 0, 0)
        area = self.filter_area = QScrollArea()
        area.setObjectName("list_area")
        area.setWidgetResizable(True)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        area.setWidget(self.filters)
        low = QHBoxLayout()
        self.own_button, self.paste_button = nk.Button("", "b"), nk.Button("", "b")
        self.own_button.clicked.connect(lambda _=False: self.create())
        self.paste_button.clicked.connect(lambda _=False: self.press("paste_code"))
        low.addWidget(self.own_button, 1)
        low.addWidget(self.paste_button, 1)
        self.left_lay.addWidget(self.find)
        self.left_lay.addWidget(area, 1)
        self.left_lay.addLayout(low)
        self.card = EntryCard(self)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        body.addWidget(self.left)
        body.addWidget(self.table, 1)
        body.addWidget(self.card)
        self.layout().insertWidget(0, top)
        self.layout().insertLayout(1, body, 1)
        self.body = body
        self.table.itemSelectionChanged.connect(self.show_card)
        self.parts = {}

    def _put_away(self):
        """The rows of the former window."""
        for w in (self.summary, self.tabs, self.search, self.source, self.kind, self.types, self.others, self.empty, self.more) + tuple(
                b for b in self.buttons.values() if isinstance(b, QWidget)) + tuple(self.rule_buttons):
            w.setParent(self.old)

    # ------------------------------------------------------------ the kinds
    def open_kind(self, kind):
        """Another page of the window; each kind keeps its filters while the window is open."""
        self.said, self.compare = "", None
        if kind == ui_data.PACKS:
            self.show_packs(True)
        else:
            if self.packs_tab():
                self.tabs.blockSignals(True)
                self.show_packs(False)
                self.tabs.blockSignals(False)
            i = self.kind.findData(kind)
            if self.kind.currentIndex() == i:
                self._show()
            else:
                self.kind.setCurrentIndex(max(0, i))
        self.kept = ""
        self.pick_first()
        self.find.setFocus()

    def create(self):
        """C12: "Create your own" on a kind with one form opens it at once; else the choice of the type stands before it."""
        from wp.app import create as cr
        from wp.ui.create_dialog import open_view
        view = cr.BY_KIND.get(self.kind_now(), "") or FIRST_VIEW.get(self.kind_now(), "")
        return open_view(self.block.win, view) if view else self.press("new_entry")

    def kind_now(self):
        return ui_data.PACKS if self.packs_tab() else self.kind.currentData() or ""

    def _kinds(self, tr, s):
        every = [""] + [k for k in ui_data.catalog_kinds() if ui_data.kind_shown(s, k)]
        wanted = [k for k in ORDER if k in every] + [k for k in every if k not in ORDER]
        if list(self.kind_buttons) != wanted:
            nk.clear(self.kinds_row)
            self.kind_buttons = {}
            for k in wanted:
                b = self.kind_buttons[k] = nk.Button("", "b", look=lk.TAB)
                b.setCheckable(True)
                b.clicked.connect(lambda _=False, x=k: self.open_kind(x))
                self.kinds_row.addWidget(b)
        for k, b in self.kind_buttons.items():
            b.setText(tr("tabs_page.catalog_kind." + k) if k else tr("ns.cat.all_kinds"))
            b.setChecked(k == self.kind_now())
            b.ensurePolished()
            b.setFixedWidth(nw.natural(b, 0))

    # ------------------------------------------------------------ the filters
    def field_choice(self):
        """{field: value} of the kind of now, for the index; the spells have their own (class, circle, school)."""
        return dict(self.chosen.get(self.kind_now(), {})) if hasattr(self, "chosen") else super().field_choice()

    def _field_filters(self, tr, s, ix):
        """The filters are made by _left; the former choosers are not built."""

    def choose_field(self, field, value):
        mine = self.chosen.setdefault(self.kind_now(), {})
        mine.pop(field, None)
        if value not in ("", None):
            mine[field] = value
        self.again()

    def again(self):
        """Another filter: the first row is chosen anew."""
        self.kept, self.said = "", ""
        self._show()
        self.pick_first()

    def _title(self, text):
        self.filter_lay.addWidget(nk.label(text, "word"))

    def _choice(self, name, parts, now, pick):
        c = self.parts[name] = Choice(pick)
        c.put(parts, now)
        frame = QFrame()
        frame.setProperty("look", lk.PICK)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(2, 2, 2, 2)
        lay.addWidget(c)
        self.filter_lay.addWidget(frame)

    def _open(self, name, title, parts, now, pick):
        """A button with a list."""
        words = dict(parts)
        b = self.parts[name] = nk.Button(words.get(now, title), "b", look=lk.OPEN)
        nk.paint(b, "left", True)
        nk.paint(b, "shown", bool(now) or None)
        b.clicked.connect(lambda _=False: nc.actions(self.block.win, b, title, [(str(k) or "all", t, lambda k=k: pick(k)) for k, t in parts]))
        self.filter_lay.addWidget(b)

    def _left(self, tr, s):
        """The filters of this kind: up to twelve values under one another, more = a button with a list; a value without rows is not there."""
        cp.drop_focus(self.filters)
        nk.clear(self.filter_lay)
        self.filter_lay.setSpacing(nk.px(lk.INK["scale"], "between_y"))
        self.parts, kind = {}, self.kind_now()
        ix = ui_data.catalog_index(s, ui_data.ALL, kind)
        if kind == SPELLS:
            self._spell_filters(tr, s, ix["rows"])
        if kind == "feats":
            from wp.ui.ns_feats import open_tree
            b = self.parts["tree"] = nk.Button(tr("ns.feats.title"), "b", look=lk.OPEN)
            b.clicked.connect(lambda _=False: open_tree(self.block.win))
            self.filter_lay.addWidget(b)
        for f in ix["filters"]:
            field, now = f["field"], self.field_choice().get(f["field"], "")
            if field == "module" or kind == SPELLS and field in ("circle", "classes"):
                continue
            values = [(v, self.value_text(tr, s, field, v)) for v in ix["field_values"].get(field, ())]
            if not values:
                continue
            name = tr("catalog.field." + field)
            if f.get("type") == "range":
                self._open(field, tr("ns.cat.field_all", field=name), [("", tr("ns.cat.all"))] + [((v, v), "%s %s" % (name, v)) for v, _t in values], now,
                           lambda v, x=field: self.choose_field(x, v))
            elif len(values) < STRIP_MOST:
                self._title(name)
                self._choice(field, [("", tr("ns.cat.all"))] + values, now, lambda v, x=field: self.choose_field(x, v))
            else:
                self._open(field, tr("ns.cat.field_all", field=name), [("", tr("ns.cat.all"))] + values, now, lambda v, x=field: self.choose_field(x, v))
        if any(f["field"] == "module" for f in ix["filters"]):
            mid = mv.mid_of(s)
            self.chosen.setdefault(kind, {}).setdefault("module", mv.choice(mid))
            if self.chosen[kind]["module"] != mv.choice(mid):
                self.chosen[kind]["module"] = mv.choice(mid)
            self._open("module", tr("catalog.field.module"), list(mv.options(tr, mid)), mv.choice(mid), self.choose_module)
        sources = {r.source for r in ix["rows"]}
        if len(sources) > 1:
            self._open("source", tr("tabs_page.catalogs.all_sources"), [("", tr("tabs_page.catalogs.all_sources"))] + [(x, self.labels.get(x, x)) for x in sorted(sources)],
                       self.source.currentData() or "", self.choose_source)
        self.filter_lay.addStretch(1)

    def choose_module(self, value):
        mv.put(mv.mid_of(self.session), value)
        self.again()

    def choose_source(self, value):
        self.source.setCurrentIndex(max(0, self.source.findData(value)))
        self.again()

    def _spell_filters(self, tr, s, rows):
        """Whose spells, the circle as a square of three by three with "0" and "all" beside the word, the schools."""
        own = cs.own_class(s)
        if not self.class_set:
            self.cls, self.class_set = own if cs.starts_with_own(s) else "", True
        self._title(tr("ns.cat.whose"))
        strip = self.parts["whose"] = np.Strip(self.choose_class)
        parts = ([(own, cs.class_word(tr, own).capitalize())] if own else []) + ([(self.cls, cs.class_word(tr, self.cls).capitalize())] if self.cls and self.cls != own else [])
        strip.put(parts + [("", tr("ns.cat.all"))], self.cls)
        strip.set_scale(lk.INK["scale"])
        self.filter_lay.addWidget(strip)
        there = {c for r in rows for c in cs.levels(r.entry)}
        self._open("class", tr("ns.cat.other_class"), [(c, cs.class_word(tr, c).capitalize()) for c in sorted(there, key=lambda c: cs.class_word(tr, c))], "", self.choose_class)
        head = QHBoxLayout()
        head.addWidget(nk.label(tr("ns.cat.circle"), "word"), 1)
        few = self.parts["circle_few"] = np.Strip(self.choose_circle, "small")
        few.put([(0, "0"), (None, tr("ns.cat.all"))], self.circle_now if self.circle_now in (0, None) else "-")
        few.set_scale(lk.INK["scale"])
        head.addWidget(few, 1)
        self.filter_lay.addLayout(head)
        grid = self.parts["circle"] = nk.Grid(GRID3)
        grid.lay.setSpacing(0)
        self.circle_buttons = {}
        for n in range(1, NINE + 1):
            b = self.circle_buttons[n] = nk.Button(str(n), "b", look=lk.PICK)
            b.setCheckable(True)
            b.setChecked(n == self.circle_now)
            b.clicked.connect(lambda _=False, c=n: self.choose_circle(c))
            grid.put(b)
        frame = QFrame()
        frame.setProperty("look", lk.PICK)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(2, 2, 2, 2)
        lay.addWidget(grid)
        self.filter_lay.addWidget(frame)
        self._title(tr("ns.cat.school"))
        schools = {cs.school(r.entry) for r in rows}
        self._choice("school", [("", tr("ns.cat.all"))] + [(x, tr("spell_school." + x)) for x in cs.SCHOOLS if x in schools], self.school_now, self.choose_school)

    def choose_class(self, cls):
        self.cls = cls
        self.again()

    def choose_circle(self, n):
        self.circle_now = n
        self.again()

    def choose_school(self, school):
        self.school_now = school
        self.again()

    # ------------------------------------------------------------ the list
    def show_data(self, tr, s):
        if not hasattr(self, "card"):
            return
        self.labels = {lb.id: self.label_text(tr, lb) for lb in ui_data.catalog_index(s, ui_data.ALL, "drive_types")["sources"]}
        self._sources(tr, ui_data.catalog_index(s, ui_data.ALL, "drive_types")["sources"])
        scale = lk.INK["scale"]
        self.left.setFixedWidth(round(LEFT_W * scale))
        self.card.setFixedWidth(round(CARD_W * scale))
        self.table.setMinimumHeight(1)
        self.body.setSpacing(nk.px(scale, "col_gap"))
        self.find.setPlaceholderText(tr("ns.cat.find"))
        self.own_button.setText(tr("ns.cat.own"))
        self.paste_button.setText(tr("ns.cat.paste"))
        self._kinds(tr, s)
        self._left(tr, s)
        at = self.table.verticalScrollBar().value()
        self._list(tr, s)
        self._reselect()
        self.table.verticalScrollBar().setValue(at)
        self.show_card()

    def rows_now(self, s):
        """The rows of the filters and the search, the best answer first."""
        kind = self.kind_now()
        fields = {k: v for k, v in self.field_choice().items() if not (kind == SPELLS and k in ("circle", "classes"))}
        ix = ui_data.catalog_index(s, self.source.currentData() or ui_data.ALL, kind, fields=fields)
        return cs.found(ix["rows"], self.find.text())

    def _list(self, tr, s):
        """[(row or None, the cells)]: a None is the head of a group over the whole width."""
        kind, seeking = self.kind_now(), bool(self.find.text().strip())
        ctx = cc.Context(s, tr, self.lang())
        rows = self.rows_now(s)
        if kind == SPELLS:
            cols, lines = cw.spells(ctx, rows, self.cls, self.circle_now, self.school_now, seeking, self.folded)
        elif kind == ui_data.PACKS:
            cols, lines = cw.packs(ctx, rows)
        else:
            cols, lines = cw.plain(ctx, kind, rows, seeking, self.folded, self.sort.get(kind))
        self.cols, self.rows, self.groups = cols, [x.row for x in lines], [x.group for x in lines]
        self.shown_rows = lines
        t = self.table
        t.setUpdatesEnabled(False)
        t.clearSpans()
        t.clearContents()
        t.setColumnCount(len(cols))
        t.setRowCount(len(lines))
        t.setHorizontalHeaderLabels([tr("ns.cat.col.dist") if c == "dist" else tr("catalog_col." + c) for c in cols])
        self._widths(cols)
        good, muted = QColor(self.block.win.tokens.get("stat_good", "#80c080")) if self.block.win is not None else QColor(), lk.ink("muted")
        warn = QColor(cp.warning_color(s, self.block.win))
        for i, x in enumerate(lines):
            for c, cell in enumerate(x.cells):
                it = nk_item(cell.text, cols[c] in RIGHT)
                if cell.tone:
                    it.setForeground({"good": good, "muted": muted, "warn": warn}[cell.tone])
                if cell.full and cell.full != cell.text:
                    it.setToolTip(cell.full if len(cell.full) < cw.TIP else cell.full[:cw.TIP] + "...")
                t.setItem(i, c, it)
            if x.row is None:
                t.item(i, 0).setFlags(Qt.ItemIsEnabled)
                f = t.item(i, 0).font()
                f.setBold(True)
                t.item(i, 0).setFont(f)
                if len(cols) > 1:
                    t.setSpan(i, 0, 1, len(cols))
        if kind != ui_data.PACKS:
            self._pictures(tr, s, [None if x.row is None else x.cells for x in lines])
        t.setUpdatesEnabled(True)

    def _widths(self, cols):
        """The name and "what it does" share what the numbers leave; nothing goes over the edge."""
        head, scale = self.table.horizontalHeader(), lk.INK["scale"]
        head.setMinimumSectionSize(1)
        for i, c in enumerate(cols):
            wide = c in WIDTHS
            head.setSectionResizeMode(i, head.ResizeMode.Fixed if wide else head.ResizeMode.Stretch)
            if wide:
                head.resizeSection(i, round(WIDTHS[c] * scale))
            self.table.setItemDelegateForColumn(i, self.one_line)

    # ------------------------------------------------------------ the chosen row
    def row_id(self, row):
        return "" if row is None else "%s/%s" % (row.kind, row.id)

    def _reselect(self):
        at = next((i for i, r in enumerate(self.rows) if r is not None and self.row_id(r) == self.kept), None)
        self.table.blockSignals(True)
        if at is None:
            self.table.setCurrentCell(-1, -1)
        else:
            self.table.selectRow(at)
        self.table.blockSignals(False)

    def pick_first(self):
        at = next((i for i, r in enumerate(self.rows) if r is not None), None)
        if at is not None:
            self.table.selectRow(at)
            self.table.scrollToTop()

    def show_card(self):
        if not hasattr(self, "card"):
            return
        row = self.selected()
        if row is not None and self.row_id(row) != self.kept:
            if self.compare is not None and self.row_id(row) != self.row_id(self.compare):
                self.card.compare(self.compare, row)
                self.kept = self.row_id(row)
                return
            self.kept, self.said = self.row_id(row), ""
        self.card.show_row(row)

    def update_take(self):
        """The former buttons are out of sight; the card asks for itself."""

    def _show(self):
        if self._tr is None or self.session is None or self.session.character is None:
            return
        first = not self.kept
        self.show_data(self._tr, self.session)
        if first:
            self.pick_first()

    def took(self, r, row, text):
        """After a take: the same row stays, the words above the button say what was done."""
        if r is not None and r.ok:
            self.said = text
            self._show()
        return r

    def circle_of_take(self):
        return self.card.circle if self.kind_now() == SPELLS or self.selected() is not None and self.selected().kind == SPELLS else None

    def run(self, command, **params):
        """A spell is taken at the circle chosen in the card."""
        if command in ("catalog_buy", "catalog_add") and params.get("kind") == SPELLS and self.circle_of_take() is not None:
            params.setdefault("circle", self.circle_of_take())
        return super().run(command, **params)

    def sort_by(self, i):
        if self.kind_now() == SPELLS:                  # its order is the circle, the school, the name
            return
        super().sort_by(i)

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(0, self, self.find.setFocus)


def nk_item(text, right):
    from PySide6.QtWidgets import QTableWidgetItem
    it = QTableWidgetItem(text)
    it.setFlags(it.flags() & ~Qt.ItemIsEditable)
    if right:
        it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
    return it
