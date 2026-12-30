"""The window "Rule set and brands" (package 102, B9 [OWNER 30 Dec 05:00]): the menu "Rules" and "Brands" of "Narrative" open the same one. At the left
the rule set of the hero with its mechanics as ticks and numbers, at the right the brands: what they give, how many of their things he has, "Change",
"+ Brand". One window over what exists: the rule sets of the catalog, ui/org_cards.py, the form of an own brand."""
from PySide6.QtWidgets import QCheckBox, QDialog, QGridLayout, QHBoxLayout, QScrollArea, QSpinBox, QVBoxLayout, QWidget

from wp.app import org_data
from wp.app import ui_data
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui import creation_widgets as cw
from wp.ui import popups
from wp.ui.dialog_size import SizedDialog
from wp.ui.org_cards import OrgCards

KIND, SWITCH, MOST = "mechanics", "switch:", 99


class _Page:
    """What the cards of the brands ask their page for."""

    def __init__(self, window):
        self.window, self.block = window, window
        self.win = window.win

    def run(self, command, **params):
        return self.window.run(command, **params)


class RulesBrands(SizedDialog, QDialog):
    LEAST = (900, 560)

    def __init__(self, win):
        super().__init__(win)
        self.win, self.session = win, win.session
        self.setWindowTitle(win.tr("rules_brands.title"))
        row = QHBoxLayout(self)
        left = QWidget()
        self.left = QVBoxLayout(left)
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setWidget(left)
        row.addWidget(area, 1)
        right = QVBoxLayout()
        self.brands_head = cw.label(win.tr("ns.life.brands"), "title")
        self.brands_note = cw.label("", "muted")
        self.cards = OrgCards(_Page(self))
        right.addWidget(self.brands_head)
        right.addWidget(self.brands_note)
        right.addWidget(self.cards, 1)
        row.addLayout(right, 1)
        self.message = cw.label("", "message")
        self.ticks, self.numbers = {}, {}
        self.reload()
        self.follow = lambda _topics: self.isVisible() and self.reload()
        self.session.subscribe(self.follow)
        self.setup_size(win, "rules_brands")

    def run(self, command, **params):
        r = self.session.dispatch(command, **params)
        cp.say(self.message, "" if r.ok else i18n.text_for(r, self.win.lang()), cp.ERROR)
        self.reload()
        return r

    def reload(self):
        ch = self.session.character
        if ch is None:
            return
        self.left.removeWidget(self.message)
        self.message.setParent(None)
        cw.clear(self.left)
        self._rules(ch)
        self.left.addWidget(self.message)
        self.message.show()
        self.left.addStretch(1)
        shown = org_data.shown(self.session)
        self.brands_note.setText(self.win.tr("rules_brands.brands_note" if shown else "rules_brands.no_brands"))
        self.cards.setVisible(shown)
        if shown:
            self.cards.show_data(self.win.tr, self.session)

    # ------------------------------------------------------------ the rule set
    def _rules(self, ch):
        tr = self.win.tr
        entry = ui_data.catalog_entry(self.session, KIND, ch.mechanics.mid) or {}
        self.left.addWidget(cw.label(tr("rules_brands.set"), "title"))
        box = self.box = popups.Combo()
        for e in ui_data.catalog_all(self.session, KIND):
            box.addItem(str(e.get("name") or e["id"]), e["id"])
        box.setCurrentIndex(max(0, box.findData(ch.mechanics.mid)))
        box.activated.connect(lambda _i=0: self.choose(box.currentData()))
        self.left.addWidget(box)
        self.left.addWidget(cw.label(tr("rules_brands.set_note"), "muted"))
        grid = QGridLayout()
        grid.setColumnStretch(0, 1)
        self.ticks, self.numbers = {}, {}
        have = {e.target: e for e in ch.mechanics.effects}
        for n, x in enumerate(entry.get("effects") or ()):
            target = x["target"]
            name = tr("mechanic." + target.replace(SWITCH, ""))
            if target.startswith(SWITCH):
                tick = self.ticks[target] = QCheckBox(name)
                tick.setChecked(target in have)
                tick.toggled.connect(lambda on, t=target: self.run("set_mechanic", target=t, on=on, entry=entry))
                grid.addWidget(tick, n, 0, 1, 2)
            else:
                spin = self.numbers[target] = QSpinBox()
                spin.setRange(0, MOST)
                spin.setKeyboardTracking(False)
                spin.setValue(int(have[target].value) if target in have else 0)
                spin.valueChanged.connect(lambda v, t=target: self.run("set_mechanic", target=t, value=v, entry=entry))
                grid.addWidget(cw.label(name), n, 0)
                grid.addWidget(spin, n, 1)
        self.left.addLayout(grid)
        if not entry.get("effects"):
            self.left.addWidget(cw.label(tr("rules_brands.nothing"), "muted"))

    def choose(self, mid):
        if mid == self.session.character.mechanics.mid:
            return None
        return self.run("catalog_add", kind=KIND, entry=ui_data.catalog_entry(self.session, KIND, mid))

    def done(self, result):
        self.session.unsubscribe(self.follow) if hasattr(self.session, "unsubscribe") else None
        super().done(result)


def open_window(win):
    if win.session.character is None:
        return None
    dlg = win.rules_window = RulesBrands(win)
    if not win.quiet:
        dlg.show()
        dlg.raise_()
    return dlg
