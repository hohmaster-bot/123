"""Package 58 (GP22): "Dobavit' predmet" of the Inventory tab: a SHORT form (name, weight L, quantity, place, slot)
that adds an own item at once (the command add_own_item), without the catalog editor; the full item form stays (the
row button "Izmenit' svoj" and the catalog). Place: the bag, the unload ("Razgruzka": consumables, 10 L by default,
RULES/gear.md "Belt (unload)"; over it the command warns) or the base. Slot: a doll slot (the item can be put on there
later); "" = none: a base item (package 69, RULES/items_tabs.md: it goes to the base at once; made for the unload it is
a consumable). Charges: arrows 20, a scroll 1 or 3 (0 = counted by pieces). Non-blocking like wp/ui/dialogs.py:
in tests (window.quiet) the dialog is built, not shown; the test fills the fields and calls accept().
"""
from PySide6.QtWidgets import QComboBox, QLabel, QLineEdit, QSpinBox

from wp.app import gear_data as gd
from wp.ui.dialogs import _Base

PLACES = (gd.BAG, gd.POUCH, gd.BASE)
WEIGHT_MAX = 100000                    # the spin box range (UI, not a rule)


class QuickItemDialog(_Base):
    def __init__(self, parent, tr, slots, place=gd.BAG):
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
        self.charges = QSpinBox()
        self.charges.setRange(0, WEIGHT_MAX)
        self.charges.setToolTip(tr("gear.quick.charges_hint"))
        self.form.addRow(tr("gear.quick.charges"), self.charges)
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
        self.where = QLabel()              # where the thing will lie: no slot = the base
        self.where.setObjectName("muted")
        self.where.setWordWrap(True)
        self.form.addRow(self.where)
        self.place.setCurrentIndex(self.place.findData(place))
        for box in (self.place, self.slot):
            box.currentIndexChanged.connect(lambda _=0: self.hint())
        self.charges.valueChanged.connect(lambda _=0: self.hint())
        self.hint()
        self.setup_size(parent, "quick_item")

    def hint(self):
        loose = not self.slot.currentData() and self.place.currentData() == gd.BAG
        key = "consumable" if loose and self.charges.value() else "base" if loose else ""
        self.where.setText(self.tr_("gear.quick.goes_" + key) if key else "")

    def values(self):
        return {"name": self.name.text().strip(), "weight_l": int(self.weight.value()),
                "quantity": int(self.quantity.value()), "place": self.place.currentData(),
                "slot": self.slot.currentData() or "", "charges": int(self.charges.value())}


def open_quick_item(page, place=gd.BAG):
    win = page.block.win
    if win is None or page.session is None or page.session.character is None:
        return None
    dlg = QuickItemDialog(win, win.tr, gd.slot_ids(page.session), place)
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
