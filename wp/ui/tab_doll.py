"""The Doll tab (package 69 C; RULES/doll.md, RULES/items_tabs.md "Doll"): every slot is a tile with the picture of its
TYPE; a worn item shows its own picture instead when it has one (slot_icons). On a wide tab the tiles stand around a
figure, on a narrow one they are a compact grid.

A click on an empty slot lists the fitting items of the bag (then the others: a wrong slot warns, never blocks); a click
on a filled one offers Take off, Change, To the other hand, the item card. The unload tile shows the litres and opens the
Unload tab. "Rukopashnyj boj" stands apart: always ready, nothing can be put into it; "Edit" makes a COPY beside the
base card (copy_unarmed), the base one always stays. All through commands: equip_to_slot, unequip_slot, swap_slots.
"""
from PySide6.QtCore import QEvent, QSize, Qt
from PySide6.QtWidgets import (QGridLayout, QHBoxLayout, QLabel, QMenu, QPushButton, QScrollArea, QSizePolicy, QVBoxLayout,
                               QWidget)

from wp.app import gear_data as gd
from wp.ui import components as cp
from wp.ui import arms_menu
from wp.ui import popups
from wp.ui import quick_drag
from wp.ui import run_action as act
from wp.ui import gear_logic as gl
from wp.ui import icons as ui_icons
from wp.ui import slot_icons as si
from wp.ui.tab_gear import GearPage, gl_view

WIDE_PX = 700                          # from this tab width the tiles stand around the figure (UI)
TILE_PX = 130                          # the narrowest tile (UI)
PIC_PX = 32                            # the picture of a tile (UI)
FIGURE_PX = 220                        # the figure (UI)
FIGURE_LINE = "0.3"                    # its line, in parts of the 24 x 24 drawing (UI)
GAP = 6                                # between and inside the tiles (UI)
TILE_MIN_H = PIC_PX + GAP + GAP        # the picture and its margins
READY_COLS = 2
WIDE_COLS = 4                          # the wide view: tiles, the figure over two columns, tiles
LEFT_COL, FIGURE_COL, RIGHT_COL = 0, 1, WIDE_COLS - 1


class Tile(QPushButton):
    """A button with a picture, the slot name and the item name (the texts wrap, no word is cut)."""

    def __init__(self, run):
        super().__init__()
        self.setObjectName("slot_tile")
        row = QHBoxLayout(self)
        row.setContentsMargins(GAP, GAP, GAP, GAP)
        self.picture, self.slot, self.item = QLabel(), QLabel(), QLabel()
        self.picture.setFixedSize(PIC_PX, PIC_PX)
        self.picture.setAlignment(Qt.AlignCenter)
        self.slot.setObjectName("muted")
        texts = QVBoxLayout()
        texts.setSpacing(0)
        for lab in (self.slot, self.item):
            lab.setWordWrap(True)
            texts.addWidget(lab)
        for lab in (self.picture, self.slot, self.item):
            lab.setAttribute(Qt.WA_TransparentForMouseEvents)
        row.addWidget(self.picture)
        row.addLayout(texts, 1)
        pol = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        pol.setHeightForWidth(True)
        self.setSizePolicy(pol)
        self.clicked.connect(lambda _=False: run())

    def put(self, pixmap, slot, item, empty):
        self.picture.setPixmap(pixmap)
        self.slot.setText(slot)
        self.item.setText(item)
        self.setAccessibleName("%s: %s" % (slot, item))
        if bool(self.item.property("empty")) != bool(empty):
            self.item.setProperty("empty", bool(empty))
            cp.repolish(self.item)

    def sizeHint(self):
        return QSize(TILE_PX, self.heightForWidth(TILE_PX))

    def minimumSizeHint(self):
        return QSize(TILE_PX, TILE_MIN_H)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        return max(TILE_MIN_H, self.layout().heightForWidth(width))


class DollPage(GearPage):
    TAB = "doll"
    COLS = ()
    ACTIONS = ()
    MEETS = False

    def __init__(self, block):
        super().__init__(block)
        self.table.hide()
        self.holder = QWidget()
        self.grid = QGridLayout(self.holder)
        self.grid.setSpacing(GAP)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setWidget(self.holder)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.viewport().installEventFilter(self)
        self.layout().insertWidget(self.layout().indexOf(self.table), self.scroll, 1)
        self.tiles = {e: Tile(lambda e=e: self.click(e)) for e in gd.ENTRY_IDS}
        self.figure = QLabel()
        self.figure.setAlignment(Qt.AlignCenter)
        self.ready, self.ready_tiles = QWidget(), {}
        self.ready_row = QGridLayout(self.ready)
        self.ready_row.setContentsMargins(0, 0, 0, 0)
        self.ready_row.setSpacing(GAP)
        self.ready_title = QLabel()
        self.ready_title.setObjectName("block_title")
        self.placed, self.menu, self.held = None, None, {}
        self.keep = cp.by_key(QPushButton(), "keep")         # package 87B B-1.12: a set of both hands
        self.keep.clicked.connect(lambda _=False: arms_menu.ask_keep(self.block.win, self.run))
        self.extra.insertWidget(0, self.keep)

    # ------------------------------------------------------------ layout
    def eventFilter(self, obj, event):
        if event.type() == QEvent.Resize:
            self.arrange()
        return super().eventFilter(obj, event)

    def is_wide(self):
        return self.scroll.viewport().width() >= WIDE_PX

    def arrange(self):
        """The figure with the tiles around it, or the compact grid: by the width of the tab."""
        width = self.scroll.viewport().width()
        key = "wide" if self.is_wide() else max(1, (width + GAP) // (TILE_PX + GAP))
        if key == self.placed:
            return
        self.placed = key
        while self.grid.count():
            self.grid.takeAt(0)
        for i in range(self.grid.rowCount()):
            self.grid.setRowStretch(i, 0)
        for i in range(self.grid.columnCount()):
            self.grid.setColumnStretch(i, 0)
        d = si.DATA
        self.figure.setVisible(key == "wide")
        if key == "wide":
            cols, rows = WIDE_COLS, len(d["left"])
            for side, col in (("left", LEFT_COL), ("right", RIGHT_COL)):
                for r, e in enumerate(d[side]):
                    self.grid.addWidget(self.tiles[e], r, col)
            self.grid.addWidget(self.figure, 0, FIGURE_COL, rows - 1, RIGHT_COL - FIGURE_COL)
            for i, e in enumerate(d["hands"]):     # the figure faces the player: its right hand stands on the left
                self.grid.addWidget(self.tiles[e], rows - 1, FIGURE_COL + i)
            low = list(d["rest"])
        else:
            cols, rows = key, 0
            low = list(d["hands"]) + list(d["left"]) + list(d["right"]) + list(d["rest"])
        for i, e in enumerate(low):
            self.grid.addWidget(self.tiles[e], rows + i // cols, i % cols)
        end = rows + (len(low) + cols - 1) // cols
        self.grid.addWidget(self.ready_title, end, 0, 1, cols)
        self.grid.addWidget(self.ready, end + 1, 0, 1, cols)
        self.grid.setRowStretch(self.grid.rowCount(), 1)
        for c in range(cols):
            self.grid.setColumnStretch(c, 1)

    # ------------------------------------------------------------ data
    def show_data(self, tr, s):
        v = s.view("items")
        gear, items = v["gear"], {it.iid: it for it in s.character.items}
        self.rows = gl.doll_rows(v)
        self.held = dict(self.rows)
        colors = self.colors(s)
        toks = ui_icons.tokens(self.block.win, s)[0]
        self.summary.setText(tr("gear.doll_summary", n=len({iid for _e, iid in self.rows if iid})))
        for entry, iid in self.rows:
            tile, it = self.tiles[entry], items.get(iid)
            pic = (ui_icons.thing_pixmap(s, it, gear, toks, PIC_PX, colors["text"]) if it is not None
                   else si.pixmap(entry, colors["muted"], PIC_PX))       # an empty slot: its own picture, a hand
            text = it.name if it is not None else tr("gear.empty_slot")
            if entry == gd.POUCH_SLOT and it is None:       # the unload tile: the litres, a click opens its tab
                used, most, _over = gear["pouch"]
                text = tr("load.of", values=(used, most))
            tile.put(pic, tr("slot." + entry), text, it is None)
            tile.setToolTip(self.hover(s, it, gear) if it is not None else tr(
                "gear.slot_pouch_hint" if entry == gd.POUCH_SLOT else "gear.slot_empty_hint"))
            cp.state(tile, cp.WARNING if it is not None and any(gear["marks"][iid]) else "")
        self.figure.setPixmap(si.pixmap("figure", colors["muted"], FIGURE_PX, FIGURE_LINE))
        self.ready_title.setText(tr("gear.ready"))
        self.keep.setText(tr("arms.keep"))
        self.keep.setToolTip(tr("arms.keep_tip"))
        cp.grey(self.keep, any(self.held.get(e) for e in gd.HAND_ENTRIES), "empty_hands")
        for entry, tile in self.tiles.items() if self.block.win is not None else ():
            quick_drag.source(self.block.win, tile, lambda _pos, e=entry: self.quick_cells(self.held.get(e, "")))
        self._ready(tr, s, gear, gl.in_place(s.character.items, gear, gd.READY), colors)
        self.table.hide()
        self.empty.setVisible(False)
        self.placed = None
        self.arrange()

    def _ready(self, tr, s, gear, items, colors):
        for t in self.ready_tiles.values():
            self.ready_row.removeWidget(t)
            t.hide()
            t.deleteLater()
        self.ready_tiles = {}
        for i, it in enumerate(items):
            t = Tile(lambda iid=it.iid: self.click_ready(iid))
            base = it.iid == gd.UNARMED
            toks = ui_icons.tokens(self.block.win, s)[0]
            t.put(ui_icons.thing_pixmap(s, it, gear, toks, PIC_PX, colors["text"]), tr("gear.ready_always" if base else
                                                                          "gear.ready_copy"), it.name, False)
            t.setToolTip(self.hover(s, it, gear))
            self.ready_row.addWidget(t, i // READY_COLS, i % READY_COLS)
            self.ready_tiles[it.iid] = t
            if self.block.win is not None:
                quick_drag.source(self.block.win, t, lambda _pos, i=it.iid: self.quick_cells(i))

    def quick_cells(self, iid):
        return quick_drag.cells(self.block.win, "item", iid) if iid else []

    def pick(self, iid):
        """A press on a stamp: the tile of the thing gets the focus (the doll has no table)."""
        tile = self.ready_tiles.get(iid) or next((self.tiles[e] for e, i in self.rows if i == iid and e in self.tiles), None)
        if tile is None:
            return False
        tile.setFocus(Qt.TabFocusReason)
        self.scroll.ensureWidgetVisible(tile)
        return True

    def _selected(self):
        return None                        # no table here: every tile has its own menu

    # ------------------------------------------------------------ menus
    def _menu(self, rows):
        """rows: (text, action or None = a caption, or (text, rows) = a submenu[, a picture]); kept for the tests
        (self.menu)."""
        menu = QMenu(self)
        self.choices = {}

        def fill(m, part):
            for text, do, *picture in part:
                if isinstance(do, (list, tuple)):
                    fill(m.addMenu(text), do)
                    continue
                a = m.addAction(text)
                if picture:
                    a.setIcon(picture[0])
                a.setEnabled(do is not None)
                if do is not None:
                    a.triggered.connect(lambda _=False, run=do: run())
                    self.choices[text] = a
        fill(menu, rows)
        self.menu = menu
        win = self.block.win
        if win is not None and not win.quiet:
            self.popup(menu)
        return menu

    def popup(self, menu):
        popups.menu(menu, popups.pressed(self.block.win), self.block.win)

    def _put_rows(self, entry, items):
        s = self.session
        gear, colors = s.view("items")["gear"], self.colors(s)
        toks, side = ui_icons.tokens(self.block.win, s)
        return [(gl.name_text(it) + ui_icons.weight_words(self._tr, it), lambda iid=it.iid: act.take_arm(self.block.win if entry in gd.HAND_ENTRIES else None, self.run, iid, slot=entry),
                 ui_icons.item_icon(s, it, gear, toks, side, colors["text"])) for it in items]

    def click(self, entry):
        tr, s = self._tr, self.session
        iid = self.held.get(entry, "")
        if entry == gd.POUCH_SLOT and not iid:
            return self.block.select("pouch")
        gear = s.view("items")["gear"]
        fit, other = gl.fits(s.character.items, gear, entry)
        others = [(tr("gear.menu.other"), self._put_rows(entry, other))] if other else []
        if not iid:
            rows = [(tr("gear.menu.fits" if fit else "gear.menu.nothing"), None)] + self._put_rows(entry, fit)
            return self._menu(rows + others)
        it = self.item_of(iid)
        rows = [(tr("gear.menu.take_off", name=it.name), lambda: self.run("unequip_slot", slot=entry)),
                (tr("gear.menu.card"), lambda: self.open_card(it, ("unequip",)))]
        if fit:
            rows.append((tr("gear.menu.change"), self._put_rows(entry, fit)))
        if entry in gd.HAND_ENTRIES and it.hands <= 1:
            a, b = si.DATA["hands"]
            rows.append((tr("gear.menu.other_hand"), lambda: self.run("swap_slots", a=entry, b=b if entry == a else a)))
        return self._menu(rows + others)

    def click_ready(self, iid):
        """Unarmed combat: its card; editing the base card makes a copy, a copy is edited or deleted itself."""
        tr, it = self._tr, self.item_of(iid)
        rows = [(tr("gear.menu.card"), lambda: self.open_ready_card(it))]
        if iid == gd.UNARMED:
            rows.append((tr("gear.menu.edit_copy"), self.copy_ready))
        else:
            rows += [(tr("gear.menu.edit"), lambda: self.edit_ready(iid)),
                     (tr("gear.menu.effects"), lambda: self.open_effects("items", iid)),
                     (tr("gear.menu.delete_copy"), lambda: self.item_act("drop", it))]
        return self._menu(rows)

    def open_ready_card(self, it):
        from wp.ui import item_dialogs as idl
        s = self.session
        keys = ("copy_code",) if it.iid == gd.UNARMED else tuple(
            k for k in ("own_edit", "effects", "copy_code", "drop")
            if k in gl.applicable(it, s.view("items")["gear"], gl_view(s, it.iid)))
        return idl.show(self.block.win, idl.ItemCard(self, it, self.hover_html(s, it, s.view("items")["gear"]), keys))

    def copy_ready(self):
        base = self.item_of(gd.UNARMED)
        r = self.run("copy_unarmed", name=self._tr("gear.copy_name", name=base.name))
        return self.edit_ready(r.info["iid"]) if r is not None and r.ok else r

    def edit_ready(self, iid):
        from wp.ui.form_dialog import open_form
        return open_form(self.block.win, "items_unarmed", iid, title=self._tr("gear.menu.edit"))
