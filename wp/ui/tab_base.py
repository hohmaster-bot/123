"""The Base tab (package 52; package 69 D, RULES/items_tabs.md "Base"): a second inventory counted in base slots, not in
litres. The button above the table shows "Sloty bazy: zanyato / vsego" (over it: a warning, never a block); a click opens
the purchase window of the base slots, the same one as on the Training tab.

First stand the immaterial items (the checkbox "Nematerial'nyj", package 70): only they give their bonuses here, while
their quantity lasts, and they never leave the base. Any other item is only stored: no bonus, no weight; "Take from the
base" takes it back (a thing with a quantity into the unload). The tower line and its checkbox: package 52."""
from PySide6.QtWidgets import QCheckBox, QPushButton

from wp.app import icons as ic
from wp.app import gear_data as gd
from wp.app import number_tips as nt
from wp.app import purchase_forms as pf
from wp.ui import components as cp
from wp.ui import gear_logic as gl
from wp.ui.tab_gear import GearPage

BUY_SLOT = "tr_base_point"             # the catalog training "Ochko bazy" (buy_base_slot)


class BasePage(GearPage):
    TAB = "base"
    COLS = ("name", "base_slots", "base_buff", "effects", "charges", "state")
    EMPTY_BOX = True
    ACTIONS = ("take", "use", "minus", "plus", "set_charges", "activate", "durability", "card", "own_edit", "effects",
               "copy_code", "drop", "new_base_item")
    REMOVABLE = True
    EDITABLE = True

    def __init__(self, block):
        super().__init__(block)
        self.tower = QCheckBox()           # a new base item goes into the tower slots (tag tower)
        self.slots_button = QPushButton()  # package 59 (GP31): the Sources of the base slots
        self.buy_slots = QPushButton()     # package 69: the counter itself: a click = the purchase window
        for b, do in ((self.slots_button, self.open_slot_sources), (self.buy_slots, self.open_buy)):
            b.setObjectName("small")
            b.clicked.connect(lambda _=False, run=do: run())
        for w in (self.tower, self.slots_button, self.buy_slots):      # the counter stands first
            self.extra.insertWidget(0, w)
        from wp.ui.action_rows import ActionRows
        self.downtime = ActionRows(self, "base")          # package 86 T3: attention into base points
        self.layout().addWidget(self.downtime)

    def open_buy(self):
        from wp.ui.purchase_dialog import open_purchase
        return open_purchase(self.block.win, pf.CATALOG + BUY_SLOT) if self.block.win is not None else None

    def open_slot_sources(self):
        from wp.ui.sources_dialog import open_sources
        return open_sources(self.block.win, "base_slots") if self.block.win is not None else None

    def show_data(self, tr, s):
        gear = s.view("items")["gear"]
        self.buy_slots.setText(gl.counter(tr, "gear.base_slots", *gear["base"]))
        _used, _max, over = gear["base"]
        cp.state(self.buy_slots, cp.WARNING if over else "")
        self.buy_slots.setToolTip(tr("gear.base_slots_hint"))
        tower = bool(gear["tower"][1] or gear["tower"][0])
        self.summary.setText(gl.counter(tr, "gear.tower_counter", *gear["tower"]) if tower else tr("gear.base_short"))
        self.summary.setToolTip("" if tower else tr("gear.base_note"))
        self.slots_button.setText(tr("tabs_page.base.slots_button"))
        self.slots_button.setToolTip(nt.tip(tr, s, "base_slots"))      # package 59 (GP31): every part of the maximum
        self.put_rows(tr, s, gl.base_rows(s.character.items, gear), lambda it: {
            "base_buff": tr(gl.base_word(it, gear))})
        self._uses(s)
        self.downtime.show_data(tr, s)
        self.tower.setVisible(False)          # package 86: the tower slots take only bonuses (the class card)

    def _uses(self, s):
        """Package 79b: a base buff that is used says its uses beside the name ("1/2")."""
        for r, row in enumerate(self.rows):
            it = self.item_of(row[0])
            left = ic.uses(it) if it is not None else ""
            if left:
                cell = self.table.item(r, 0)
                cell.setText("%s  %s" % (cell.text(), left))

    def page_act(self, key):
        """New immaterial item: the name, then its form (packages 52, 70)."""
        win = self.block.win
        if win is None:
            return None
        title = self._tr("gear.new_base_title")
        name = win.ask_text(title, self._tr("gear.new_item_label"))
        if not (name or "").strip():
            return None
        r = self.run("add_own_item", name=name.strip(), immaterial=True, tower=self.tower.isChecked())
        if r is not None and r.ok:
            from wp.ui.form_dialog import open_form
            open_form(win, "items_base", (r.info or {}).get("iid", ""), title=title)
        return r
