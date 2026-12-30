"""The small windows of one item (package 69): its card, its durability, its charges; the lines "Den'gi" and "Eda".

ItemCard: the picture, the hover lines of the item (description, effects, charges, place ...), buttons: choose a picture
of its own (image registry: image_add + image_set_for "item:<iid>"), remove it, then the item actions of the page.
open_charges: the typed number: the quantity (no maximum) or the charges.
DurabilityDialog: the current HP of the item (set_item_hp) and the damage buttons: hits of an attack (hit_item: notches by
the hardness) or plain damage (damage_item).
MoneyFood: the two lines of the Inventory tab (set_money: one plain number, set_food: pieces x the weight of one piece).
Non-blocking like wp/ui/dialogs.py: in tests (window.quiet) a dialog is built, not shown.
"""
from types import SimpleNamespace

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QCheckBox, QDialog, QHBoxLayout, QLabel, QLineEdit, QPushButton, QSpinBox, QVBoxLayout, QWidget

from wp.app import org_data
from wp.app import gear_data as gd
from wp.ui.brand_field import BrandField
from wp.ui import components as cp
from wp.ui import icons as ui_icons
from wp.ui.dialog_size import SizedDialog
from wp.ui.dialogs import _Base
from wp.ui.flow_layout import FlowLayout, flow_policy
from wp.ui.weight_box import WeightBox

PICTURE_PX = 96                        # the picture of the item card (UI)
IMAGES = "PNG, JPG, WEBP, SVG (*.png *.jpg *.jpeg *.gif *.webp *.svg)"   # the file chooser (image_add checks the content)
TEXT_PX = 384                          # the text of the card beside it (UI)
MONEY_CHARS = 12                       # the width of the money field in digits (UI)
SPIN_PX = 96                           # a short number field with its arrows (UI)
SPIN_MAX = 1000000                     # the spin box range (UI, not a rule)


def show(win, dlg):
    win.item_dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg


class NumberDialog(_Base):
    """One whole number with a line of explanation (the charges)."""

    def __init__(self, parent, tr, title, label, value, top=None, hint=""):
        super().__init__(parent, title, tr)
        if hint:
            lab = QLabel(hint)
            lab.setObjectName("muted")
            lab.setWordWrap(True)
            self.form.addRow(lab)
        self.number = QSpinBox()
        self.number.setRange(0, SPIN_MAX if top is None else int(top))
        self.number.setValue(int(value))
        self.form.addRow(label, self.number)
        self.setup_size(parent, "item_number")


def open_charges(page, it, gear):
    win, tr = page.block.win, page._tr
    cur, mx = gear["charges"][it.iid]
    dlg = NumberDialog(win, tr, tr("gear.charges.title" if mx is not None else "gear.quantity.title", name=it.name), tr("gear.charges.now"), cur, mx,
                       tr("gear.charges.max", n=mx) if mx is not None else tr("gear.charges.pieces"))
    dlg.accepted.connect(lambda: page.run("set_item_charges", iid=it.iid, value=int(dlg.number.value())))
    return show(win, dlg)


class DurabilityDialog(_Base):
    def __init__(self, page, it):
        win, tr = page.block.win, page._tr
        super().__init__(win, tr("gear.durability.title", name=it.name), tr)
        self.page, self.iid = page, it.iid
        cur, mx, hard, state, _tracked = gd.durability(page.session, it.iid)
        self.head = QLabel(tr("gear.durability.head", cur=cur, max=mx, hard=hard, state=tr("gear.state." + state)))
        self.head.setWordWrap(True)
        self.form.addRow(self.head)
        self.value = QSpinBox()
        self.value.setRange(0, max(int(mx), int(cur), 0))
        self.value.setValue(max(0, int(cur)))
        self.value.setEnabled(state != "destroyed")
        self.form.addRow(tr("gear.durability.now"), self.value)
        self.damage = QSpinBox()
        self.damage.setRange(0, SPIN_MAX)
        self.form.addRow(tr("gear.durability.damage"), self.damage)
        self.parry = QCheckBox(tr("gear.durability.parry", n=it.parry_hardness))      # package 93: a sword that is strong in a parry
        self.parry.setToolTip(tr("gear.durability.parry_tip", n=it.parry_hardness, hard=hard + it.parry_hardness))
        self.parry.setVisible(bool(it.parry_hardness))
        if it.parry_hardness:
            self.form.addRow(self.parry)
        bar = QWidget()
        lay = FlowLayout(bar)
        self.hit, self.harm = QPushButton(tr("gear.durability.hit")), QPushButton(tr("gear.durability.harm"))
        self.hit.setToolTip(tr("gear.durability.hit_hint", hard=hard))
        self.harm.setToolTip(tr("gear.durability.harm_hint"))
        cp.grey(self.hit, state != "destroyed" and hard > 0, "cannot_break")
        cp.grey(self.harm, state != "destroyed", "destroyed")
        self.hit.clicked.connect(lambda _=False: self._hit())
        self.harm.clicked.connect(lambda _=False: self._run("damage_item", amount=int(self.damage.value())))
        for b in (self.hit, self.harm):
            b.setObjectName("small")
            lay.addWidget(b)
        self.form.addRow(bar)
        self.start = self.value.value()
        self.accepted.connect(self._set)
        self.setup_size(win, "item_durability")

    def _hit(self):
        more = {"parry": True} if self.parry.isChecked() else {}
        return self._run("hit_item", damage=int(self.damage.value()), **more)

    def _run(self, command, **params):
        r = self.page.run(command, iid=self.iid, **params)
        self.reject()
        return r

    def _set(self):
        if self.value.isEnabled() and self.value.value() != self.start:
            self.page.run("set_item_hp", iid=self.iid, value=int(self.value.value()))


def parried(win, it):
    """A blow was parried with this weapon (packages 93 4.2, 94 C5): the one way everywhere = the damage window with the weapon
    already chosen in the row "Where"."""
    from wp.ui.damage_window import open_damage
    from wp.ui.resource_row import RES
    block = (getattr(win, "blocks", None) or {}).get("resources")
    if block is not None and getattr(block, "session", None) is not None:
        return block.open_damage(where=it.iid)
    return open_damage(win, RES["damage_max"], where=it.iid)


def open_durability(page, it):
    return show(page.block.win, DurabilityDialog(page, it))


class ItemCard(SizedDialog, QDialog):
    """Everything about one item and what can be done with it: keys = the buttons that fit (gear_logic.applicable)."""

    def __init__(self, page, it, html, keys):
        win, tr = page.block.win, page._tr
        super().__init__(win)
        self.page, self.iid = page, it.iid
        self.setWindowTitle(tr("gear.card.title", name=org_data.with_brand(page.session, tr, it, it.name)))
        lay = QVBoxLayout(self)
        top = QHBoxLayout()
        self.picture = QLabel()
        self.picture.setFixedSize(PICTURE_PX, PICTURE_PX)
        self.picture.setAlignment(Qt.AlignCenter)
        top.addWidget(self.picture, 0, Qt.AlignTop)
        self.text = QLabel(html)
        self.text.setWordWrap(True)
        self.text.setTextFormat(Qt.RichText)
        self.text.setMinimumWidth(TEXT_PX)
        top.addWidget(self.text, 1)
        lay.addLayout(top)
        self.brand = None
        if org_data.shown(page.session) and it.iid != gd.UNARMED:   # package 84 A1: the brand, also in play
            row = QHBoxLayout()
            row.addWidget(QLabel(tr("org.brand.line")))
            self.brand = BrandField(page.session, tr, org_data.brand_key(page.session, it.iid)
                                    if it.org else it.brand)
            self.brand.changed.connect(self._brand)
            row.addWidget(self.brand, 1)
            lay.addLayout(row)
        bar = QWidget()
        flow = FlowLayout(bar)
        self.buttons = {}
        for key in ("picture", "no_picture") + tuple(keys):
            b = cp.by_key(QPushButton(tr("gear.card." + key) if key.endswith("picture") else
                                      page.card_words(key, it)), key)
            b.clicked.connect(lambda _=False, k=key: self.press(k))
            self.buttons[key] = b
            flow.addWidget(b)
        lay.addWidget(bar)
        self.close_button = QPushButton(tr("gear.card.close"))
        self.close_button.clicked.connect(self.reject)
        low = QHBoxLayout()
        low.addStretch(1)
        low.addWidget(self.close_button)
        lay.addLayout(low)
        self.show_picture()
        self.setup_size(win, "item_card")

    def show_picture(self):
        s = self.page.session
        it = self.page.item_of(self.iid)
        own = gd.picture(s, self.iid) is not None
        toks = ui_icons.tokens(self.page.block.win, s)[0]
        self.picture.setPixmap(ui_icons.thing_pixmap(s, it, s.view("items")["gear"], toks, PICTURE_PX,
                                                     self.page.colors(s)["text"]))
        self.buttons["no_picture"].setVisible(own)

    def _brand(self):
        s = self.page.session
        it = self.page.item_of(self.iid)
        if it is None:
            return None
        value = self.brand.value()
        key = value if value.startswith((org_data.TAKEN, org_data.CATALOG)) else org_data.OWN_TEXT if value else ""
        if key == (org_data.brand_key(s, self.iid)) and (key != org_data.OWN_TEXT or value == it.brand):
            return None
        r = self.page.run("set_item_org", **org_data.brand_params(s, self.iid, key, value))
        self.show_picture()
        return r

    def press(self, key):
        win, s = self.page.block.win, self.page.session
        if self.page.item_of(self.iid) is None:        # package 77: the item left the sheet while its card was open
            return self.reject()
        if key == "picture":
            path = win.ask_path(self.page._tr("gear.card.picture"), kinds=IMAGES)
            if not path:
                return None
            r = win.session_settings("image_add", source=path, name=self.page.item_of(self.iid).name, kind="icon",
                                     user_folder=s.user_dir)
            if r is not None and r.ok:
                r = win.session_settings("image_set_for", target_kind=gd.PICTURE, target_id=self.iid,
                                         image_id=r.info["id"])
        elif key == "no_picture":
            r = win.session_settings("image_set_for", target_kind=gd.PICTURE, target_id=self.iid, image_id="")
        else:
            it = self.page.item_of(self.iid)
            self.reject()
            return self.page.item_act(key, it) if it is not None else None
        self.show_picture()
        self.page.refresh(s)
        return r


class MoneyFood(QWidget):
    """Two lines: "Den'gi [ ]" and "Eda [ ] sht. po [ ] l = N l"."""

    def __init__(self, page):
        super().__init__()
        self.page, self._filling = page, False
        lines = QVBoxLayout(self)
        lines.setContentsMargins(0, 0, 0, 0)
        self.money_name = QLabel()
        self.money = QLineEdit()
        self.money.setMaximumWidth(self.money.fontMetrics().horizontalAdvance("0" * MONEY_CHARS))
        self.money.editingFinished.connect(self._money)
        self.food_name, self.food_by, self.food_total = QLabel(), QLabel(), QLabel()
        self.count, self.weight = QSpinBox(), WeightBox(SPIN_MAX)
        for b in (self.count, self.weight):
            b.setMaximum(SPIN_MAX)
            b.setKeyboardTracking(False)
            b.setFixedWidth(SPIN_PX)
            b.valueChanged.connect(self._food)
        for part in ((self.money_name, self.money),
                     (self.food_name, self.count, self.food_by, self.weight, self.food_total)):
            line = QWidget()               # a line wraps in the narrow column, nothing overlaps
            flow = FlowLayout(line)
            flow_policy(line)
            for w in part:
                flow.addWidget(w)
            lines.addWidget(line)

    def show_data(self, tr, gear):
        self._filling = True
        self.money_name.setText(tr("gear.money"))
        self.money.setText(str(gear["money"]))
        for w in (self.money_name, self.money):
            w.setToolTip(tr("gear.money_hint"))
        cp.state(self.money, cp.WARNING if gear["money"] < 0 else "")
        count, weight = gear["food"]
        self.food_name.setText(tr("gear.food"))
        self.food_by.setText(tr("gear.food_by"))
        self.weight.setSuffix(" " + tr("gear.quick.unit"))
        self.count.setValue(count)
        self.weight.show_weight(weight)
        self.food_total.setText(tr("gear.food_total", n=gd.tidy(count * weight)))
        for w in (self.food_name, self.count, self.weight, self.food_total):
            w.setToolTip(tr("gear.food_hint"))
        self._filling = False

    def _money(self):
        s = self.page.session
        if self._filling or s is None or s.character is None:
            return None
        value = gd.money_parse(self.money.text())
        if value is None:                  # not a number: the old value comes back, with the reason
            self.page.refresh(s)
            return self.page.say(self.page._tr("gear.money_bad"))
        return self.page.run("set_money", value=value) if value != s.character.coins else None

    def _food(self, _=0):
        if self._filling or self.page.session is None:
            return None
        return self.page.run("set_food", count=int(self.count.value()), weight_l=self.weight.weight())
