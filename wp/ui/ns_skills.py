"""The tab "Skills" of the new main screen (package 94B, ux4 V3, ux7): "Mine / Knowledge / All", the six rows of the characteristics, two
columns of buttons: a press throws, the right button = the card with a rank more. The frame of a button says the rank of its skill.
"Unfold" = the former table over the whole window (its rank, its form and its "remove" stay there)."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QScrollArea, QVBoxLayout, QWidget

from wp.app import roll_read as rr
from wp.app import roll_text as rt
from wp.app import skill_rows as sr
from wp.i18n import numbers as num
from wp.ui import components as cp
from wp.ui import hero_memory as hm
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_parts as np
from wp.ui import ns_wide as nw
from wp.ui import quick_drag
from wp.ui import roll_copy as rc
from wp.ui import tab_logic as tl
from wp.ui.sources_dialog import open_sources
from wp.ui.tab_pages import EDIT, REMOVE
from wp.ui.tab_pages2 import SkillsPage

VIEWS = MINE, KNOWLEDGE, ALL = "mine", "knowledge", "all"
MEMORY = "screen_skills"
TIGHT_ROW, TIGHT_GAP = 23, 2           # px at 100 %: more rows than fit
GAP = 4
ANY = 16777215                         # px: no limit (Qt)


class NewSkills(SkillsPage):
    def __init__(self, block):
        super().__init__(block)
        self.view, self.open, self.buttons_of, self.finding = QWidget(), set(), {}, ""
        self.view.setObjectName("list_inner")
        self.col = QVBoxLayout(self.view)
        self.col.setContentsMargins(0, 0, 0, 0)
        self.switch = np.Strip(self.pick, "small")
        self.find = QLineEdit()
        self.find.setProperty("ns", "field")
        self.find.textChanged.connect(self.look_for)
        self.find.hide()
        self.stat_title, self.mine_title = nk.label("", "title"), nk.label("", "title")
        self.stat_grid = nk.Grid(2)
        self.inner = QWidget()
        self.inner.setObjectName("list_inner")
        self.lines = QVBoxLayout(self.inner)
        self.lines.setContentsMargins(0, 0, 0, 0)
        self.area = QScrollArea()
        self.area.setObjectName("list_area")
        self.area.setWidgetResizable(True)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.area.setWidget(self.inner)
        self.low = QHBoxLayout()
        self.find_button, self.wide_button = nk.Button("", "b", look=lk.OPEN), nk.Button("", "b", look=lk.OPEN)
        for b in (self.find_button, self.wide_button):
            b.sign = lk.RIGHT
            self.low.addWidget(b, 1)
        self.find_button.clicked.connect(lambda _=False: self.open_find())
        self.wide_button.clicked.connect(lambda _=False: self.toggle_expand())
        for w in (self.switch, self.find, self.stat_title, self.stat_grid, self.mine_title):
            self.col.addWidget(w)
        self.col.addWidget(self.area, 1)
        self.col.addLayout(self.low)
        if self.expand_button is not None:                 # the way back stands at the corner of the unfolded tab (ns_wide.py)
            self.expand_button.hide()
        self.former = [self.summary, self.table, self.empty] + list(self.buttons.values()) + list(self.rule_buttons)
        self.beside = QHBoxLayout()                # package 101, B8: unfolded = the table with the ranks as wide as its words, the buttons beside it
        at = self.layout().indexOf(self.table)
        self.layout().removeWidget(self.table)
        self.beside.addWidget(self.table, 1)
        self.beside.addWidget(self.view, 1)
        self.layout().insertLayout(at, self.beside, 1)
        self.sync_expand()

    # ------------------------------------------------------------ which of the two is seen
    def sync_expand(self):
        super().sync_expand()
        if not hasattr(self, "former"):
            return
        whole = self.expanded()
        for w in self.former:
            if w is not None and w is not self.empty:
                w.setVisible(whole and w.property("away") is not True)
        if whole:                                  # package 101, A4: "Edit" and "Remove" only in the editor mode, they did nothing in the play
            tl.editor_buttons(self, (REMOVE, EDIT), EDIT)
        self.empty.setVisible(whole and bool(self.empty.text()) and not self.rows)
        self.table.setMaximumWidth(round(nw.MOST * self.scale()))
        self.view.setMaximumWidth(round(nw.MOST * self.scale()) if whole else ANY)
        self.beside.setSpacing(2 * nk.px(self.scale(), "col_gap"))
        self.beside.setAlignment(Qt.AlignLeft if whole else Qt.Alignment())
        self.wide_button.setVisible(not whole)

    def scale(self):
        return lk.INK["scale"]

    def name_of(self, sid):
        return tl.skill_name(self._tr, sid)

    def view_now(self):
        return hm.get(self.session, MEMORY, MINE)

    def pick(self, key):
        hm.put(self.block.win, MEMORY, key)
        self._fill()

    def open_find(self):
        on = self.find.isHidden()
        self.find.setVisible(on)
        nk.paint(self.find_button, "shown", on or None)
        self.find.clear()
        if on:
            self.find.setFocus()

    def look_for(self, text):
        self.finding = text.strip().lower()
        self._fill()

    # ------------------------------------------------------------ the content
    def _show(self):
        super()._show()
        if hasattr(self, "former") and self._tr is not None and self.session is not None and self.session.character is not None:
            self._fill()
            self.sync_expand()

    def _fill(self):
        tr, s, scale = self._tr, self.session, self.scale()
        gap = max(1, round(GAP * scale))
        self.col.setSpacing(nk.px(scale, "between_y"))
        self.low.setSpacing(nk.px(scale, "between_x"))
        now = self.view_now()
        self.switch.put([(k, tr("ns.skills." + k)) for k in VIEWS], now)
        self.switch.set_scale(scale)
        self.find.setPlaceholderText(tr("ns.find"))
        self.find_button.setText(tr("ns.find"))
        self.wide_button.setText(tr("tabs_page.expand"))
        cp.drop_focus(self.view) if self.find.isHidden() else None
        self.buttons_of = {}
        six = now != KNOWLEDGE and not self.finding
        self.stat_title.setVisible(six)
        self.stat_grid.setVisible(six)
        self.stat_grid.clear()
        if six:
            self.stat_title.setText(tr("ns.skills.by_stat"))
            self._place(self.stat_grid, [self._stat(a, n) for a, n in sr.stats(s)], nk.px(scale, "button"), gap)
        nk.clear(self.lines)
        self.lines.setSpacing(nk.px(scale, "between_y"))
        rows, rest, title = sr.every(s, self.name_of), None, ""
        if self.finding:
            rows = [r for r in rows if self.finding in r.name.lower()]
            title = tr("ns.skills.found", n=len(rows))
        elif now == MINE:
            rows, rest = sr.mine(s, self.name_of)
            title = tr("ns.skills.mine_n", n=len(rows))
        elif now == KNOWLEDGE:
            rows = sorted((r for r in rows if r.part == sr.KNOWLEDGE), key=lambda r: (not (r.ranks or r.tier != "normal"), r.name.lower()))
            title = ""
        self.mine_title.setText(title)
        self.mine_title.setVisible(bool(title))
        if now == ALL and not self.finding:
            self._list([self._skill(r) for r in rows if r.part == sr.PLAIN])
            for part in (sr.KNOWLEDGE, sr.CRAFT):
                self._folded(part, [r for r in rows if r.part == part])
        else:
            made = [self._skill(r, bare=now == KNOWLEDGE and not self.finding) for r in rows]
            if rest is not None:                       # after the knowledge, before the crafts
                at = len([r for r in rows if r.part != sr.CRAFT])
                made.insert(at, self._rest(rest[1]))
            self._list(made)
            if not made:
                self.lines.addWidget(nk.label(tr("ns.skills.none"), "word"))
        lost, n = sr.armor(s, self.name_of)
        if lost and now == MINE and not self.finding:
            b = nk.Button(tr("ns.skills.armor", n=num.signed(lost), count=n), "plain", look=lk.OPEN)
            b.sign = ""
            nk.paint(b, "quiet", True)
            nk.paint(b, "left", True)
            b.clicked.connect(lambda _=False: self.pick(ALL))
            self.lines.addWidget(b)
        self.lines.addStretch(1)

    def _place(self, grid, made, high, gap):
        """Two equal columns, filled downwards."""
        grid.set_scale(self.scale())
        grid.lay.setVerticalSpacing(gap)
        rows = -(-len(made) // 2)
        for i, b in enumerate(made):
            grid.lay.addWidget(b, i % rows, i // rows)
            grid.things.append(b)
            b.setFixedHeight(high)
            b.show()

    def _list(self, made):
        """Rows of 26 with a gap of 4; more than fit: 23 and 2; then the list scrolls."""
        if not made:
            return
        scale, grid = self.scale(), nk.Grid(2)
        rows, room = -(-len(made) // 2), self.area.viewport().height()
        fits = rows * (nk.px(scale, "button") + max(1, round(GAP * scale))) <= room or room < nk.px(scale, "button") * 3
        for b in made:
            nk.paint(b, "tight", None if fits else True)
        self._place(grid, made, nk.px(scale, "button") if fits else round(TIGHT_ROW * scale), max(1, round((GAP if fits else TIGHT_GAP) * scale)))
        self.lines.addWidget(grid)

    def _folded(self, part, rows):
        head = nk.Button(self._tr("ns.skills.part." + part), "b", look=lk.OPEN)
        head.sign = lk.DOWN
        nk.paint(head, "left", True)
        nk.paint(head, "shown", part in self.open or None)
        head.clicked.connect(lambda _=False: (self.open.symmetric_difference_update({part}), self._fill()))
        self.lines.addWidget(head)
        self.buttons_of["part:" + part] = head
        if part in self.open:
            self._list([self._skill(r, bare=True) for r in rows])

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._tr is not None and self.session is not None and self.session.character is not None and event.oldSize().height() != event.size().height():
            self._fill()

    # ------------------------------------------------------------ the buttons
    def _button(self, key, name, number):
        b = self.buttons_of[key] = nk.Button(name, "b")
        nk.paint(b, "left", True)
        kept = ("ability:" + key[len("stat:"):] if key.startswith("stat:") else "skill:" + key,)
        b.tail, b.tail_strong = rr.tail(self.session, kept, num.signed(number) if number else "+0"), True       # package 95R: the throw of this round
        return b

    def _stat(self, a, number):
        tr, win = self._tr, self.block.win
        name = tr("stat." + a)
        b = self._button("stat:" + a, name, number)
        b.setToolTip(tr("ns.skills.stat_tip", name=name, total=num.signed(number) if number else "+0"))
        b.clicked.connect(lambda _=False: rc.put(win, rt.plain_check(tr("ns.skills.check", name=name), number, "", rc.fmt(self.session), ((tr("stat_short." + a), number),)), rc.short(tr("ns.skills.check", name=name), number), rr.Press(key=("ability:" + a,), name=name)))
        b.asked.connect(lambda: open_sources(win, "ability:" + a, b))
        return b

    def _skill(self, r, bare=False):
        tr, win = self._tr, self.block.win
        b = self._button(r.sid, sr.shown(self.name_of(r.sid), True) if bare else r.name, r.number)
        b.rank = sr.rank(r.tier)
        word = tr("tier.specialized.full") if r.tier == "specialized" else tr("tier." + r.tier)
        b.setToolTip("\n".join(x for x in (r.name, word, self.sources_tip(tr, self.session, r.sid) if r.there else tr("ns.skills.untrained")) if x))
        b.setAccessibleName("%s %s, %s" % (r.name, b.tail, word))
        if r.there:
            b.clicked.connect(lambda _=False: rc.copy_check(win, "skill:" + r.sid, r.name))
            b.asked.connect(lambda: self.card(r, b))
            quick_drag.source(win, b, lambda _pos: quick_drag.cells(win, "skill", r.sid))
        else:
            b.clicked.connect(lambda _=False: rc.put(win, rt.plain_check(r.name, r.number, "", rc.fmt(self.session)), rc.short(r.name, r.number), rr.Press(key=("skill:" + r.sid,), name=r.name)))
            b.asked.connect(lambda: self.untrained_card(r, b))
        return b

    def card(self, r, at):
        """The card of the number with "+1 rank" (ns_number.py)."""
        return open_sources(self.block.win, "skill:" + r.sid, at)

    def untrained_card(self, r, at):
        """A skill that is not on the sheet: its number and the way to learn it (the catalog)."""
        win, tr = self.block.win, self._tr
        from wp.ui.page_window import open_page
        return nc.actions(win, at, r.name, (("learn", tr("ns.skills.learn"), lambda: open_page(win, "catalogs")),), tr("ns.skills.untrained"))

    def _rest(self, gives):
        b = nk.Button(self._tr("ns.skills.rest") + (" " + num.signed(gives) if gives else ""), "b", look=lk.OPEN)
        b.sign = lk.RIGHT
        nk.paint(b, "left", True)
        b.clicked.connect(lambda _=False: self.pick(KNOWLEDGE))
        self.buttons_of["rest"] = b
        return b
