"""Package 58 (GP22): "Dobavit' predmet" of the Inventory tab: a SHORT form (name, weight L, quantity, place, slot)
that adds an own item at once (the command add_own_item), without the catalog editor; the full item form stays (the
row button "Izmenit' svoj" and the catalog). Place: the bag, the unload ("Razgruzka": consumables, 10 L by default,
RULES/gear.md "Belt (unload)"; over it the command warns) or the base. Slot: "" = none, or a doll slot (the item can be
put on there later). Non-blocking like wp/ui/dialogs.py: in tests (window.quiet) the dialog is built, not shown; the
test fills the fields and calls accept().
"""
from PySide6.QtWidgets import QComboBox, QLineEdit, QSpinBox

from wp.app import gear_data as gd
from wp.ui.dialogs import _Base

PLACES = (gd.BAG, gd.POUCH, gd.BASE)
WEIGHT_MAX = 100000                    # the spin box range (UI, not a rule)


class QuickItemDialog(_Base):
    def __init__(self, parent, tr, slots):
        super().__init__(parent, tr("gear.quick.title"), tr)
        self.name = QLineEdit()
        self.form.addRow(tr("gear.quick.name"), self.name)
        self.weight = QSpinBox()
        self.weight.setRange(0, WEIGHT_MAX)
        self.weight.setSuffix(" " + tr("gear.quick.litres"))
        self.form.addRow(tr("gear.quick.weight"), self.weight)
        self.quantity = QSpinBox()
        self.quantity.setRange(1, WEIGHT_MAX)
        self.form.addRow(tr("gear.quick.quantity"), self.quantity)
        self.place = QComboBox()
        for p in PLACES:
            self.place.addItem(tr("gear.place." + p), p)
        self.place.setToolTip(tr("gear.quick.place_hint"))
        self.form.addRow(tr("gear.quick.place"), self.place)
        self.slot = QComboBox()
        self.slot.addItem(tr("gear.quick.no_slot"), "")
        for sid in slots:
            if sid:
                self.slot.addItem(tr("slot." + sid), sid)
        self.form.addRow(tr("gear.quick.slot"), self.slot)
        self.setup_size(parent, "quick_item")

    def values(self):
        return {"name": self.name.text().strip(), "weight_l": int(self.weight.value()),
                "quantity": int(self.quantity.value()), "place": self.place.currentData(),
                "slot": self.slot.currentData() or ""}


def open_quick_item(page):
    win = page.block.win
    if win is None or page.session is None or page.session.character is None:
        return None
    dlg = QuickItemDialog(win, win.tr, gd.slot_ids(page.session))
    dlg.accepted.connect(lambda: apply(page, dlg))
    win.item_dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg


def apply(page, dlg):
    v = dlg.values()
    if not v["name"]:
        return None
    return page.run("add_own_item", **v)
