"""The full list of a tile (package 82 B4c): name, one short line, price, "Buy"; too expensive stays visible with its
reason; a search over more than 15 rows; names the player types himself; the form of an own entry."""
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QCheckBox, QHBoxLayout, QLineEdit, QSpinBox, QVBoxLayout, QWidget

from wp.app import creation_offers as co
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui import creation_abilities
from wp.ui import creation_specials
from wp.ui import creation_widgets as cw
from wp.ui import creation_gift as gb

SEARCH_FROM, SHOWN = 15, 60            # a search from so many rows; the rows shown at once (UI)
CIRCLE_MAX = 9                         # input limit of the circle of a typed spell (UI)


class AddView(QWidget):
    def __init__(self, win, tile, on_done):
        super().__init__()
        self.win, self.tile = win, tile
        tr = win.tr
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        box, inner = cw.frame()
        lay.addWidget(box)
        head = QHBoxLayout()
        head.addWidget(cw.label(tr("creation.add." + tile), "block_title"), 1)
        self.ready = cw.button(tr("creation.ready"), on_done, kind=cp.PRIMARY, small=False, focus="ready")
        head.addWidget(self.ready)
        inner.addLayout(head)
        for spec in co.NAMED.get(tile, ()):
            inner.addWidget(self.named(*spec))
        if tile == "abilities":        # package 83 A8: an ability of the class written by hand
            inner.addWidget(cw.flow(cw.button(tr("creation.own_entry"), lambda: creation_abilities.open_form(win),
                                              focus="own_entry")))
        if tile == "feats":            # package 83 C: an own special attack
            creation_specials.block(win, inner)
        if tile in co.OWN_KINDS:
            inner.addWidget(cw.flow(cw.button(tr("creation.own_entry"), lambda: self.own(co.OWN_KINDS[tile]),
                                              focus="own_entry")))
        self.offers = co.offers(tr, win.session, tile)
        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("tabs_page.catalogs.search"))
        self.search.setProperty(cw.FOCUS, "search")
        self.search.setText(win.searches.get(tile, ""))
        self.search.textChanged.connect(self._searched)
        self.search.setVisible(len(self.offers) > SEARCH_FROM)
        inner.addWidget(self.search)
        self.list = QVBoxLayout()
        inner.addLayout(self.list)
        self.fill()

    def _searched(self, text):
        self.win.searches[self.tile] = text
        self.fill()

    def shown(self):
        text = self.search.text().strip().casefold()
        found = [o for o in self.offers if text in (o.name + " " + o.short).casefold()]
        if not text:
            return found
        names = [o.name.casefold() for o in found]      # package 90: "Sleep" stood under the texts with the word sleep
        order = sorted(range(len(found)), key=lambda i: (names[i] != text, not names[i].startswith(text), text not in names[i]))
        return [found[i] for i in order]

    def fill(self):
        tr = self.win.tr
        cw.clear(self.list)
        found = self.shown()
        for n, offer in enumerate(found[:SHOWN]):
            self.list.addWidget(self.row(n, offer))
        if len(found) > SHOWN:
            self.list.addWidget(cw.label(tr("creation.more_found", n=len(found) - SHOWN), "muted"))
        if not found and co.BUILDERS[self.tile] and self.tile not in co.NAMED:
            self.list.addWidget(cw.label(tr("creation.nothing"), "muted"))

    def row(self, n, offer):
        tr, session = self.win.tr, self.win.session
        params = offer.params()
        if params is None:
            return cw.label(offer.name)
        probe = dict(params, sub="?") if offer.ask else params
        price, refusal = co.check(session, offer.command, probe)
        out = QWidget()
        lay = QVBoxLayout(out)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        if offer.free:
            text = tr("creation.add_free")
        else:
            text = tr("creation.buy") if price is None else tr("creation.buy_for", n=price)
        b = cw.button(text, lambda: self.take(offer), focus="offer%d" % n, enabled=refusal is None)
        parts = [cw.label(offer.name, "row_label", False)] + ([] if offer.given else [b])
        if not offer.free:             # package 87B: a skill costs nothing here, its ranks are given on its row
            no = co.gift_refusal(session, offer.command, probe)
            parts.append(gb.button(tr, self.win, session, lambda: self.give(offer),
                                   "" if no is None else i18n.text_for(no, self.win.lang()), "give%d" % n))
        lay.addWidget(cw.flow(*parts))
        if refusal is not None and not offer.given:      # its own wrapped line: a long reason never widens the page
            lay.addWidget(cw.label(i18n.text_for(refusal, self.win.lang()), "muted"))
        if offer.short:
            lay.addWidget(cw.label(offer.short, "muted"))
        return out

    def take(self, offer):
        params = offer.params()
        if offer.ask:
            name = self.win.ask_text(offer.name, self.win.tr("creation.sub_name"))
            if not (name or "").strip():
                return None
            params = dict(params, **{offer.ask: name.strip()})
        return self.run(offer.command, params)

    def give(self, offer):
        return self.run("gift", {"do": offer.command, "params": offer.params()})

    def run(self, command, params):
        return self.win.pages[self.win.step].send(command, **params)

    def named(self, title, button, command, key):
        tr = self.win.tr
        field = QLineEdit()
        field.setPlaceholderText(tr(title))
        field.setProperty(cw.FOCUS, "named_" + command)
        self.name_field = field
        extra = []
        circle = native = None
        if command == "learn_spell":
            circle = QSpinBox()
            circle.setRange(0, CIRCLE_MAX)
            circle.setValue(1)
            extra = [cw.label(tr("creation.circle_word"), "", False), circle]
        if command == "buy_language":
            native = QCheckBox(tr("creation.native"))
            extra = [native]

        def go(give=False):
            if not field.text().strip():
                return
            params = {key: field.text().strip()}
            if circle is not None:
                params["circle"] = circle.value()
            if native is not None:
                params["native"] = native.isChecked()
            self.run(*(("gift", {"do": command, "params": params}) if give else (command, params)))

        field.returnPressed.connect(lambda: QTimer.singleShot(0, self, go))
        return cw.flow(field, *extra, cw.button(tr(button), go, focus="named_go_" + command),
                       gb.button(tr, self.win, self.win.session, lambda: go(True), focus="named_give_" + command))

    def own(self, kind):
        """The forms of the program for an own entry: it goes to the own catalog and is taken at once."""
        from wp.ui.create_dialog import open_chooser
        dlg = open_chooser(self.win, kind, take=True)
        return dlg
