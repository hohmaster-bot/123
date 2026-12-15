"""Package 52 (owner: "the base and the inventory must REALLY work"): the Inventory, Doll and Base tabs. Every button
runs a Session command (D25: journal, undo); a warning of a command is shown in the message line, never a block.

Inventory: every item with where it is (bag / unload / base / doll slot / hands), the load, the unload "X of Y L" and
the base "X of Y used"; Equip (equip_item), To hands (equip_hands), Take off, To unload / To base / To bag
(move_item), Use (use_consumable / spend_charge), Activate (activate_item / deactivate_item), New item (add_own_item +
the short item form), Edit (own items in play, every item in the editor mode), Effects (the effect editor), Drop
(remove_item); the checkbox "I meet the conditions" (set_requirements_met). The texts: wp/i18n (tabs_page.*, gear.*).
Doll: the 22 slots and the two hands with what each holds; Put into slot (equip_to_slot with swap: a wrong slot
warns), Take off (unequip_slot). Base: the items at the base, "X of Y used" and the tower line; New base item (kind
base, the short base form), Take to bag, Use, Effects.
"""
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QCheckBox, QComboBox, QPushButton

from wp.app import gear_data as gv
from wp.ui import components as cp
from wp.ui import gear_logic as gl
from wp.ui import params_logic as pl
from wp.ui import tab_logic as tl
from wp.ui.tab_pages import Page

ALWAYS = ("new_item", "new_base_item")  # buttons that work with no row selected


class GearPage(Page):
    """Common parts: the theme colours, the item hover, the item commands."""
    NEEDS_ROW = True

    def colors(self, s):
        win = self.block.win
        return (win.theme() if win is not None else s.theme())["colors"]

    def fill(self, rows, texts):
        super().fill(rows, texts)
        for k in ALWAYS:
            if k in self.buttons:
                self.buttons[k].setEnabled(True)

    def item_hover(self, s, r, it, gear):
        theme = self.colors(s)
        q = tl.qualification_lines(gl_view(s, it.iid).qualification, gl_view(s, it.iid).qualification_level, self._tr)
        base = gl.html(gl.hover_lines(it, gear, self._tr, theme["warning"], gv.qualification_offer(s, it.iid))
                       + [(t, "" if on else theme["muted"]) for t, on in q])
        self.table.item(r, 0).setToolTip(tl.link_tooltip(s.view("links"), "item:" + it.iid, self._tr,
                                                         cp.danger_color(s, self.block.win), base))

    def mark(self, s, r, marked):
        if marked:
            self.table.item(r, 0).setForeground(QColor(self.colors(s)["warning"]))

    def item_of(self, iid):
        return next((x for x in self.session.character.items if x.iid == iid), None)

    def use(self, it):
        how = gl.usable(it)
        if how == "consumable":
            return self.run("use_consumable", iid=it.iid)
        if how == "charge":
            return self.run("spend_charge", owner_kind="item", owner_id=it.iid)
        return None

    def new_item(self, kind=""):
        win = self.block.win
        if win is None:
            return None
        key = "gear.new_base_title" if kind == "base" else "gear.new_item_title"
        name = win.ask_text(self._tr(key), self._tr("gear.new_item_label"))
        if not (name or "").strip():
            return None
        r = self.run("add_own_item", name=name.strip(), kind=kind, tower=kind == "base" and self.tower_box())
        if r is not None and r.ok:
            from wp.ui.form_dialog import open_form
            iid = (r.info or {}).get("iid", "")
            open_form(win, "items_base" if kind == "base" else "items_own", iid, title=self._tr(key))
        return r

    def tower_box(self):
        return False

    def edit_item(self, it):
        win = self.block.win
        if win is None or it is None:
            return None
        from wp.ui.form_dialog import open_form
        if getattr(self.session, "editor_mode", False):
            return open_form(win, "items", it.iid, title=self._tr("tabs_page.edit_record"))
        if it.source == "own":
            return open_form(win, gl.own_form(it), it.iid, title=self._tr("tabs_page.edit_record"))
        return None


def gl_view(s, iid):
    return next(v for v in s.view("items")["items"] if v.iid == iid)


class InventoryPage(GearPage):
    TAB = "inventory"
    COLS = ("name", "place", "weight", "quantity", "state")
    ACTIONS = ("equip", "hands", "unequip", "to_pouch", "to_base", "to_bag", "use", "activate", "qualify",
               "new_item", "own_edit", "effects", "drop")
    REMOVABLE = True
    EDITABLE = True

    def __init__(self, block):
        super().__init__(block)
        self.meets = QCheckBox()           # package 52 (owner): "I meet the conditions", ticked by hand
        self.meets.toggled.connect(self._meets)
        self.extra.addWidget(self.meets)
        self.extra.addStretch(1)
        self.table.itemSelectionChanged.connect(self._selected)
        self._filling = False

    def removable(self):
        row = self.selected()
        return None if row is None else ("items", row[0])

    def show_data(self, tr, s):
        v = s.view("items")
        gear = v["gear"]
        rows = gl.inventory_rows(s.character.items, v["items"], gear)
        ld = v["load"]
        cat = pl.load_category(ld["carried_l"], ld["light_max_l"], ld["heavy_max_l"])
        lines = [tr("tabs_page.inventory.summary", load=tr("load.of", values=(ld["carried_l"], ld["heavy_max_l"])),
                    cat=tr("load." + cat)),
                 gl.counter(tr, "gear.pouch_counter", *gear["pouch"]),
                 gl.counter(tr, "gear.base_counter", *gear["base"])]
        self.summary.setText("; ".join(lines))
        items = {it.iid: it for it in s.character.items}
        self.fill(rows, [(name, gl.place_text(tr, items[iid], place), weight, qty,
                          state + (" " + gl.WARN_MARK if marked else ""))
                         for iid, name, place, weight, qty, state, marked in rows])
        for r, (iid, _n, _p, _w, _q, _st, marked) in enumerate(rows):
            self.item_hover(s, r, items[iid], gear)
            self.mark(s, r, marked)
        self.meets.setText(tr("gear.meets"))
        self._selected()

    def _selected(self):
        row = self.selected()
        it = self.item_of(row[0]) if row is not None and self.session is not None else None
        self._filling = True
        self.meets.setEnabled(it is not None)
        if "qualify" in self.buttons:      # package 55: greyed with the refusal on hover (a dry run of the command)
            o = gv.qualification_offer(self.session, it.iid) if it is not None else None
            ok = o is not None and o["refusal"] is None
            self.buttons["qualify"].setEnabled(ok)
            self.buttons["qualify"].setToolTip(self._tr("gear.hover.qualification_next", level=o["level"] + 1,
                                                        price=o["price"]) if ok else "")
        self.meets.setChecked(bool(it is not None and it.requirements_met))
        self._filling = False

    def _meets(self, on):
        row = self.selected()
        if self._filling or row is None:
            return None
        return self.run("set_requirements_met", iid=row[0], on=bool(on))

    def act(self, key):
        if key == "new_item":                # package 58 (GP22): the short form, the item appears at once
            from wp.ui.quick_item import open_quick_item
            return open_quick_item(self)
        row = self.selected()
        if row is None:
            return None
        it = self.item_of(row[0])
        place = {"to_pouch": gv.POUCH, "to_base": gv.BASE, "to_bag": gv.BAG}.get(key)
        if place:
            return self.run("move_item", iid=it.iid, place=place)
        if key == "equip":
            return self.run("equip_item", iid=it.iid)
        if key == "hands":
            return self.run("equip_hands", iid=it.iid)
        if key == "unequip":
            return self.run("unequip_hands" if it.in_hands else "unequip_item", iid=it.iid)
        if key == "use":
            return self.use(it)
        if key == "activate":
            return self.activate(it)
        if key == "qualify":                # package 55 (Q385): the next qualification level of THIS item
            o = gv.qualification_offer(self.session, it.iid)
            return self.run("buy_item_qualification", iid=it.iid, to_level=o["level"] + 1)
        if key == "own_edit":
            return self.edit_item(it)
        if key == "effects":
            return self.open_effects("items", it.iid)
        if key == "drop":
            win = self.block.win
            if win is not None and not win.ask(self._tr("gear.drop_ask", name=it.name)):
                return None
            return self.run("remove_item", iid=it.iid)
        return None

    def activate(self, it):
        if it.activated:
            return self.run("deactivate_item", iid=it.iid)
        if it.activation_day > 0 and it.activation_decade > 0:
            win = self.block.win
            day = win is None or win.ask(self._tr("gear.activate_day_ask", name=it.name))
            return self.run("activate_item", iid=it.iid, kind="day" if day else "decade")
        r = self.run("activate_item", iid=it.iid)
        if r is not None and r.ok and (r.info or {}).get("refused"):
            self.block.message.setText(self._tr("gear.no_activation_price"))
            self.block.message.setVisible(True)
        return r


class DollPage(GearPage):
    TAB = "doll"
    COLS = ("slot", "item")
    ACTIONS = ("put", "take_off")
    NEEDS_ROW = True

    def __init__(self, block):
        super().__init__(block)
        self.choice = QComboBox()          # the bag item to put into the selected slot
        self.extra.addWidget(self.choice, 1)

    def show_data(self, tr, s):
        v = s.view("items")
        gear = v["gear"]
        rows = gl.doll_rows(v)
        items = {it.iid: it for it in s.character.items}
        self.summary.setText(tr("gear.doll_summary", n=sum(1 for _e, iid in rows if iid)))
        self.fill(rows, [(tr("slot." + entry), items[iid].name if iid in items else tr("gear.empty_slot"))
                         for entry, iid in rows])
        for r, (_entry, iid) in enumerate(rows):
            if iid in items:
                self.item_hover(s, r, items[iid], gear)
                self.mark(s, r, any(gear["marks"][iid]))
        keep = self.choice.currentData()
        self.choice.clear()
        for it in s.character.items:       # everything not on the doll can be put on (warn, never block)
            if gear["places"][it.iid] not in (gv.DOLL, gv.HANDS) and not it.base_buff:
                label = it.name + (" (%s)" % tr("slot." + it.slot) if it.slot else "")
                self.choice.addItem(label, it.iid)
        if keep is not None and self.choice.findData(keep) >= 0:
            self.choice.setCurrentIndex(self.choice.findData(keep))

    def act(self, key):
        row = self.selected()
        if row is None:
            return None
        entry, iid = row
        if key == "take_off":
            return self.run("unequip_slot", slot=entry) if iid else None
        chosen = self.choice.currentData()
        return self.run("equip_to_slot", iid=chosen, slot=entry, swap=True) if chosen else None


class BasePage(GearPage):
    TAB = "base"
    COLS = ("name", "base_slots", "base_buff")
    ACTIONS = ("new_base_item", "own_edit", "effects", "use", "take")
    NEEDS_ROW = True

    def __init__(self, block):
        super().__init__(block)
        self.tower = QCheckBox()           # a new base item goes into the tower slots (tag tower)
        self.extra.addWidget(self.tower)
        self.slots_button = QPushButton()  # package 59 (GP31): the Sources of the base slots
        self.slots_button.setObjectName("small")
        self.slots_button.clicked.connect(lambda _=False: self.open_slot_sources())
        self.extra.addWidget(self.slots_button)
        self.extra.addStretch(1)

    def open_slot_sources(self):
        from wp.ui.sources_dialog import open_sources
        return open_sources(self.block.win, "base_slots") if self.block.win is not None else None

    def tower_box(self):
        return self.tower.isChecked()

    def show_data(self, tr, s):
        v = s.view("items")
        gear = v["gear"]
        rows = gl.base_rows(s.character.items, gear)
        lines = [gl.counter(tr, "gear.base_counter", *gear["base"])]
        if gear["tower"][1] or gear["tower"][0]:
            lines.append(gl.counter(tr, "gear.tower_counter", *gear["tower"]))
        self.summary.setText("; ".join(lines))
        from wp.app import number_tips as nt      # package 59 (GP31): "zanyato X iz Y" names every part of Y
        tip = nt.tip(tr, s, "base_slots")
        self.summary.setToolTip(tip)
        self.slots_button.setText(tr("tabs_page.base.slots_button"))
        self.slots_button.setToolTip(tip)
        self.fill([(it.iid,) for it in rows], [(it.name, it.base_slot_cost, tr("tabs_page.yes") if it.base_buff
                                                else "") for it in rows])
        for r, it in enumerate(rows):
            self.item_hover(s, r, it, gear)
            self.mark(s, r, any(gear["marks"][it.iid]))
        self.tower.setText(tr("gear.tower_box"))
        self.tower.setVisible(bool(gear["tower"][1]))

    def act(self, key):
        if key == "new_base_item":
            return self.new_item("base")
        row = self.selected()
        if row is None:
            return None
        it = self.item_of(row[0])
        if key == "take":
            return self.run("move_item", iid=it.iid, place=gv.BAG)
        if key == "use":
            return self.use(it)
        if key == "own_edit":
            return self.edit_item(it)
        return self.open_effects("items", it.iid)
