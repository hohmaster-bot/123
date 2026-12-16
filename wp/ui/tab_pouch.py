"""The Unload tab (package 69 B; RULES/items_tabs.md "Unload"): the consumables: things with charges that are used up (a
scroll 1 or 3, arrows 20) and things counted by pieces (potions).

-1 / +1 / Set change the number only; Use also starts the status and the aftermath of the use. At 0 the row is grey and
stays until it is deleted by hand; with the checkbox "delete when it runs out" (set_delete_when_empty, off by default) it
is deleted at 0 by itself, in the same undo step. Above the table: the litres (over them: a warning, never a block).
"""
from PySide6.QtCore import Qt

from wp.app import gear_data as gd
from wp.ui import gear_logic as gl
from wp.ui.tab_gear import GearPage


class PouchPage(GearPage):
    TAB = "pouch"
    COLS = ("name", "charges", "delete_empty", "weight", "effects")
    ACTIONS = ("use", "minus", "plus", "set_charges", "to_bag", "card", "own_edit", "effects", "drop", "new_item")
    REMOVABLE = True
    EDITABLE = True

    def __init__(self, block):
        super().__init__(block)
        self.table.itemChanged.connect(self._ticked)

    def show_data(self, tr, s):
        gear = s.view("items")["gear"]
        self.summary.setText(gl.counter(tr, "gear.pouch_counter", *gear["pouch"]))
        self.summary.setToolTip(tr("gear.pouch_hint"))
        self.put_rows(tr, s, gl.in_place(s.character.items, gear, gd.POUCH), lambda it: {"delete_empty": ""})
        self._filling = True
        col = self.COLS.index("delete_empty")
        for r, (iid,) in enumerate(self.rows):
            if gear["charges"][iid] is None:
                continue
            cell = self.table.item(r, col)
            cell.setFlags(cell.flags() | Qt.ItemIsUserCheckable)
            cell.setCheckState(Qt.Checked if self.item_of(iid).delete_when_empty else Qt.Unchecked)
            cell.setToolTip(tr("gear.delete_empty_hint"))
        self._filling = False

    def _ticked(self, cell):
        if self._filling or cell.column() != self.COLS.index("delete_empty") or cell.row() >= len(self.rows):
            return None
        return self.run("set_delete_when_empty", iid=self.rows[cell.row()][0], on=cell.checkState() == Qt.Checked)

    def page_act(self, key):
        return self.quick_item(gd.POUCH)
