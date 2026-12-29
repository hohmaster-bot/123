"""The window of the feats (queue task 60 A1; the drawing ux_feats.html): at the left the search, all / taken, a way to put a hero together and
the branches with their counts, in the middle the tree, at the right the card with ONE main button that says the price. Every feat is
always seen; a need never forbids, it only makes the price higher (wp/app/feat_rows.py). The former list stays in the catalog."""
from PySide6.QtCore import QRect, Qt, QTimer, QUrl
from PySide6.QtGui import QColor, QDesktopServices
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLineEdit, QScrollArea, QStyle, QStyledItemDelegate, QStyleOptionViewItem, QTableWidget, QVBoxLayout, QWidget

from wp.app import feat_rows as fr
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_parts as np
from wp.ui import tab_logic as tl
from wp.ui.ns_catalog import nk_item
from wp.ui.ns_side import SideCard

LEFT_W, SIDE_W, NAME_W, PRICE_W, ROW = 206, 310, 236, 56, 27     # px at 100 %
NAME, NEEDS, PRICE = range(3)
EVERY, TAKEN = "every", "taken"
MARKS = {True: "\u2713", False: "\u2013", None: "?"}
HOOK, DATA = "\u2514 ", Qt.UserRole


class Needs(QStyledItemDelegate):
    """"Str 13 . BAB 4": each need in its own colour; what does not fit is cut with dots, the whole stands in the card and the hover."""

    def paint(self, painter, option, index):
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        opt.text = ""
        opt.widget.style().drawControl(QStyle.CE_ItemViewItem, opt, painter, opt.widget)
        x, right = option.rect.left() + lk.size(4), option.rect.right() - lk.size(4)
        metrics = opt.fontMetrics
        painter.save()
        painter.setFont(opt.font)
        chosen = lk.ink("on_text") if opt.state & QStyle.State_Selected else None
        for text, color in index.data(DATA) or ():
            room = right - x
            if room <= 0:
                break
            painter.setPen(chosen or color)
            painter.drawText(QRect(x, option.rect.top(), room, option.rect.height()), Qt.AlignLeft | Qt.AlignVCenter, metrics.elidedText(text, Qt.ElideRight, room))
            x += metrics.horizontalAdvance(text)
        painter.restore()


class FeatsPage(QWidget):
    expand_button = None

    def __init__(self, block):
        super().__init__()
        self.block, self.session, self._tr = block, None, None
        self.branch, self.which, self.way, self.kept, self.said, self.own = fr.ALL, EVERY, "", "", "", {}
        self.table_rows, self.lines, self.branch_buttons = {}, [], {}
        body = self.body = QHBoxLayout(self)
        body.setContentsMargins(0, 0, 0, 0)
        self.left = QWidget()
        self.left.setObjectName("list_inner")
        col = self.left_lay = QVBoxLayout(self.left)
        col.setContentsMargins(0, 0, 0, 0)
        self.find = QLineEdit()
        self.find.setProperty("ns", "field")
        self.find.textChanged.connect(lambda _t: self.again())
        self.strip = np.Strip(self.choose_which)
        self.way_button = nk.Button("", "b", look=lk.OPEN)
        nk.paint(self.way_button, "left", True)
        self.way_button.clicked.connect(lambda _=False: self.ask_way())
        inner = QFrame()
        inner.setProperty("look", lk.PICK)
        self.branch_lay = QVBoxLayout(inner)
        self.branch_lay.setContentsMargins(2, 2, 2, 2)
        self.branch_lay.setSpacing(0)
        holder = QWidget()
        holder.setObjectName("list_inner")
        hold = QVBoxLayout(holder)
        hold.setContentsMargins(0, 0, 0, 0)
        hold.addWidget(inner)
        hold.addStretch(1)
        area = QScrollArea()
        area.setObjectName("list_area")
        area.setWidgetResizable(True)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        area.setWidget(holder)
        self.points = nk.label("", "word")
        for w in (self.find, self.strip, self.way_button):
            col.addWidget(w)
        col.addWidget(area, 1)
        col.addWidget(self.points)
        t = self.table = QTableWidget(0, PRICE + 1)
        t.verticalHeader().setVisible(False)
        t.horizontalHeader().setVisible(False)
        t.setShowGrid(False)
        t.setWordWrap(False)
        t.setSelectionBehavior(QTableWidget.SelectRows)
        t.setSelectionMode(QTableWidget.SingleSelection)
        t.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        t.setItemDelegateForColumn(NEEDS, Needs(t))
        t.itemSelectionChanged.connect(self.picked)
        self.side = SideCard()
        body.addWidget(self.left)
        body.addWidget(t, 1)
        body.addWidget(self.side)

    # ------------------------------------------------------------ the frame
    def retranslate(self, tr):
        self._tr = tr
        self.show_data()

    def refresh(self, session):
        self.session = session
        self.show_data()

    def run(self, command, **params):
        return self.block.run(command, **params)

    def again(self):
        self.said = ""
        self.show_data()
        self.table.scrollToTop()

    def choose_which(self, which):
        self.which = which
        self.again()

    def choose_branch(self, branch):
        self.branch, self.way = branch, ""
        self.again()

    def choose_way(self, name):
        self.way, self.branch, self.kept = name, fr.ALL, ""
        self.again()

    def ask_way(self):
        tr = self._tr
        return nc.actions(self.block.win, self.way_button, tr("ns.feats.way"), [("none", tr("ns.feats.no_way"), lambda: self.choose_way(""))] + [
            (n, n, lambda n=n: self.choose_way(n)) for n in fr.ways()])

    # ------------------------------------------------------------ show
    def show_data(self):
        tr, s = self._tr, self.session
        if tr is None or s is None or s.character is None:
            return
        scale = lk.INK["scale"]
        self.table_rows = fr.rows(s, tr)
        self.body.setSpacing(nk.px(scale, "col_gap"))
        self.left_lay.setSpacing(nk.px(scale, "between_y"))
        self.left.setFixedWidth(round(LEFT_W * scale))
        self.side.setFixedWidth(round(SIDE_W * scale))
        self.find.setPlaceholderText(tr("ns.feats.find"))
        self.strip.put([(EVERY, tr("ns.feats.every")), (TAKEN, tr("ns.feats.taken"))], self.which)
        self.strip.set_scale(scale)
        self.way_button.setText(tr("ns.feats.way_now", name=self.way) if self.way else tr("ns.feats.way"))
        nk.paint(self.way_button, "shown", bool(self.way) or None)
        self.points.setText(tr("ns.feats.points", n=s.character.training))
        self._branches(tr)
        self._list(tr, s, scale)
        self._card()

    def branch_name(self, branch):
        return self._tr("ns.feats.all") if branch == fr.ALL else self._tr("ns.feats.other") if branch == fr.OTHER else branch

    def _branches(self, tr):
        found = ((fr.ALL, len(self.table_rows)),) + fr.branches(self.table_rows)
        if [b for b, _n in found] != list(self.branch_buttons):
            cp.drop_focus(self.left)
            nk.clear(self.branch_lay)
            self.branch_buttons = {}
            for branch, _n in found:
                b = self.branch_buttons[branch] = nk.Button("", "b", look=lk.PICK)
                b.setCheckable(True)
                nk.paint(b, "left", True)
                b.clicked.connect(lambda _=False, x=branch: self.choose_branch(x))
                self.branch_lay.addWidget(b)
        for branch, n in found:
            b = self.branch_buttons[branch]
            b.setText(self.branch_name(branch))
            b.tail = str(n)
            b.setChecked(branch == self.branch and not self.way)
            b.update()

    def shown(self):
        """[(title, ((Row, indent), ...)), ...]: a way in its own order, else the branches as trees; the search keeps the rows flat."""
        text = self.find.text().strip()
        fits = lambda r: (self.which == EVERY or r.have) and (not text or tl.name_found(r.name, text) or tl.name_found(self.english(r.fid), text))      # noqa: E731
        if self.way:
            w = fr.way(self.way)
            groups = [(self.way, tuple((self.table_rows[i], 0) for i in w["feats"] if i in self.table_rows))]
        else:
            groups = [(self.branch_name(b), fr.tree(self.table_rows, b)) for b, _n in fr.branches(self.table_rows) if self.branch in (fr.ALL, b)]
        flat = bool(text) or self.which == TAKEN
        return [(title, tuple((r, 0 if flat else d) for r, d in rows if fits(r))) for title, rows in groups]

    def english(self, fid):
        e = self.entries().get(fid) or {}
        return str(e.get("name_en") or "")

    def entries(self):
        return fr.entries(self.session)

    def _list(self, tr, s, scale):
        t, at = self.table, self.table.verticalScrollBar().value()
        groups = [(title, rows) for title, rows in self.shown() if rows]
        self.lines = [x for title, rows in groups for x in [title] + list(rows)]
        good, warn, muted = cp.good_color(s, self.block.win), cp.warning_color(s, self.block.win), lk.ink("muted")
        tones = {True: QColor(good), False: QColor(warn), None: muted}
        t.blockSignals(True)
        t.setUpdatesEnabled(False)
        t.clearSpans()
        t.clearContents()
        t.setRowCount(len(self.lines) or 1)
        head = t.horizontalHeader()
        head.setMinimumSectionSize(1)
        for c, wide in ((NAME, NAME_W), (PRICE, PRICE_W)):
            head.setSectionResizeMode(c, head.ResizeMode.Fixed)
            head.resizeSection(c, round(wide * scale))
        head.setSectionResizeMode(NEEDS, head.ResizeMode.Stretch)
        for i, x in enumerate(self.lines):
            t.setRowHeight(i, round(ROW * scale))
            if isinstance(x, str):
                it = nk_item(x, False)
                it.setFlags(Qt.ItemIsEnabled)
                f = it.font()
                f.setBold(True)
                it.setFont(f)
                t.setItem(i, NAME, it)
                t.setSpan(i, NAME, 1, PRICE + 1)
                continue
            r, depth = x
            name = nk_item("    " * depth + (HOOK if depth else "") + r.name, False)
            name.setToolTip(r.name)
            t.setItem(i, NAME, name)
            cell = nk_item("", False)
            parts = [(text, tones[met]) for text, met in r.needs]
            cell.setData(DATA, [y for n, p in enumerate(parts) for y in ([(nk.DOT, muted)] if n else []) + [p]])
            cell.setToolTip(nk.DOT.join(text for text, _met in r.needs))
            t.setItem(i, NEEDS, cell)
            price = nk_item(tr("ns.feats.have") if r.have and not r.again else str(r.price), True)
            if r.have:
                price.setForeground(tones[True])
                name.setForeground(tones[True])
            t.setItem(i, PRICE, price)
        if not self.lines:
            t.setItem(0, NAME, nk_item(tr("ns.things.none"), False))
            t.setSpan(0, NAME, 1, PRICE + 1)
        here = next((i for i, x in enumerate(self.lines) if not isinstance(x, str) and x[0].fid == self.kept), None)
        if here is None:
            here = next((i for i, x in enumerate(self.lines) if not isinstance(x, str)), None)
            self.kept = self.lines[here][0].fid if here is not None else ""
        t.selectRow(here) if here is not None else t.setCurrentCell(-1, -1)
        t.setUpdatesEnabled(True)
        t.blockSignals(False)
        t.verticalScrollBar().setValue(at)

    def picked(self):
        i = self.table.currentRow()
        x = self.lines[i] if 0 <= i < len(self.lines) else ""
        if not isinstance(x, str) and x[0].fid != self.kept:
            self.kept, self.said = x[0].fid, ""
            self._card()

    def select(self, fid):
        """The feat of this id is chosen and seen."""
        at = next((i for i, x in enumerate(self.lines) if not isinstance(x, str) and x[0].fid == fid), None)
        if at is not None:
            self.table.selectRow(at)
            self.table.scrollToItem(self.table.item(at, NAME))
        return at is not None

    # ------------------------------------------------------------ the card
    def _card(self):
        row = self.table_rows.get(self.kept)
        self.side.show_card(self.block.win, None if row is None else lambda card: self.fill_card(card, row))

    def fill_card(self, card, row):
        tr, e = self._tr, self.entries().get(row.fid) or {}
        own = self.own.get(row.fid)
        cost, done = row.price if own is None else own, bool(row.have) and not row.again
        card.head(row.name, tr("ns.feats.have") if done else str(cost))
        card.note(nk.DOT.join(x for x in (str(e.get("name_en") or ""), self.branch_name(row.branch)) if x))
        if self.way:
            card.note(str(fr.way(self.way)["why"]))
        card.note(tr("ns.feats.gives"))
        card.note(str(e.get("desc") or ""), "line")
        if row.needs:
            card.note(tr("ns.feats.needs"))
            for text, met in row.needs:
                nk.paint(card.note("%s %s" % (MARKS[met], text), "line"), "tone", {True: "good", False: "warn"}.get(met, ""))
            if any(met is None for _t, met in row.needs):
                card.note(tr("ns.feats.unknown"))
        opens = fr.opens(self.table_rows, row.fid)
        if opens:
            card.note(tr("ns.feats.opens"))
            card.note(", ".join(opens), "line")
        why = None if done else fr.refusal(self.session, row.fid, own)
        reason = i18n.text_for(why, self.block.win.lang()) if why is not None else ""
        if self.said or reason:
            card.low.addWidget(self._line(self.said or reason, "good" if self.said else "warn"))
        card.button("main", tr("ns.feats.have") if done else tr("ns.feats.again" if row.have else "ns.feats.take", n=cost), lambda: self.buy(row, own), kind=cp.PRIMARY,
                    enabled=not done and why is None, tip=reason)
        made = [] if done else [("own", tr("ns.feats.own"), lambda: self.ask_own(row))]
        if fr.url(row.fid):
            made.append(("link", tr("ns.feats.original"), lambda: QDesktopServices.openUrl(QUrl(fr.url(row.fid))), {"tip": fr.url(row.fid)}))
        if made:
            card.line(*made)

    @staticmethod
    def _line(text, tone):
        w = nk.paint(nk.label(text, "line"), "tone", tone)
        w.setWordWrap(True)
        return w

    def ask_own(self, row):
        """The price of the GM: typed by hand; the price of the program again = the hand is taken off."""
        n = self.block.win.ask_int(row.name, self._tr("ns.feats.own_ask", n=row.price), self.own.get(row.fid, row.price))
        if n is None:
            return None
        self.own.pop(row.fid, None)
        if int(n) != row.price:
            self.own[row.fid] = int(n)
        self.said = ""
        self._card()
        return n

    def buy(self, row, own=None):
        r = self.run("catalog_buy", **fr.take(self.session, row.fid, own))
        if r.ok:
            new = self.session.character.feats[-1]
            if new.choice_kind and self.block.win is not None:          # queue task 65: the group, the kind of the shield
                from wp.ui.dialogs import open_choices
                open_choices(self.block.win, new.fid)
            self.own.pop(row.fid, None)
            self.said = self._tr("ns.feats.done", name=row.name)
            self.show_data()
        return r

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(0, self, self.find.setFocus)


def open_tree(win, fid=""):
    from wp.ui.page_window import open_page
    w = open_page(win, "feats")
    if fid:
        w.page.select(fid)
    return w
