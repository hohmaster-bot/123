"""The doll of the new main screen (package 95.3, 102 A13): the first section of the page "Things" (ns_things_page.py)."""
from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QScrollArea, QVBoxLayout, QWidget

from wp.app import gear_data as gd
from wp.app import org_data
from wp.ui import arms_menu
from wp.ui import components as cp
from wp.ui import gear_logic as gl
from wp.ui import hero_memory as hm
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import quick_drag
from wp.ui.ns_things import BODY, CELL, DOLL_GRID, FOLDED, GAP, MAIN, NAME, PICTURE, ROW, SLOT, SQUARE, ThingRows, facts
from wp.ui.tab_doll import DollPage


class NewDoll(DollPage):
    """The worn things as rows, the place before each; under them the grid of ALL places from head to foot, no figure [OWNER 05:13]: worn = filled,
    empty = dashed; a press on an empty one lists what fits, on a full one opens its card. The grid folds alone."""

    def __init__(self, block):
        super().__init__(block)
        self.cells, self.titles, self.kept, self.columns_now = {}, {}, {}, 0
        self.body = QWidget()
        self.body.setObjectName("list_inner")
        col = self.col = QVBoxLayout(self.body)
        col.setContentsMargins(0, 0, 0, 0)
        self.worn = QVBoxLayout()
        self.worn.setContentsMargins(0, 0, 0, 0)
        col.addLayout(self.worn)
        self.every = nk.Button("", "plain", look=lk.OPEN)
        nk.paint(self.every, "left", True)
        self.every.clicked.connect(lambda _=False: self.fold_grid())
        col.addWidget(self.every)
        self.places = QWidget()
        self.places.setObjectName("list_inner")
        grids = self.grids = QVBoxLayout(self.places)
        grids.setContentsMargins(0, 0, 0, 0)
        known = [e for _p, entries in BODY for e in entries]
        for part, entries in BODY + (("more", tuple(e for e in gd.ENTRY_IDS if e not in known)),):       # a place this drawing does not know stands at the end
            if not entries:
                continue
            t = self.titles[part] = nk.label("", "word")
            holder = self.titles[part + ":grid"] = QWidget()
            holder.setObjectName("list_inner")
            QGridLayout(holder).setContentsMargins(0, 0, 0, 0)
            for e in entries:
                b = self.cells[e] = nk.Button("", "b", look=lk.OPEN)
                b.sign = ""
                b.clicked.connect(lambda _=False, x=e: self.click(x))
                b.asked.connect(lambda x=e: self.click(x))
            grids.addWidget(t)
            grids.addWidget(holder)
        col.addWidget(self.places)
        self.area = QScrollArea()
        self.area.setObjectName("list_area")
        self.area.setWidgetResizable(True)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.area.setWidget(self.body)
        self.away = QWidget(self)
        self.away.hide()
        self.scroll.setParent(self.away)
        self.summary.setParent(self.away)
        self.keep.setParent(None)
        self.keep_button = nk.Button("", "b")
        self.keep_button.clicked.connect(lambda _=False: arms_menu.ask_keep(self.block.win, self.run))
        self.unarmed_button = nk.Button("", "b", look=lk.OPEN)
        self.unarmed_button.clicked.connect(lambda _=False: self.unarmed())
        low = QHBoxLayout()
        low.addWidget(self.keep_button, 1)
        low.addWidget(self.unarmed_button, 1)
        self.layout().addWidget(self.area, 1)
        self.layout().addLayout(low)

    def live_in(self, area):
        ThingRows.live_in(self, area)

    # ------------------------------------------------------------ the grid
    def fold_grid(self):
        hm.turned(self.block.win, FOLDED, DOLL_GRID, self.places.isVisibleTo(self))
        self.show_data(self._tr, self.session)

    def place_cells(self, scale):
        """So many equal cells in a row as fit, never fewer than two."""
        n = max(2, (self.width() + GAP) // (round(SQUARE * scale) + GAP))
        if n == self.columns_now:
            return
        self.columns_now = n
        for part, entries in BODY + (("more", tuple(e for e in self.cells if e not in [x for _p, es in BODY for x in es])),):
            holder = self.titles.get(part + ":grid")
            if holder is None:
                continue
            lay = holder.layout()
            while lay.count():
                lay.takeAt(0)
            for i, e in enumerate(entries):
                lay.addWidget(self.cells[e], i // n, i % n)
            for i in range(max(n, lay.columnCount())):
                lay.setColumnStretch(i, 1 if i < n else 0)

    def slot_word(self, tr, e):
        return tr("ns.slot." + e) if tr("ns.slot." + e) != "ns.slot." + e else tr("slot." + e)

    def show_data(self, tr, s):
        super().show_data(tr, s)
        if not hasattr(self, "unarmed_button"):
            return
        scale, v = lk.INK["scale"], s.view("items")
        gear, items = v["gear"], {it.iid: it for it in s.character.items}
        self.col.setSpacing(max(1, round(4 * scale)))
        self.grids.setSpacing(max(1, round(3 * scale)))
        self.fill_worn(tr, s, gear, items, scale)
        folded = DOLL_GRID in (hm.get(s, FOLDED, ()) or ())
        self.every.setText(tr("ns.doll.every", n=len(self.cells)))
        self.every.sign = lk.RIGHT if folded else lk.UP
        self.places.setVisible(not folded)
        self.place_cells(scale)
        for part, holder in self.titles.items():
            if part.endswith(":grid"):
                holder.layout().setSpacing(GAP)
            else:
                holder.setText(tr("ns.doll." + part))
        for e, b in self.cells.items():
            it = items.get(self.held.get(e, ""))
            word = self.slot_word(tr, e)
            b.setText(word)
            b.setFixedHeight(round(CELL * scale))
            full = it is not None or e == gd.POUCH_SLOT and bool(gear["pouch"][0])
            nk.paint(b, "place", "full" if full else "empty")            # worn = filled, empty = dashed
            b.setToolTip(self.hover(s, it, gear) if it is not None else tr("gear.slot_pouch_hint" if e == gd.POUCH_SLOT else "gear.slot_empty_hint"))
            b.setAccessibleName("%s: %s" % (word, it.name if it is not None else tr("ns.things.none")))
            b.update()
        self.keep_button.setText(tr("arms.keep"))
        self.keep_button.setToolTip(tr("arms.keep_tip"))
        cp.grey(self.keep_button, any(self.held.get(e) for e in gd.HAND_ENTRIES), "empty_hands")
        self.unarmed_button.setText(tr("ns.doll.unarmed"))
        self.unarmed_button.setVisible(bool(self.ready_tiles))

    def fill_worn(self, tr, s, gear, items, scale):
        """The place, the thing, its facts, "Take off"."""
        cp.drop_focus(self.body)
        nk.clear(self.worn)
        self.kept, seen = {}, set()
        self.worn.setSpacing(max(1, nk.px(scale, "between_y") // 2))
        for e in [x for _p, entries in BODY for x in entries] + [x for x in self.cells if x not in [y for _p, es in BODY for y in es]]:
            it = items.get(self.held.get(e, ""))
            if it is None or it.iid in seen:
                continue
            seen.add(it.iid)
            w, kept = QWidget(), self.kept.setdefault(it.iid, {})
            w.setObjectName("list_inner")
            w.setFixedHeight(round(ROW * scale))
            lay = QHBoxLayout(w)
            lay.setContentsMargins(0, 0, 0, 0)
            lay.setSpacing(nk.px(scale, "between_x"))
            slot = nk.Elided(self.slot_word(tr, e), "word")
            slot.setFixedWidth(round(SLOT * scale))
            name = kept["name"] = nk.Button(org_data.with_brand(s, tr, it, gl.name_text(it)), "b", look=lk.OPEN)
            name.sign = ""
            nk.paint(name, "left", True)
            name.setToolTip(self.hover(s, it, gear))
            name.setFixedWidth(round((NAME + PICTURE) * scale))
            for signal in (name.clicked, name.asked):
                signal.connect(lambda *_a, x=it: self.open_card(x))
            quick_drag.source(self.block.win, name, lambda _pos, i=it.iid: quick_drag.cells(self.block.win, "item", i))
            off = kept["unequip"] = nk.Button(tr("ns.things.do.unequip"), "b")
            off.clicked.connect(lambda _=False, x=it: self.item_act("unequip", x))
            off.setFixedWidth(round(MAIN * scale))
            lay.addWidget(slot)
            lay.addWidget(name)
            lay.addWidget(nk.Elided(facts(tr, s, it, gear), "word"), 1)
            lay.addWidget(off)
            self.worn.addWidget(w)
        if not seen:
            self.worn.addWidget(nk.label(tr("ns.doll.nothing"), "word"))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if event.oldSize().width() != event.size().width() and self._tr is not None and self.session is not None and self.session.character is not None:
            self.show_data(self._tr, self.session)

    def unarmed(self):
        """The fists: always ready; the base one and its copies."""
        found = [(iid, t.item.text(), lambda i=iid: self.click_ready(i)) for iid, t in self.ready_tiles.items()]
        return nc.actions(self.block.win, self.unarmed_button, self._tr("gear.ready"), found)

    def popup(self, menu):
        """What the former menu offers, as the card of the place."""
        at = next((self.cells[e] for e in self.cells if self.cells[e].hasFocus() or self.cells[e].underMouse()), self.unarmed_button)
        return nc.of_menu(self.block.win, at, "", menu)

    def pick(self, iid):
        b = next((self.cells[e] for e, i in self.rows if i == iid and e in self.cells), None)
        if b is not None:
            b.setFocus()
        return b is not None

    def eventFilter(self, obj, event):
        return False if event.type() == QEvent.Resize else super().eventFilter(obj, event)
