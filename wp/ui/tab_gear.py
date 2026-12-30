"""Package 52 (owner: "the base and the inventory must REALLY work"), package 69: the Inventory tab (the bag) and the
common parts of the four item tabs. Every button runs a Session command (D25: journal, undo); a warning of a command is
shown in the message line, never a block. Immaterial items lie at the base, things with a quantity go into the unload.

GearPage: the table of items (a picture + the name, the effects in words, the weight ...), the hover, the buttons that fit
the selected item (the others are hidden: gear_logic.applicable) and what each of them runs (item_act): Equip
(equip_item), To hands (equip_hands), To unload / To base / To bag (move_item), Use (use_consumable / spend_charge),
-1 / +1 / Set (change_item_charges, set_item_charges), Activate (activate_item / deactivate_item), Qualification +1,
Durability, Card, Edit (own items in play, every item in the editor mode), Effects, Drop (remove_item); the checkbox "I
meet the conditions" (set_requirements_met); EMPTY_BOX: the checkbox "delete when it runs out" of a thing with a
quantity (set_delete_when_empty; the Unload tab has it in a column).
InventoryPage: what is not worn (RULES/items_tabs.md "Bag"), the lines "Den'gi" and "Eda", Drop the bag / Pick it up
(set_ignore_bag_weight), New item (the short form). Unload: tab_pouch.py, doll: tab_doll.py, base: tab_base.py.
"""
from PySide6.QtCore import QSize
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QCheckBox

from wp.app import does
from wp.app import icons as ic
from wp.app import org_data
from wp.app import gear_data as gd
from wp.ui import brand_strip
from wp.ui import components as cp
from wp.ui import gear_logic as gl
from wp.ui import icons as ui_icons
from wp.ui import item_dialogs as idl
from wp.ui import params_logic as pl
from wp.ui import run_action as act
from wp.ui import tab_logic as tl
from wp.ui.flow_layout import FlowLayout, fill_width, fit_columns
from wp.ui.tab_pages import EDIT, REMOVE, Page

ALWAYS = ("new_item", "new_base_item", "drop_bag", "paste_code")  # buttons that work with no row selected
TRADE = ("sell", "repair")            # queue task 60 B: the buttons of the card that say their sum
PLACES = {"to_pouch": gd.POUCH, "to_base": gd.BASE, "to_bag": gd.BAG, "take": gd.BAG}


class GearPage(Page):
    """Common parts: the theme colours, the rows, the item hover, the item commands."""
    NEEDS_ROW = True
    MEETS = True
    EMPTY_BOX = False

    def __init__(self, block):
        super().__init__(block)
        self._filling = False
        self.meets = QCheckBox()           # package 52 (owner): "I meet the conditions", ticked by hand
        self.meets.toggled.connect(self._meets)
        self.meets.setVisible(False)
        self.picked = FlowLayout()         # package 87B: under the table: a picked row never moves away from the mouse
        self.picked.addWidget(self.meets)
        self.empty_box = QCheckBox()       # package 70 B: "delete when it runs out"
        self.empty_box.toggled.connect(self._delete_empty)
        self.empty_box.setVisible(False)
        self.picked.addWidget(self.empty_box)
        self.picked.addStretch(1)
        self.layout().insertLayout(self.layout().indexOf(self.table) + 1, self.picked)
        self.table.itemSelectionChanged.connect(self._selected)
        self.strip = brand_strip.BrandStrip(block.win, self.pick)   # package 84: the stamps of the brands, on top
        self.layout().insertWidget(0, self.strip)

    # ------------------------------------------------------------ the strip of brands (package 84)
    def _show(self):
        super()._show()
        if self._tr is not None and self.session is not None and self.session.character is not None:
            self.strip.show_signs(self.session, self._tr)

    def pick(self, iid):
        """A press on a stamp: the thing is picked (a row of the table)."""
        for r, row in enumerate(self.rows):
            if row[0] == iid:
                self.select(r)
                return True
        return False

    # ------------------------------------------------------------ rows
    def colors(self, s):
        win = self.block.win
        return (win.theme() if win is not None else s.theme())["colors"]

    def put_rows(self, tr, s, items, more=None):
        """The rows of these items: rows = [(iid,)], the columns by their keys (gear_logic.cells, more(it) adds some)."""
        v = s.view("items")
        gear, views = v["gear"], {x.iid: x for x in v["items"]}
        keep = self.selected()
        shown = []
        for it in items:
            row = gl.cells(tr, s.character, it, views[it.iid], gear)
            row.update(more(it) if more is not None else {})
            shown.append([row[c] for c in self.COLS])
        self._filling = True
        self.fill([(it.iid,) for it in items], shown)
        colors = self.colors(s)
        toks, side = ui_icons.tokens(self.block.win, s)
        wide = org_data.any_stamp(s)      # package 84: room for the stamp of a brand beside the name
        self.table.setIconSize(QSize(side * 2, side) if wide else ui_icons.size(side))
        for r, it in enumerate(items):
            spent = it.iid in gear["spent"]
            cell = self.table.item(r, 0)
            cell.setIcon(ui_icons.item_icon(s, it, gear, toks, side, colors["muted" if spent else "text"],
                                            colors.get("accent_text", colors["text"]), wide))
            cell.setToolTip(self.hover(s, it, gear))
            mark = ic.weight(it)           # package 87B B-1.5: at the end of the line, not beside the name
            ui_icons.put_weight(self.table.item(r, len(self.COLS) - 1), mark, toks, side, ic.word(tr, mark))
            if spent:                      # a thing that ran out: grey, it stays until it is deleted by hand
                for c in range(len(self.COLS)):
                    self.table.item(r, c).setForeground(QColor(colors["muted"]))
            elif any(gear["marks"][it.iid]):
                cell.setForeground(QColor(colors["warning"]))
        fit_columns(self.table)            # again: the pictures take their place in the first column
        fill_width(self.table)
        if keep is not None and keep in self.rows:
            self.table.selectRow(self.rows.index(keep))
        self._filling = False
        self._selected()

    def hover_html(self, s, it, gear):
        theme = self.colors(s)
        view = gl_view(s, it.iid)
        q = tl.qualification_lines(view.qualification, view.qualification_level, self._tr)
        word = ic.word(self._tr, ic.weight(it))                  # package 79b: the square of armor in words
        brand = [(t, "") for t in org_data.item_tip(s, self._tr, it).split("\n") if t]             # package 101, A9: the stamp speaks
        return gl.html(gl.hover_lines(it, gear, self._tr, theme["warning"], gd.qualification_offer(s, it.iid),
                                      s.character, "" if brand else view.brand, does.statuses(s)) + [(t, "" if on else theme["muted"]) for t, on in q] + brand
                       + ([(word, "")] if word else []))

    def hover(self, s, it, gear):
        return tl.link_tooltip(s.view("links"), "item:" + it.iid, self._tr, cp.danger_color(s, self.block.win),
                               self.hover_html(s, it, gear))

    def item_of(self, iid):
        return next((x for x in self.session.character.items if x.iid == iid), None)

    def selected_item(self):
        row = self.selected()
        return self.item_of(row[0]) if row is not None and self.session is not None else None

    def offer(self, it):
        """The refusal-free qualification offer of this item, or None (package 55: a dry run of the command)."""
        o = gd.qualification_offer(self.session, it.iid)
        return o if o is not None and o["refusal"] is None else None

    def _selected(self):
        """Only the buttons that fit the selected item are shown (package 69)."""
        if self._filling or self.session is None or self.session.character is None:
            return
        it = self.selected_item()
        fit = gl.applicable(it, self.session.view("items")["gear"], gl_view(self.session, it.iid)) if it else set()
        if getattr(self.session, "editor_mode", False):
            fit = fit - {"own_edit"}             # package 90: the editor mode has its own Edit (tl.editor_buttons)
        offer = self.offer(it) if it is not None else None
        for key, b in self.buttons.items():
            if key in (EDIT, REMOVE):
                cp.grey(b, it is not None, "no_row")
            elif key == "qualify":
                b.setVisible(offer is not None)
                b.setToolTip(self._tr("gear.hover.qualification_next", level=offer["level"] + 1, price=offer["price"])
                             if offer else "")
            elif key not in ALWAYS:
                b.setVisible(key in fit)
                b.setEnabled(key in fit)
            else:
                b.setEnabled(True)
        if "activate" in self.buttons and it is not None:
            self.buttons["activate"].setText(self._tr("gear.deactivate" if it.activated else "gear.activate"))
        self._filling = True
        self.meets.setText(self._tr("gear.meets"))
        self.meets.setVisible(self.MEETS and it is not None and bool(it.requirements.strip()))
        self.meets.setChecked(bool(it is not None and it.requirements_met))
        self.empty_box.setText(self._tr("gear.delete_empty"))
        self.empty_box.setToolTip(self._tr("gear.delete_empty_hint"))
        self.empty_box.setVisible(self.EMPTY_BOX and it is not None and "minus" in fit and
                                  it.iid in self.session.view("items")["gear"]["expendable"])
        self.empty_box.setChecked(bool(it is not None and it.delete_when_empty))
        self._filling = False

    def _delete_empty(self, on):
        row = self.selected()
        if self._filling or row is None:
            return None
        return self.run("set_delete_when_empty", iid=row[0], on=bool(on))

    def _meets(self, on):
        row = self.selected()
        if self._filling or row is None:
            return None
        return self.run("set_requirements_met", iid=row[0], on=bool(on))

    def say(self, text):
        if hasattr(self.block, "message"):
            self.block.message.setText(text)
            self.block.message.setVisible(True)
        return None

    # ------------------------------------------------------------ actions
    def removable(self):
        row = self.selected()
        return None if row is None else ("items", row[0])

    def act(self, key):
        if key in ALWAYS:
            return self.page_act(key)
        it = self.selected_item()
        return self.item_act(key, it) if it is not None else None

    def page_act(self, key):
        raise NotImplementedError

    def item_act(self, key, it):
        """One action of one item: the buttons of the tabs, of the item card and of the doll menu."""
        iid, gear = it.iid, self.session.view("items")["gear"]
        if key in PLACES:
            supply = key == "take" and iid in gear["expendable"]      # things with a quantity live in the unload
            return self.run("move_item", iid=iid, place=gd.POUCH if supply else PLACES[key])
        if key in ("minus", "plus"):
            return self.run("change_item_charges", iid=iid, delta=1 if key == "plus" else -1)
        if key in ("equip", "hands", "unequip"):
            return act.wear_item(self.session, self.run, it, key, self.block.win)
        if key == "use":
            return self.use(it)
        if key == "use_other":
            return self.use_other(it)
        if key == "set_charges":
            return idl.open_charges(self, it, gear)
        if key == "durability":
            return idl.open_durability(self, it)
        if key == "card":
            return self.open_card(it)
        if key == "activate":
            return self.activate(it)
        if key == "qualify":                # package 55 (Q385): the next qualification level of THIS item
            o = gd.qualification_offer(self.session, iid)
            return self.run("buy_item_qualification", iid=iid, to_level=o["level"] + 1)
        if key == "own_edit":
            return self.edit_item(it)
        if key == "effects":
            return self.open_effects("items", iid)
        if key == "copy_code":              # package 78: the code of the item, with its own group and status
            from wp.ui import share_ui
            return share_ui.copy_item(self.block.win, self.session, it)
        if key in TRADE:
            return self.trade(key, it)
        if key == "drop":
            win = self.block.win
            if win is not None and not win.ask(self._tr("gear.drop_ask", name=it.name)):
                return None
            return self.run("remove_item", iid=iid)
        return None

    CARD_ORDER = ("unequip", "equip", "hands", "to_pouch", "to_bag", "to_base", "use", "use_other", "minus", "plus", "set_charges",
                  "activate", "durability", "repair", "sell", "own_edit", "effects", "copy_code", "drop")

    def trade(self, key, it):
        """Queue task 60 B: sell or repair; nobody knows the price = the sum is asked; a thing with charges is sold after a question."""
        win, tr, s = self.block.win, self._tr, self.session
        found = gd.trade(s, it)
        if key not in found:
            return None
        if key == "sell" and gd.has_charges(it) and win is not None and not win.ask(tr("shop.sell_ask", name=it.name)):
            return None
        if found[key] is not None:
            return self.run(key + "_item", iid=it.iid, price=gd.worth(s, it))
        text = win.ask_text(tr("tabs_page.inventory." + key), tr("shop.sum_" + key, name=it.name)) if win is not None else ""
        if not text:
            return None
        amount = gd.money_parse(text)
        return self.say(tr("gear.money_bad")) if amount is None else self.run(key + "_item", iid=it.iid, amount=amount)

    def card_words(self, key, it):
        """The words of a button of the card: a trade says its sum."""
        if key not in TRADE:
            return self._tr("tabs_page.inventory." + key)
        value = gd.trade(self.session, it).get(key)
        return self._tr("tabs_page.inventory." + key) + ("..." if value is None else ": " + gd.money_text(self._tr, self.session, value))

    def open_card(self, it, extra=()):
        s = self.session
        gear = s.view("items")["gear"]
        fit = gl.applicable(it, gear, gl_view(s, it.iid)) | set(extra) | set(gd.trade(s, it))
        return idl.show(self.block.win, idl.ItemCard(self, it, self.hover_html(s, it, gear),
                                                     [k for k in self.CARD_ORDER if k in fit]))

    def use(self, it):
        return act.use_item(self.run, it, self.block.win)

    def use_other(self, it):
        """"To another": no creatures = at once; else the list of the cast: another, then the own creatures."""
        from wp.app import spell_reach as sr
        from wp.ui import ns_card as nc
        win, tr = self.block.win, self._tr
        beasts = sr.creatures(self.session)
        go = lambda who: act.use_item(lambda command, **p: self.run(command, **dict(p, **({"who": who} if command == "use_consumable" else {}))), it, win)      # noqa: E731
        if not beasts:
            return go("other")
        return nc.actions(win, None, it.name, [("other", tr("cast.other"), lambda: go("other"))] + [(cid, name, lambda c=cid: go(c)) for cid, name, _h, _m in beasts])

    def activate(self, it):
        r, line = act.activate_item(self.block.win, self._tr, self.run, it)
        if line:
            self.say(line)
        return r

    def quick_item(self, place):
        from wp.ui.quick_item import open_quick_item
        return open_quick_item(self, place)

    def edit_item(self, it):
        win = self.block.win
        if win is None or it is None:
            return None
        from wp.ui.form_dialog import open_form
        if getattr(self.session, "editor_mode", False):
            return open_form(win, "items", it.iid, title=self._tr("tabs_page.edit_record"))
        if it.source == gd.OWN:
            return open_form(win, gl.own_form(it), it.iid, title=self._tr("tabs_page.edit_record"))
        from wp.app import mastery_data      # package 78: a bought weapon: only how it is used
        if mastery_data.use_state(self.session, it.iid) is not None:
            return open_form(win, "items_use", it.iid, title=self._tr("tabs_page.edit_record"))
        return None


def gl_view(s, iid):
    return next(v for v in s.view("items")["items"] if v.iid == iid)


class InventoryPage(GearPage):
    TAB = "inventory"
    EMPTY_BOX = True
    COLS = ("name", "effects", "weight", "charges", "durability", "state")
    ACTIONS = ("equip", "hands", "to_pouch", "to_base", "use", "minus", "plus", "set_charges", "activate", "qualify",
               "durability", "card", "own_edit", "effects", "copy_code", "drop", "new_item", "paste_code", "drop_bag")
    REMOVABLE = True
    EDITABLE = True

    def __init__(self, block):
        super().__init__(block)
        self.wealth = idl.MoneyFood(self)
        self.layout().insertWidget(1, self.wealth)

    def show_data(self, tr, s):
        v = s.view("items")
        gear, ld = v["gear"], v["load"]
        cat = pl.load_category(ld["carried_l"], ld["light_max_l"], ld["heavy_max_l"])
        lines = [tr("tabs_page.inventory.summary", load=tr("load.of", values=(ld["carried_l"], ld["heavy_max_l"])),
                    cat=tr("load." + cat))]
        if gear["bag_dropped"]:
            lines.append(tr("gear.bag_dropped"))
        self.summary.setText("; ".join(lines))
        self.wealth.show_data(tr, gear)
        self.put_rows(tr, s, gl.in_place(s.character.items, gear, gd.BAG))
        self.buttons["drop_bag"].setText(tr("gear.pick_bag" if gear["bag_dropped"] else "tabs_page.inventory.drop_bag"))
        self.buttons["drop_bag"].setToolTip(tr("gear.drop_bag_hint"))

    def page_act(self, key):
        if key == "drop_bag":
            return self.run("set_ignore_bag_weight", value=not self.session.character.ignore_bag_weight)
        if key == "paste_code":            # package 78: the entry goes to the own catalog, then "put it in the bag?"
            from wp.ui import share_ui
            win = self.block.win
            return share_ui.paste(win, self.session, self.run) if win is not None else None
        return self.create()               # package 79b: what to make first, then only its fields

    def create(self):
        from wp.ui.create_dialog import open_chooser
        win = self.block.win
        return open_chooser(win, take=True) if win is not None else None
