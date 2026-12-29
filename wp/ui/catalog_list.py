"""The table of the catalog page (package 79b part C; a part of wp/ui/tab_catalogs.CatalogsPage): the columns of the
shown tab, the warning colour of a price that cannot be paid, sorting by a header, the folding groups of the weapons, the
menu "More" of the rare buttons. What a cell says: wp/app/catalog_columns.py."""
import textwrap

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QAction, QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QMenu, QPushButton, QStyledItemDelegate, QStyleOptionViewItem

from wp.app import catalog_columns as cc
from wp.app import icons as ic
from wp.app import module_view as mv
from wp.app import org_data
from wp.app import ui_data
from wp.ui import components as cp
from wp.ui import icons as ui_icons
from wp.ui import stamp

NEWLINE = "\n"
TIP_SIGNS = 90                      # signs of one line of a long hover (UI, not a rule)
RARE = ("new_file", "export_file", "import_file", "reset")       # under "More"
FOLDED, SHUT = "\u25be", "\u25b8"         # the marks of an open and a folded group


class OneLine(QStyledItemDelegate):
    """A long text that stays in one line and is cut with "..." (package 86 F3)."""

    def initStyleOption(self, option, index):
        super().initStyleOption(option, index)
        option.features &= ~QStyleOptionViewItem.WrapText
        option.textElideMode = Qt.ElideRight


def _wrapped(text):
    return NEWLINE.join(textwrap.wrap(text, TIP_SIGNS)) if len(text) > TIP_SIGNS else text


def _beside(code, sign, toks, side):
    """The picture of the thing and, to the right of it, the stamp of its shop (empty places where there is none)."""
    out = QPixmap(side + side, side)
    out.fill(Qt.transparent)
    p = QPainter(out)
    picture = ui_icons.pixmap(code, toks, side) if code else None
    if picture is not None:
        p.drawPixmap(0, 0, picture)
    if sign is not None:
        p.drawPixmap(side, 0, stamp.pixmap(sign, toks, side))
    p.end()
    return QIcon(out)


class CatalogList:
    def _more_menu(self):
        """The rare buttons become the lines of one menu (a QAction answers setText / setEnabled like a button)."""
        self.more = cp.by_key(QPushButton(), "more")
        self.menu = QMenu(self.more)
        self.menu.setToolTipsVisible(True)
        for key in RARE:
            old = self.buttons[key]
            action = QAction(self)
            action.triggered.connect(lambda _=False, k=key: self.press(k))
            self.menu.addAction(action)
            self.buttons[key] = action
            old.hide()
            old.setParent(None)
            old.deleteLater()
        self.more.setMenu(self.menu)
        self.bar.addWidget(self.more)

    def _entries(self, tr, s):
        kind = self.kind.currentData() or ui_data.ALL
        if kind != self.field_kind:
            self._field_filters(tr, s, ui_data.catalog_index(s, ui_data.ALL, kind))
        ix = self._index(s, kind)
        self._field_filters(tr, s, ix)
        ix = self._index(s, kind)
        rows = ix["rows"]
        text = tr("tabs_page.catalogs.summary", n=len(rows))
        if ix["warnings"]:
            text += NEWLINE + tr("tabs_page.catalogs.warnings", n=len(ix["warnings"]),
                               list=", ".join("%s (%s / %s)" % (eid, mod, lab) for _k, eid, mod, lab in ix["warnings"]))
        self.summary.setText(text)
        kind = self.kind.currentData() or ""
        ctx = cc.Context(s, tr, self.lang())
        cols, cells = cc.table(ctx, kind, rows, self.labels)
        folded = () if self.search.text().strip() else self.folded      # the search opens the groups
        shown = cc.arranged(ctx, kind, rows, cells, cols, self.sort.get(kind), folded)
        lines = []
        for r, group in shown:
            if r is None:
                _gid, name, n, shut = group
                lines.append(["%s %s (%d)" % (SHUT if shut else FOLDED, name, n)] + [""] * (len(cols) - 1))
            else:
                lines.append([c.text for c in cells[id(r)]])
        self.groups = [g for _r, g in shown]
        self._columns(tr, cols)
        self.marks = [None if r is None else cells[id(r)] for r, _g in shown]
        self.fill([r for r, _g in shown], lines)
        self._others(tr, s, kind, rows)
        self._sort_mark(kind)

    def _others(self, tr, s, kind, rows):
        """Package 86 F4: nothing here, but something in other modules: a button that shows it."""
        choice, n = self.field_choice().get("module"), 0
        own = choice == mv.HERE and mv.own_only(mv.mid_of(s), kind)             # package 87C: this rule set shows only its own
        if choice and (not rows or own or self.search.text().strip()):
            fields = dict(self.field_choice(), module=mv.ALL)
            n = len(ui_data.catalog_index(s, self.source.currentData() or ui_data.ALL, kind or ui_data.ALL,
                                          text=self.search.text(), fields=fields)["rows"]) - len(rows)
        self.others.setText(tr("module_view.more", n=n))
        self.others.setVisible(bool(n))

    def lang(self):
        return self.block.win.lang() if self.block.win is not None else "ru"

    def _columns(self, tr, cols):
        self.cols = tuple(cols)
        self.table.clearSpans()
        self.table.setColumnCount(len(cols))
        self.table.setHorizontalHeaderLabels([tr("catalog_col." + c) for c in cols])
        kind = self.kind.currentData() or ""
        self.table.free_column = (cols.index("does"), kind != "items") if "does" in cols else None
        if "does" in cols:
            self.table.setItemDelegateForColumn(cols.index("does"), self.one_line)
        for i in range(len(cols)):
            if cols[i] != "does":
                self.table.setItemDelegateForColumn(i, None)
            self.table.horizontalHeader().setSectionHidden(i, False)

    def decorate(self):
        """Hovers (the full text; the id in the editor mode), the warning colour of a price that cannot be paid, the
        header rows over the whole width."""
        lines, self.marks = getattr(self, "marks", None), None
        if lines is None:                       # the packs tab has its own rows
            return
        tr, s = self._tr, self.session
        warn = QColor(cp.warning_color(s, self.block.win))
        editor = bool(s.editor_mode)
        for i, line in enumerate(lines):
            if line is None:
                self.table.item(i, 0).setFlags(Qt.ItemIsEnabled)
                if len(self.cols) > 1:
                    self.table.setSpan(i, 0, 1, len(self.cols))
                continue
            for c, cell in enumerate(line):
                tip = _wrapped(cell.full)
                if cell.missing:
                    self.table.item(i, c).setForeground(warn)
                    tip = tr("catalog_col.missing", n=cell.missing)
                if editor and c == 0 and self.rows[i] is not None:
                    tip = self.rows[i].id
                if tip:
                    self.table.item(i, c).setToolTip(tip)
        self._pictures(tr, s, lines)

    def _pictures(self, tr, s, lines):
        """Package 79b D: the small picture before a name; a name without one keeps the same place."""
        codes = {i: ic.entry(s, self.rows[i].kind, self.rows[i].entry) for i, line in enumerate(lines) if line is not None}
        brands = self._brands(s, codes)          # package 85: the stamp of the shop beside the name
        weights = {i: ic.entry_weight(self.rows[i].kind, self.rows[i].entry) for i in codes}
        if not any(codes.values()) and not brands:
            return
        toks, side = ui_icons.tokens(self.block.win, s)
        at = self.cols.index("category") if "category" in self.cols else len(self.cols) - 1    # package 87B B-1.5
        for i, mark in weights.items():
            ui_icons.put_weight(self.table.item(i, at), mark, toks, side, ic.word(tr, mark))
        self.table.setIconSize(QSize(side + side, side) if brands else ui_icons.size(side))
        made = {}
        for i, code in codes.items():
            name, sign = brands.get(i, ("", None))
            if (code, sign) not in made:
                made[code, sign] = _beside(code, sign, toks, side) if brands else (
                    ui_icons.icon(code, toks, side) if code else ui_icons.blank(side))
            cell = self.table.item(i, 0)
            cell.setIcon(made[code, sign])
            if name:
                cell.setToolTip(NEWLINE.join(x for x in (cell.toolTip(), name) if x))

    def _brands(self, s, rows):
        """{row: (the name of the organisation, (stamp form, color))} of the rows whose entry names one."""
        out, seen = {}, {}
        for i in rows:
            oid = self.rows[i].entry.get("organisation")
            if not oid:
                continue
            if oid not in seen:
                seen[oid] = ui_data.catalog_entry(s, "organizations", oid)
            if seen[oid]:
                e = seen[oid]
                out[i] = (org_data.brand_tip(s, self._tr, oid) or str(e.get("name") or oid), (str(e.get("stamp_form", "")), str(e.get("stamp_color", ""))))
        return out

    def _sort_mark(self, kind):
        head, sort = self.table.horizontalHeader(), self.sort.get(kind)
        on = bool(sort) and sort[0] in self.cols
        head.setSortIndicatorShown(on)
        if on:
            head.setSortIndicator(self.cols.index(sort[0]), Qt.DescendingOrder if sort[1] else Qt.AscendingOrder)

    def sort_by(self, i):
        """A click on a header: by that column, again = the other way."""
        if self.packs_tab() or not 0 <= i < len(self.cols):
            return
        kind, col = self.kind.currentData() or "", self.cols[i]
        old = self.sort.get(kind)
        self.sort[kind] = (col, not old[1] if old and old[0] == col else False)
        self._show()

    def row_clicked(self, row, _col=0):
        """A click on a group header folds it or opens it."""
        groups = getattr(self, "groups", ())
        if not 0 <= row < len(groups) or groups[row] is None or self.packs_tab():
            return
        self.folded ^= {groups[row][0]}
        self._show()

    def _packs(self, tr, s):
        """Sections by pack kind: a title row, then the packs (id, name, entries and price, source, layer); the
        search and the packs tab filters (package 46: module) work here too."""
        if self.field_kind != ui_data.PACKS:
            self._field_filters(tr, s, ui_data.catalog_index(s, ui_data.ALL, ui_data.PACKS))
        ix = self._index(s, ui_data.PACKS)
        self._field_filters(tr, s, ix)
        ix = self._index(s, ui_data.PACKS)
        packs = sorted(ix["rows"], key=lambda r: (str(r.entry.get("pack_kind", "")), r.name, r.id))
        rows, texts, kind = [], [], None
        differ = len({r.source for r in packs}) > 1
        cols = ["name", "entries"] + (["source"] if differ else [])
        for r in packs:
            pk = str(r.entry.get("pack_kind", ""))
            if pk != kind:
                kind = pk
                rows.append(None)
                texts.append([tr("tabs_page.catalogs.pack_kind." + pk)] + [""] * (len(cols) - 1))
            n, price = ui_data.pack_info(s, r.id)
            rows.append(r)
            texts.append([r.name, tr("tabs_page.catalogs.pack_entries", n=n, price=price)]
                         + ([self.labels.get(r.source, r.source)] if differ else []))
        self.summary.setText(tr("tabs_page.catalogs.pack_summary", n=len(packs)))
        self.groups = []
        self._columns(tr, cols)
        self.fill(rows, texts)
        self.others.hide()
        if s.editor_mode:
            for i, r in enumerate(rows):
                if r is not None:
                    self.table.item(i, 0).setToolTip(r.id)
