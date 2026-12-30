"""Step 6 of the creation window (package 82 B4): the money as the second purse (bar, receipt), the things the
character has and where they are, the catalog with what it can use first."""
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QLabel, QLineEdit, QSpinBox, QVBoxLayout, QWidget

from wp.app import creation_things as ct
from wp.app import creation_gifts as gifts
from wp.app import gear_data
from wp.app import icons
from wp.app import org_data
from wp.app import ui_data
from wp.i18n import i18n
from wp.i18n import numbers as num
from wp.ui import components as cp
from wp.ui import creation_widgets as cw
from wp.ui import creation_gift as gb
from wp.ui import icons as ui_icons
from wp.ui import popups
from wp.ui import weapon_ask
from wp.ui.brand_field import BrandField
from wp.ui.brand_strip import BrandStrip
from wp.ui.creation_bar import PurseBar

SHOWN = 40                             # catalog rows shown at once (UI)
FOOD_MAX = 1000                        # input limit of the food count (UI)


class ThingsPage(cw.Page):
    def __init__(self, window):
        super().__init__(window)
        self.kind, self.text, self.seller = ct.KINDS[0], "", ""

    def run(self, command, **params):
        r = self.session.dispatch(command, **params)
        if not r.ok:
            self.win.message(i18n.text_for(r, self.win.lang()))
        return r

    def brand(self, iid, field):
        value = field.value()
        known = value.startswith((org_data.TAKEN, org_data.CATALOG))
        key = value if known else org_data.OWN_TEXT if value else ""
        self.run("set_item_org", **org_data.brand_params(self.session, iid, key, value))

    def money(self, value):
        unit = self.win.money_name()
        text = num.pretty("%g" % value)
        return "%s %s" % (text, unit) if unit else text

    def build_top(self, lay):
        lay.addWidget(self.purse())

    def build(self, lay):
        strip = BrandStrip(self.win, lambda _iid: None)     # package 84: the stamps of the draft's things
        lay.addWidget(strip)
        strip.show_signs(self.session, self.tr)
        lay.addWidget(self.receipt())
        lay.addWidget(self.have())
        lay.addWidget(gb.listing(self))
        lay.addWidget(self.shop())
        lay.addStretch(1)

    def purse(self):
        tr, ch = self.tr, self.session.character
        total, left = self.win.draft["money"] + gifts.points(self.session, gifts.MONEY), ch.coins
        box, lay = cw.frame()
        big = cw.label(tr("creation.money_left", left=self.money(left), total=self.money(total)), "big")
        if left < 0:
            cp.state(big, cp.ERROR)
        big.setWordWrap(False)
        lay.addWidget(cw.flow(big, gb.points_button(tr, self.win, self.session, gifts.MONEY, self.send)))
        lay.addWidget(cw.flow(gb.creature_button(tr, self.win, self.session, self.send)))
        shares = [(k, n, int(a)) for k, n, a in ct.shares(tr, self.session)]
        bar = PurseBar(self.win, shares, int(total), tr("creation.not_spent_money", n=self.money(max(0, left))),
                       tr("creation.purse_over", n=self.money(-left)) if left < 0 else "")
        lay.addWidget(bar)
        return box

    def receipt(self):
        tr = self.tr
        box, lay = cw.frame(tr("creation.receipt"))
        lines = ct.receipt(self.session)
        if not lines:
            lay.addWidget(cw.label(tr("creation.receipt_empty"), "muted"))
        for key, name, money, refusal in lines:
            text = name if refusal else "%s - %s" % (name, self.money(money))
            lay.addWidget(cw.flow(cw.label(text, "", False), cw.button(
                "\u2715", lambda k=key: self.session.remove(k), focus="paid%d" % key, tip=tr("creation.remove"))))
            if refusal is not None:
                lay.addWidget(cw.label("%s %s" % (cp.KINDS["signs"]["warning"], tr(
                    "creation.failed", why=i18n.text_for(refusal, self.win.lang()))), "warning"))
        return box

    def have(self):
        tr = self.tr
        box, lay = cw.frame(tr("creation.have"))
        found = ct.owned(tr, self.session)
        if not found:
            lay.addWidget(cw.label(tr("creation.nothing"), "muted"))
        for n, thing in enumerate(found):
            parts = [cw.label(thing.name, "row_label", False), cw.label(thing.place, "muted", False)]
            if thing.numbers:
                parts.append(cw.label(thing.numbers, "muted", False))
            parts += self.weight(thing)
            sign = gb.mark_of(tr, self.win, self.session, "items:" + thing.iid)
            if sign is not None:
                parts.append(sign)
            for key, command, params in thing.moves:
                parts.append(cw.button(tr("creation.move." + key), lambda c=command, p=params: self.run(c, **p),
                                       focus="%s%d" % (key, n)))
            if thing.step is not None:
                parts.append(cw.button("\u2715", lambda k=thing.step: self.session.remove(k), focus="gone%d" % n,
                                       tip=tr("creation.remove")))
            if org_data.shown(self.session):    # package 84: the brand of a thing is kept in the draft
                it = self.session.character.item(thing.iid)
                brand = BrandField(self.session, tr, org_data.brand_key(self.session, thing.iid) if it.org else it.brand)
                brand.changed.connect(lambda f=brand, i=thing.iid: QTimer.singleShot(0, self, lambda: self.brand(i, f)))
                parts.append(brand)
            lay.addWidget(cw.flow(*parts))
            if thing.warning:
                lay.addWidget(cw.label("%s %s" % (cp.KINDS["signs"]["warning"], thing.warning), "warning"))
        lay.addWidget(self.food())
        return box

    def food(self):
        tr, draft = self.tr, self.win.draft
        spin = QSpinBox()
        spin.setRange(0, FOOD_MAX)
        spin.setKeyboardTracking(False)
        spin.setValue(int(draft["food"].get("count", 0)))
        spin.setProperty(cw.FOCUS, "food")
        spin.valueChanged.connect(lambda v: QTimer.singleShot(0, self, lambda: self.session.change(
            food={"count": v, "weight_l": draft["food"].get("weight_l", 0.0)})))
        more = self.session.character.food_count - int(draft["food"].get("count", 0))
        said = [cw.label(tr("creation.food_bought", n=more), "muted", False)] if more > 0 else []       # package 93 5.6
        return cw.flow(cw.pair(tr("creation.food"), spin), *said)

    def shop(self):
        tr = self.tr
        box, lay = cw.frame(tr("creation.catalog"))
        kind = popups.Combo()
        for k in ct.KINDS:
            kind.addItem(tr("creation.kind." + k), k)
        kind.setCurrentIndex(kind.findData(self.kind))
        kind.setProperty(cw.FOCUS, "kind")
        kind.activated.connect(lambda _=0: self._kind(kind.currentData()))
        search = QLineEdit(self.text)
        search.setPlaceholderText(tr("tabs_page.catalogs.search"))
        search.setProperty(cw.FOCUS, "shop_search")
        self.found = ct.catalog(tr, self.session, self.kind)
        shops = ct.sellers(tr, self.session, self.found)
        who = popups.Combo()
        who.addItem(tr("creation.seller_all"), "")
        for sid, name in shops:
            who.addItem(name, sid)
        if who.findData(self.seller) < 0:
            self.seller = ""
        who.setCurrentIndex(who.findData(self.seller))
        who.setProperty(cw.FOCUS, "seller")
        who.activated.connect(lambda _=0: self._seller(who.currentData()))
        if any(self.common(sid) for sid, _n in shops):
            who.setToolTip(gear_data.shop_rules(tr))
        who.setVisible(bool(shops))
        lay.addWidget(cw.flow(kind, who, search, cw.button(tr("creation.own_entry"), self.own, focus="own_thing")))
        self.list = QVBoxLayout()
        lay.addLayout(self.list)
        search.textChanged.connect(self._searched)
        self.fill()
        return box

    def _kind(self, kind):
        self.kind = kind
        QTimer.singleShot(0, self, self.refresh)

    def _seller(self, seller):
        self.seller = seller or ""
        self.fill()

    def common(self, seller):
        return self.tr("choice.shop." + seller) != "choice.shop." + seller

    def _searched(self, text):
        self.text = text
        self.fill()

    def fill(self):
        tr, text = self.tr, self.text.strip().casefold()
        cw.clear(self.list)
        found = [t for t in self.found if text in t.name.casefold() and self.seller in ("", t.seller)]
        for n, thing in enumerate(found[:SHOWN]):
            self.list.addWidget(self.row(n, thing))
        if len(found) > SHOWN:
            self.list.addWidget(cw.label(tr("creation.more_found", n=len(found) - SHOWN), "muted"))

    def weight(self, thing):
        """The square of light / medium / heavy behind the numbers (package 87B B-1.5)."""
        if not thing.mark:
            return []
        toks, side = ui_icons.tokens(self.win, self.session)
        out = QLabel()
        out.setPixmap(ui_icons.pixmap(thing.mark, toks, side))
        out.setToolTip(icons.word(self.tr, thing.mark))
        return [out]

    def row(self, n, thing):
        tr = self.tr
        out = QWidget()
        lay = QVBoxLayout(out)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        parts = [cw.label(thing.name, "row_label", False)]
        if thing.seller and self.common(thing.seller):
            parts.append(cw.label(self.tr("choice.shop." + thing.seller), "muted", False))
        if thing.numbers:
            parts.append(cw.label(thing.numbers, "muted", False))
        parts += self.weight(thing)
        if thing.price is not None:
            parts.append(cw.button(tr("creation.buy_for", n=self.money(thing.price)),
                                   lambda: self.take("catalog_buy", thing), focus="buy%d" % n))
        parts.append(gb.button(tr, self.win, self.session, lambda: self.give(thing), focus="add%d" % n))
        lay.addWidget(cw.flow(*parts))
        if thing.warning:
            lay.addWidget(cw.flow(cw.label("%s %s" % (cp.KINDS["signs"]["warning"], thing.warning), "warning", False),
                                  cw.button(tr("creation.to_training"), self.to_training, focus="train%d" % n)))
        if thing.short:
            lay.addWidget(cw.label(thing.short, "muted"))
        return out

    def take(self, command, thing):
        got = weapon_ask.strength(self.win, ui_data.take_params(self.session, thing.kind, thing.eid))
        return self.run(command, **got) if got else None

    def give(self, thing):
        got = weapon_ask.strength(self.win, ui_data.take_params(self.session, thing.kind, thing.eid))
        return self.send("gift", do="catalog_buy", params=got) if got else None

    def to_training(self):
        self.win.go(3)
        self.win.pages[3].show_tile("weapons")

    def own(self):
        from wp.ui.create_dialog import open_chooser
        return open_chooser(self.win, self.kind, take=True)
