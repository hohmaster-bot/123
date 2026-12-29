"""The statuses block of the main window since package 72 (owner design pass 2026-12-17; UI/DESIGN_DECISIONS_2026-12-17.md,
RULES/buffs.md "Filters and colours"): coloured boxes, filtered by where a status comes from.

StatusesBlock: the filter row ("All", the source kinds that have statuses right now, "Own", "Basic"; in a small window
one button with a menu) and "+ Status" (status_add.StatusAddDialog); under it the boxes of the running statuses, then
one line "Switched off (n)" that opens the switched off ones (under "Basic" also the conditions of the catalog).
StatusBox: the picture (the status's own one, else the sign of its kind), the name, what is left, a cross that ends it
at once (undo brings it back). Short of room: the name alone. The colour = the source kind (tokens status_<kind>); the
hover tells everything in words. A click on the name opens the status window on that status; the right button has the
rest: favourite, where the numbers come from, the form, delete, the conditions ticked by hand.
Qt only: what is shown comes from wp/app/status_list.py, every change is a Session command (D25).
"""
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QCheckBox, QFrame, QHBoxLayout, QLabel, QMenu, QPushButton, QWidget, QWidgetAction

from wp.app import status_list as sl
from wp.ui import components as cp
from wp.ui import ns_card
from wp.ui import quick_drag
from wp.ui import run_action as act
from wp.ui import tab_logic as tlg
from wp.ui.flow_layout import FlowLayout
from wp.ui.layout_spec import SPEC
from wp.ui.resource_row import ClickLabel
from wp.ui.sources_dialog import open_sources
from wp.ui.status_blocks import FOLDED, OPEN, _clear, _Scroll, manual_conditions

ICON = 16                              # px at 100 %: the picture of a status
NAME_LEAST = 120                       # px at 100 %: a longer name may be shortened to the width of the block
AIR = 4                                # px inside a box
CROSS = "\u2715"
DOWN = " \u25be"
FILTERS_FOLD = "filters"               # the squeeze step of layout_spec.json that folds the filter row
BR = "<br>"


class StatusBox(QFrame):
    """One status. Parts: icon, name, info, on (the cross / "On"), conditions {text: check box}."""

    def __init__(self, block, it):
        super().__init__()
        self.block, self.it, self.full = block, it, True
        tr = block._tr
        self.setObjectName("status_box")
        self.setProperty("src", it.kind)
        self.setProperty("off", "false" if it.active else "true")
        row = QHBoxLayout(self)
        row.setContentsMargins(AIR, 0, 0, 0)
        row.setSpacing(AIR)
        self.icon = QLabel()
        self._picture()
        self.words = sl.title(tr, it)
        self.name = QPushButton(self.words)
        self.name.setObjectName("status_name")
        self.name.clicked.connect(self.switch if it.standing and not it.active else self.open)    # 87B: one click = on
        self.info = QLabel(sl.info(tr, it))
        self.info.setObjectName("status_info")
        for w in (self.icon, self.name, self.info):
            row.addWidget(w)
        self.on, self.conditions = None, {}
        for text in manual_conditions(block.session, it.key) if it.what == sl.STATUS else ():    # package 36
            box = QCheckBox(text)
            box.setChecked(text in block.session.character.manual_conditions)
            box.toggled.connect(lambda on, t=text: block.condition(t, on))
            self.conditions[text] = box
            row.addWidget(box)
        if it.what in (sl.STATUS, sl.ENTRY):
            self.on = QPushButton(CROSS if it.active else tr("statuses.on"))
            self.on.setObjectName("status_end" if it.active else "status_on")
            self.on.setToolTip(tr("statuses.end") if it.active else "")
            self.on.setAccessibleName("%s: %s" % (tr("statuses.end" if it.active else "statuses.on"), self.words))
            self.on.clicked.connect(self.switch)
            row.addWidget(self.on)
        tip = block.tip(it)
        self.setToolTip(tip)
        self.name.setToolTip(tip)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(lambda at: ns_card.popup(block.win, self, self.words, self.menu(), at))
        for w in (self, self.name) if block.win is not None else ():
            quick_drag.source(block.win, w, lambda _pos: self.quick_cells(), menu=False)
        self.set_full(True)

    def quick_cells(self):
        """Package 87B: what this row becomes in the quick panel."""
        return quick_drag.cells(self.block.win, "status", "sid:" + self.it.key) if self.it.what == sl.STATUS else []

    def _picture(self):
        path = sl.picture(self.block.session, self.it)
        pm = QPixmap(path) if path else None
        px = int(ICON * self.block.scale)
        self.own_picture = pm is not None and not pm.isNull()
        if self.own_picture:
            self.icon.setPixmap(pm.scaled(px, px, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            self.icon.setText(cp.mark("status_" + self.it.kind))

    def open(self):
        return self.block.open_item(self.it)

    def switch(self):
        return self.block.toggle(self.it.key)

    # ------------------------------------------------------------ the two looks
    def set_full(self, full, room=0):
        """full: picture + name + what is left + the cross; else the name alone (shortened to the room, if it must)."""
        self.full = full
        self.icon.setVisible(full)
        self.info.setVisible(full and bool(self.info.text()))
        for w in list(self.conditions.values()) + ([self.on] if self.on is not None else []):
            w.setVisible(full or w is self.on and not self.it.active)
        self.layout().setContentsMargins(AIR if full else 0, 0, 0, 0)
        self.name.setText(self.words)
        if room and self.layout().sizeHint().width() > room:
            extra = self.layout().sizeHint().width() - self.name.fontMetrics().horizontalAdvance(self.words)
            self.name.setText(self.name.fontMetrics().elidedText(self.words, Qt.ElideRight, max(1, room - extra)))
        self.updateGeometry()

    def stack_row(self, m):
        """Package 81: the numbers 1 ... 9 side by side as the first row of the menu, the present one lit; one click
        sets it and closes the menu. No digit keys (they belong to the quick panel)."""
        holder = QWidget(m)
        holder.setObjectName("stack_row")
        lay = QHBoxLayout(holder)
        lay.setContentsMargins(AIR, AIR, AIR, AIR)
        lay.setSpacing(SPEC["sizes"]["tab_gap"])
        side = max(SPEC["sizes"]["press"], int(SPEC["sizes"]["button"] * self.block.scale))
        numbers = sl.stack_numbers(self.it.data)
        now = max(numbers[0], self.it.data.stacks)
        m.stacks = []
        for n in numbers:
            b = QPushButton(str(n), holder)
            b.setObjectName("tab")
            b.setCheckable(True)
            b.setChecked(n == now)
            b.setFixedSize(side, side)
            b.setToolTip(self.block._tr("statuses.menu.stacks_tip", n=n))
            b.clicked.connect(lambda _=False, v=n, menu=m: self.set_stacks(menu, v))
            lay.addWidget(b)
            m.stacks.append(b)
        a = QWidgetAction(m)
        a.setDefaultWidget(holder)
        m.addAction(a)
        m.addSeparator()

    def set_stacks(self, menu, n):
        block, sid = self.block, self.it.key
        menu.close()
        return block.run("set_status_stacks", sid=sid, stacks=n)

    def ask_attacks(self):
        """Any whole number; 0 takes the status off."""
        block, st = self.block, self.it.data
        now = max(0, st.attacks - st.attacks_used) if st.active else st.attacks
        n = block.win.ask_int(block._tr("statuses.menu.attacks"), block._tr("statuses.attacks_ask"), now)
        if n is not None:
            block.run("set_status_attacks", sid=self.it.key, left=n)

    def menu(self):
        """The rest of what can be done with the status (the right button)."""
        tr, b, it = self.block._tr, self.block, self.it
        m = QMenu(self)
        acts = {}
        counted = it.what == sl.STATUS and bool(it.data.attacks)
        if it.what == sl.STATUS and not counted:
            self.stack_row(m)

        def add(key, text, fn):
            acts[key] = m.addAction(text)
            acts[key].triggered.connect(lambda _=False: fn())
        add("open", tr("statuses.menu.open"), self.open)
        if counted:                                       # package 84: the number of attacks left, by hand
            add("attacks", tr("statuses.menu.attacks"), self.ask_attacks)
        if it.what == sl.STATUS:
            add("switch", tr("statuses.end" if it.active else "statuses.on"), self.switch)
            if sl.can_shed(b.session, it):               # package 81: Vulnerability, one action per stack
                add("shed", tr("statuses.menu.shed"), lambda: b.run("shed_status", sid=it.key))
            add("star", tr("statuses.menu.unstar" if it.favorite else "statuses.menu.star"),
                lambda: b.favorite(it.key, not it.favorite))
            add("effects", tr("statuses.menu.effects"), lambda: b.open_effects(it.key))
            add("form", tr("statuses.menu.form"), lambda: b.edit(it.key))
            add("hide", tr("statuses.menu.show" if it.hidden else "statuses.menu.hide"),
                lambda: b.run("set_status_hidden", sid=it.key, value=not it.hidden))      # package 77
            add("standing", tr("statuses.menu.standing"), lambda: b.run(
                "set_status_standing", sid=it.key, value=sl.NO if it.standing else sl.YES))
            acts["standing"].setCheckable(True)
            acts["standing"].setChecked(it.standing)
            if it.addon:                                     # package 88 A3
                free = sl.on_free(b.session, it.key)
                add("free", tr("strike.form.free"), lambda: b.run("set_addon_free", sid=it.key, on=not free))
                acts["free"].setCheckable(True)
                acts["free"].setChecked(free)
            add("picture", tr("statuses.menu.picture"), lambda: b.picture(it))
            add("delete", tr("statuses.menu.delete"), lambda: b.run("delete_status", sid=it.key))
            if getattr(b.session, "editor_mode", False):     # package 40 P4 (decision 5): editor mode only
                add("remove", tr("statuses.menu.remove"), lambda: b.remove(it.key))
            for text, box in self.conditions.items():
                a = m.addAction(text)
                a.setCheckable(True)
                a.setChecked(box.isChecked())
                a.triggered.connect(lambda on, t=text: b.condition(t, on))
                acts["condition:" + text] = a
        for text, do in quick_drag.entries(b.win, self.quick_cells()) if b.win is not None else ():
            add("quick", text, do)
        m.acts = acts
        self.last_menu = m
        return m


class StatusesBlock(_Scroll):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell, vertical=False)
        self.mode, self.folded, self.off_open = sl.ALL, False, None     # off_open: None = by the filter
        self.box.removeWidget(self.title)
        self.bar = FlowLayout()
        self.bar.addWidget(self.title)
        self.filters = {}
        self.pick = cp.by_key(QPushButton(), "filter_menu")     # a small window: the filters as one button
        self.pick.clicked.connect(self.open_filters)
        self.add = cp.by_key(QPushButton(), "status_add")
        self.add.clicked.connect(self.open_add)
        self.box.insertLayout(0, self.bar)
        self.off_line = QPushButton()
        self.items, self.boxes, self.rows, self.summons, self.summon_rows = (), [], {}, (), {}
        self.full, self._heights = True, {}

    # ------------------------------------------------------------ reading
    def _read(self):
        if self.session.character is None:
            return
        self.summons = tuple(self.session.view("statuses").get("summons", ()))
        self.items = sl.items(self.session)

    def all_items(self):
        return self.items + (sl.basics(self.session) if self.mode == sl.BASIC else ())

    def shown(self):
        """The keys of the running statuses the filter shows."""
        return [it.key for it in sl.split(self.items, self.mode)[0]]

    def off(self):
        return [it.key for it in sl.split(self.all_items(), self.mode)[1]]

    # ------------------------------------------------------------ the filters
    def _filter_clicked(self):
        return self.set_mode(self.sender().property("mode"))

    def set_mode(self, mode):
        self.mode, self.off_open = mode, None
        self._show()
        self.changed()

    def filter_text(self, flt):
        if flt == sl.ALL:
            return self._tr("statuses.filter.all")
        return self._tr("status_kind." + flt)

    def _filters(self):
        have = sl.filters(self.items)
        if self.mode not in have:          # the last status of that kind is gone
            self.mode = sl.ALL
        if tuple(self.filters) != have:
            for b in list(self.filters.values()) + [self.pick, self.add]:
                self.bar.removeWidget(b)
            for b in self.filters.values():
                b.hide()
                b.hide()
                b.setParent(None)
                b.deleteLater()
            self.filters = {}
            for m in have:
                b = cp.by_key(QPushButton(), "filter")
                b.setCheckable(True)
                b.setProperty("mode", m)
                b.clicked.connect(self._filter_clicked)    # a bound method, no lambda: no cycle kept past a rebuild
                self.filters[m] = b
                self.bar.addWidget(b)
            self.bar.addWidget(self.pick)
            self.bar.addWidget(self.add)
        for m, b in self.filters.items():
            b.setText(self.filter_text(m))
            b.setChecked(m == self.mode)
            b.setVisible(not self.folded)
        self.pick.setText(self.filter_text(self.mode) + DOWN)
        self.pick.setVisible(self.folded)

    def filter_menu(self):
        m = QMenu(self)
        for flt in self.filters:
            a = m.addAction(self.filter_text(flt))
            a.setCheckable(True)
            a.setChecked(flt == self.mode)
            a.triggered.connect(lambda _=False, f=flt: self.set_mode(f))
        return m

    def open_filters(self):
        m = self.filter_menu()
        if self.win is not None and not self.win.quiet:
            m.popup(self.pick.mapToGlobal(self.pick.rect().bottomLeft()))
        return m

    def set_fold(self, fold, one_row):
        folded = FILTERS_FOLD in fold
        if folded != self.folded:
            self.folded = folded
            if self._tr is not None:
                self._filters()
            self.fit_content()

    # ------------------------------------------------------------ the boxes
    def tip(self, it):
        base = sl.tip(self._tr, self.session, it)
        links = self.session.view("links") if it.what == sl.STATUS else {}
        ref = "status:" + it.key
        if not tlg.link_lines(links, ref, self._tr):
            return base
        danger = cp.danger_color(self.session, self.win)            # package 37: what the status hangs on
        return tlg.link_tooltip(links, ref, self._tr, danger, base.replace(sl.NL, BR))

    def _show(self):
        if self._tr is None or self.session is None:
            return
        tr = self._tr
        self.add.setText(tr("layout.status.add"))
        self._filters()
        self.off_line.setParent(None)
        _clear(self.list)
        self.boxes, self.rows, self._heights = [], {}, {}
        on, off = sl.split(self.all_items(), self.mode)
        if not on and not (self.mode == sl.ALL and any(s[3] for s in self.summons)):     # one line invites (10.1)
            empty = QLabel(tr("layout.status.empty" if self.mode == sl.ALL else "statuses.empty_kind",
                              kind=self.filter_text(self.mode)))
            empty.setObjectName("muted")
            self.list.addWidget(empty)
        for it in on:
            self._box(it, True)
        if self.mode == sl.ALL:
            self._summons(tr)
        opened = self.mode == sl.BASIC if self.off_open is None else self.off_open
        if off:
            self.off_line = QPushButton(tr("statuses.off_line", n=len(off)) + (OPEN if opened else FOLDED))
            self.off_line.setObjectName("link")
            self.off_line.clicked.connect(self.toggle_off)
            self.list.addWidget(self.off_line)
        for it in off:
            self._box(it, opened)
        self._fit()

    def _box(self, it, visible):
        box = StatusBox(self, it)
        self.boxes.append(box)
        self.list.addWidget(box)
        box.setVisible(visible)
        self.rows[it.key] = {"box": box, "name": box.name, "info": box.info, "on": box.on, "conditions": box.conditions}

    def toggle_off(self):
        self.off_open = not (self.mode == sl.BASIC if self.off_open is None else self.off_open)
        self._show()
        self.changed()

    def _summons(self, tr):
        """Package 49 audit (owner 2026-11-26, RULES/summons.md): an ACTIVE creature in the statuses block: "Prizyv X
        (N raundov)" with rounds, else "Prizyv X"; HP 0 or below is shown red (never removed)."""
        self.summon_rows = {}
        for cid, name, left, active, down in self.summons:
            if not active:
                continue
            key = "statuses.summon_rounds" if left is not None else "statuses.summon"
            lab = ClickLabel(tr(key, name=name, n=left))
            lab.setObjectName("danger" if down else "muted")
            lab.setToolTip(tr("creature.open_tip"))
            lab.setCursor(Qt.PointingHandCursor)
            lab.clicked.connect(lambda c=cid: self.win is None or self.win.creatures.apart(c))
            self.summon_rows[cid] = lab
            self.list.addWidget(lab)

    # ------------------------------------------------------------ the room: full boxes or names alone
    def _look(self, full, room):
        for b in self.boxes:
            b.set_full(full, room)
        self.list.invalidate()

    def content_height(self, room):
        """The board is asked for the height of the FULL boxes (they shrink only where it cannot give it)."""
        if room not in self._heights:
            self._look(True, room)
            self._heights[room] = super().content_height(room)
            self._look(self.full, room)
        return self._heights[room]

    def content_width(self):
        return min(super().content_width(), int(NAME_LEAST * self.scale))

    def _fit(self):
        """Full boxes when they fit without the scroll bar, else the names; the bar is off while all fits (its own width
        would wrap the last box and keep the bar there)."""
        edge = self.area.width() - self.area.contentsRect().width()      # the frame
        room, high = self.area.width() - edge, self.area.height() - edge + 1      # the board rounds down
        self.full = not self.isVisible() or self.content_height(room) <= high
        self._look(self.full, room)
        fits = self.full or super().content_height(room) <= high
        self.area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff if fits else Qt.ScrollBarAsNeeded)

    def fit_content(self):
        super().fit_content()
        self._heights = {}

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fit()

    def showEvent(self, event):
        super().showEvent(event)
        self._fit()

    # ------------------------------------------------------------ what a press does
    def open_item(self, it):
        """The status window on that status (package 56); pain -> its sources; an injury -> the injuries; a basic condition
        of the catalog -> "+ Status" with it chosen."""
        if self.win is None or self.session.character is None:
            return None
        from wp.ui import page_window as pw
        if it.what == sl.ENTRY:
            return self.open_add(entry=it.key)
        if it.what == sl.PAIN:
            return open_sources(self.win, "pain")
        if it.what == sl.INJURY:
            return pw.open_page(self.win, "injuries")
        if it.what == sl.ITEM:
            tabs = self.win.blocks.get("tabs")                 # what is worn: the doll
            return None if tabs is None else tabs.select("doll")
        page = pw.open_page(self.win, "statuses")
        page.page.show_status(it.key)
        return page

    def open_add(self, _checked=False, entry=""):
        """"+ Status": a ready one (the basic ones first, when that tab is open) or an own one."""
        from wp.ui.status_add import open_status_add
        if self.win is None or self.session.character is None:
            return None
        return open_status_add(self.win, self.mode if self.mode in (sl.BASIC, sl.OWN) else "", entry)

    def toggle(self, key):
        it = next((x for x in self.all_items() if x.key == key), None)
        if it is None:
            return None
        if it.what == sl.ENTRY:
            return self.open_add(entry=it.key)
        got = sl.press(self.session, it.key) if not it.active and self.win is not None else None
        if got is not None:                    # the press of its ability: the price, the choice, the throw (87A2)
            f, a, hover = got
            r, text = act.use_active(self.win, self.run, f.fid, a.aid, hover, a.name)
            if text:
                self.win.status(text)
            return r
        return act.switch_status(self.win, self.run, it.key, it.name, it.active, getattr(it.data, "duration", ""),
                                 getattr(it.data, "full_ticks", 0))

    def condition(self, text, on):
        return self.run("set_manual_condition", text=text, on=bool(on))

    def edit(self, sid):
        """The short form of the status; the whole form in the editor mode (package 41 P2, D40)."""
        if self.win is None:
            return None
        from wp.ui.form_dialog import open_form
        full = getattr(self.session, "editor_mode", False)
        return open_form(self.win, "statuses" if full else "statuses_own", sid, title=self._tr("status_window.edit"))

    def picture(self, it):
        from wp.ui.status_add import set_picture
        return None if self.win is None else set_picture(self.win, it.key, it.name)

    def remove(self, sid):
        """Package 40 P4: remove the status with everything it brought (editor mode only, remove_taken)."""
        return self.run("remove_taken", collection="statuses", oid=sid)

    def favorite(self, sid, value):
        return self.run("set_status_favorite", sid=sid, value=bool(value))

    def open_effects(self, sid):
        if self.win is None or self.session.character is None:
            return None
        if not any(s.sid == sid for s in self.session.character.statuses):
            return None
        return open_sources(self.win, "status:" + sid)
