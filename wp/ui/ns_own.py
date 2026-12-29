"""The page "Mine" (package 99, ergo/ux3_prompt.txt stage 2, the skeleton of the feat tree): at the left the search, all / the hero has /
from friends and the kinds with their counts, in the middle the list with the words of what each gives, at the right the card. It works
in the play too: these entries are the player's own. The model: wp/app/own_things.py."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QScrollArea, QTableWidget, QVBoxLayout, QWidget

from wp.app import catalog_files as cf
from wp.app import create as cr
from wp.app import own_things as ot
from wp.app import sharing
from wp.ui import components as cp
from wp.ui import create_dialog as cd
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_parts as np
from wp.ui import share_ui
from wp.ui import tab_logic as tl
from wp.ui.ns_catalog import nk_item
from wp.ui.ns_side import SideCard

LEFT_W, SIDE_W, NAME_W, HAVE_W, ROW = 244, 310, 220, 96, 27     # px at 100 %
NAME, SAYS, HAVE = range(3)
PAGE = "own"


class OwnPage(QWidget):
    expand_button = None

    def __init__(self, block):
        super().__init__()
        self.block, self.session, self._tr = block, None, None
        self.which, self.group, self.kept, self.rows, self.lines, self.kinds = ot.ALL, "", None, (), [], {}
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
        inner = QWidget()
        inner.setObjectName("list_inner")
        self.kind_lay = QVBoxLayout(inner)
        self.kind_lay.setContentsMargins(0, 0, 0, 0)
        area = QScrollArea()
        area.setObjectName("list_area")
        area.setWidgetResizable(True)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        area.setWidget(inner)
        self.paste_button, self.make_button = nk.Button("", "b"), nk.Button("", "b", "primary")
        self.paste_button.clicked.connect(lambda _=False: self.paste())
        self.make_button.clicked.connect(lambda _=False: self.make())
        for w in (self.find, self.strip):
            col.addWidget(w)
        col.addWidget(area, 1)
        for w in (self.paste_button, self.make_button):
            col.addWidget(w)
        t = self.table = QTableWidget(0, HAVE + 1)
        t.verticalHeader().setVisible(False)
        t.horizontalHeader().setVisible(False)
        t.setShowGrid(False)
        t.setWordWrap(False)
        t.setSelectionBehavior(QTableWidget.SelectRows)
        t.setSelectionMode(QTableWidget.SingleSelection)
        t.setEditTriggers(QTableWidget.NoEditTriggers)
        t.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        t.itemSelectionChanged.connect(self.picked)
        t.itemDoubleClicked.connect(lambda _it: self.edit())
        self.side = SideCard()
        body.addWidget(self.left)
        body.addWidget(t, 1)
        body.addWidget(self.side)

    @property
    def win(self):
        return self.block.win

    # ------------------------------------------------------------ the frame
    def retranslate(self, tr):
        self._tr = tr
        self.show_data()

    def refresh(self, session):
        self.session = session
        self.show_data()

    def again(self):
        self.show_data()
        self.table.scrollToTop()

    def choose_which(self, which):
        self.which = which
        self.again()

    def choose_kind(self, group):
        self.group = group
        self.again()

    # ------------------------------------------------------------ show
    def show_data(self):
        tr, s = self._tr, self.session
        if tr is None or s is None:
            return
        scale = lk.INK["scale"]
        self.rows = ot.rows(s, tr)
        self.body.setSpacing(nk.px(scale, "col_gap"))
        self.left_lay.setSpacing(nk.px(scale, "between_y"))
        self.left.setFixedWidth(round(LEFT_W * scale))
        self.side.setFixedWidth(round(SIDE_W * scale))
        self.find.setPlaceholderText(tr("own.find"))
        self.strip.put([(w, tr("own.which." + w)) for w in (ot.ALL, ot.HERO, ot.FRIENDS)], self.which)
        self.strip.set_scale(scale)
        self.paste_button.setText(tr("own.paste"))
        self.make_button.setText(tr("own.make"))
        self._kinds(tr)
        self._list(tr, scale)
        self._card()

    def _kinds(self, tr):
        """Every kind that has something, with its count; "all" first."""
        count = {g: sum(r.group == g for r in self.rows) for g in ot.GROUPS}
        found = [("", len(self.rows))] + [(g, n) for g, n in count.items() if n]
        if self.group and not count.get(self.group):
            self.group = ""
        if [g for g, _n in found] != list(self.kinds):
            cp.drop_focus(self.left)
            nk.clear(self.kind_lay)
            self.kinds = {}
            for g, _n in found:
                b = self.kinds[g] = nk.Button("", "b", look=lk.PICK)
                b.setCheckable(True)
                nk.paint(b, "left", True)
                b.clicked.connect(lambda _=False, x=g: self.choose_kind(x))
                self.kind_lay.addWidget(b)
            self.kind_lay.addStretch(1)
        for g, n in found:
            b = self.kinds[g]
            b.setText(tr("own.group." + (g or "all")))
            b.tail = str(n)
            b.setChecked(g == self.group)
            b.update()

    def shown(self):
        text = self.find.text().strip()
        ok = {ot.ALL: lambda r: True, ot.HERO: lambda r: r.on_hero, ot.FRIENDS: lambda r: r.friend}[self.which]
        return [r for r in self.rows if ok(r) and self.group in ("", r.group) and (
            not text or tl.name_found(r.name, text) or text.casefold() in r.says.casefold())]

    def _list(self, tr, scale):
        t, self.lines, last = self.table, [], None
        for r in self.shown():
            if r.group != last:
                last = r.group
                self.lines.append(tr("own.group." + r.group))
            self.lines.append(r)
        t.blockSignals(True)
        t.clearSpans()
        t.clearContents()
        t.setRowCount(len(self.lines) or 1)
        head = t.horizontalHeader()
        head.setMinimumSectionSize(1)
        for c, wide in ((NAME, NAME_W), (HAVE, HAVE_W)):
            head.setSectionResizeMode(c, head.ResizeMode.Fixed)
            head.resizeSection(c, round(wide * scale))
        head.setSectionResizeMode(SAYS, head.ResizeMode.Stretch)
        for i, x in enumerate(self.lines):
            t.setRowHeight(i, round(ROW * scale))
            if isinstance(x, str):
                it = nk_item(x, False)
                it.setFlags(Qt.ItemIsEnabled)
                f = it.font()
                f.setBold(True)
                it.setFont(f)
                t.setItem(i, NAME, it)
                t.setSpan(i, NAME, 1, HAVE + 1)
                continue
            for c, text in ((NAME, x.name), (SAYS, x.says), (HAVE, tr("own.stale") if x.stale else tr("own.here") if x.on_hero else "")):
                it = nk_item(text, c == HAVE)
                it.setToolTip(text)
                t.setItem(i, c, it)
        if not self.lines:
            t.setItem(0, NAME, nk_item(tr("own.none" if not self.rows else "ns.things.none"), False))
            t.setSpan(0, NAME, 1, HAVE + 1)
        rows = [i for i, x in enumerate(self.lines) if not isinstance(x, str)]
        here = next((i for i in rows if (self.lines[i].kind, self.lines[i].id) == self.kept), rows[0] if rows else None)
        self.kept = (self.lines[here].kind, self.lines[here].id) if here is not None else None
        t.selectRow(here) if here is not None else t.setCurrentCell(-1, -1)
        t.blockSignals(False)

    def picked(self):
        i = self.table.currentRow()
        x = self.lines[i] if 0 <= i < len(self.lines) else ""
        if not isinstance(x, str) and (x.kind, x.id) != self.kept:
            self.kept = (x.kind, x.id)
            self._card()

    def select(self, kind, eid):
        at = next((i for i, x in enumerate(self.lines) if not isinstance(x, str) and (x.kind, x.id) == (kind, eid)), None)
        if at is not None:
            self.table.selectRow(at)
        return at is not None

    def row(self):
        return next((r for r in self.rows if (r.kind, r.id) == self.kept), None)

    # ------------------------------------------------------------ the card
    def _card(self):
        r = self.row()
        self.side.show_card(self.win, None if r is None else lambda card: self.fill_card(card, r))

    def fill_card(self, card, r):
        tr = self._tr
        card.head(r.name)
        card.note(nk.DOT.join(x for x in (tr("own.group." + r.group), tr("own.from_friend") if r.friend else tr("own.mine")) if x))
        card.note(tr("own.gives"))
        card.note(r.says or tr("own.nothing"), "line")
        card.note(tr("own.who"))
        card.note(tr("own.who_here" if r.on_hero else "own.who_not"), "line")
        if r.on_hero:
            card.note(tr("own.if_changed"))
            follows = r.kind in ot.ef.COLLECTION or r.kind == "weapon_groups"
            card.note(tr("own.if_stale" if r.stale else "own.if_follows" if follows else "own.if_apart"), "line")
        card.button("edit", tr("own.edit"), self.edit, kind=cp.PRIMARY)
        if r.stale:
            card.button("bring", tr("own.bring"), self.bring)
        elif not r.on_hero and self.session.character is not None and ot.takes(r.kind):
            card.button("take", tr("own.take"), self.take)
        card.line(("copy", tr("own.copy"), self.copy), ("file", tr("own.file"), self.save_file))
        if cr.view_of(r.kind, cr._entry(self.session, r.kind, r.id) or {}):
            card.button("same", tr("own.same"), self.same)

    # ------------------------------------------------------------ what the buttons do
    def edit(self):
        r = self.row()
        return cd.edit_own(self.win, r.kind, r.id, r.name) if r is not None else None

    def same(self):
        r = self.row()
        return cd.same_as(self.win, r.kind, r.id)

    def take(self):
        r = self.row()
        return self.block.step(cr.take(self.session, r.kind, r.id))

    def bring(self):
        r = self.row()
        return self.block.step(ot.bring(self.session, r.kind, r.id))

    def code(self):
        r = self.row()
        return cf.entry_code(self.session, r.kind, r.id)

    def copy(self):
        return share_ui.copy(self.win, self.code(), self.row().name)

    def save_file(self):
        tr = self._tr
        path = self.win.ask_path(tr("share.save_file"), save=True, kinds=share_ui.FILES)
        if path:
            self.win.message(tr("share.saved" if sharing.save_code(path, self.code()) else "share.not_saved", path=path))
        return path

    def paste(self):
        r = share_ui.paste(self.win, self.session, self.block.run)
        if r is not None and r.ok:
            self.kept, self.which, self.group = (r.info["kind"], r.info["id"]), ot.ALL, ""
            self.show_data()
        return r

    def make(self):
        kind = next((r.kind for r in self.rows if r.group == self.group), "") if self.group else ""
        return cd.open_chooser(self.win, kind)


def to_mine(win, what, oid):
    """"Into mine": an own ability ("ability") or a special attack of the sheet ("technique") as an entry of the own catalog, shown there."""
    from wp.app import to_mine as tm
    r = getattr(tm, what)(win.session, oid)
    if not r.ok:
        return win.refusal(r)
    return open_own(win, tm.KIND, r.info["id"])


def open_own(win, kind="", eid=""):
    from wp.ui.page_window import open_page
    w = open_page(win, PAGE)
    if eid:
        w.page.select(kind, eid)
    return w
