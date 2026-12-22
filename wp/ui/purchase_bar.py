"""The training purchases row of the Training tab (package 41 P5, owner decision 1; normal play, not the editor
mode): a list of every purchase with a command (wp/app/purchases.py), its choice (a stat, a skill, a weapon, a
language, a seed or a typed name), the price (a dry run of the command) and Buy, greyed with the refusal on hover.
"""
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QLineEdit, QPushButton, QWidget

from wp.app import purchases as pu
from wp.i18n import i18n
from wp.ui import components as cp


class PurchaseBar(QWidget):
    def __init__(self, page):
        super().__init__()
        self.page, self._tr = page, None
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.what = QComboBox()
        for x in pu.items():
            self.what.addItem(x["id"], x["id"])
        self.what.currentIndexChanged.connect(lambda _=0: self.fill_choices())
        self.choice = QComboBox()
        self.choice.currentIndexChanged.connect(lambda _=0: self.update_offer())
        self.text = QLineEdit()
        self.text.textChanged.connect(lambda _t: self.update_offer())
        self.price = QLabel()
        self.button = cp.by_key(QPushButton(), "buy")
        self.button.clicked.connect(self.buy)
        for w in (self.what, self.choice, self.text):
            lay.addWidget(w)
        lay.addWidget(self.price, 1)
        lay.addWidget(self.button)

    def session(self):
        return self.page.session

    def show_data(self, tr):
        self._tr = tr
        for i, x in enumerate(pu.items()):
            self.what.setItemText(i, tr("purchase." + x["id"]))
        self.button.setText(tr("purchase.buy"))
        self.text.setPlaceholderText(tr("purchase.name"))
        self.fill_choices()

    def pid(self):
        return self.what.currentData()

    def fill_choices(self):
        s = self.session()
        if s is None or s.character is None or self._tr is None:
            return
        keep = self.choice.currentData()
        ch = pu.choices(s, self.pid())
        self.choice.blockSignals(True)
        self.choice.clear()
        for value, text in ch or ():
            self.choice.addItem(self._tr("stat." + value) if pu.item(self.pid()).get("choices") == "stats" else text,
                                value)
        i = self.choice.findData(keep)
        self.choice.setCurrentIndex(max(i, 0))
        self.choice.blockSignals(False)
        self.choice.setVisible(bool(ch))
        self.text.setVisible(ch is None)
        self.update_offer()

    def value(self):
        ch = pu.choices(self.session(), self.pid())
        if ch is None:
            return self.text.text().strip()
        return self.choice.currentData() or ""

    def update_offer(self):
        s = self.session()
        if s is None or s.character is None or self._tr is None:
            return None
        price, refusal = pu.offer(s, self.pid(), self.value())
        lang = self.page.block.win.lang() if self.page.block.win is not None else i18n.BASE
        self.price.setText(self._tr("purchase.price", n=price) if price is not None else "")
        short = 0 if price is None else price - s.character.training
        cp.state(self.price, cp.WARNING if short > 0 else "")          # package 79b: the price is always said
        self.price.setToolTip(self._tr("catalog_col.missing", n=short) if short > 0 else "")
        self.button.setEnabled(refusal is None)
        self.button.setToolTip(i18n.text_for(refusal, lang) if refusal is not None else "")
        return price, refusal

    def buy(self):
        r = self.page.run(self.pid(), **pu.params(self.pid(), self.value(), self.session()))
        self.fill_choices()
        return r

    def choose(self, pid, value=""):
        """Tests: pick a purchase and its choice / typed name."""
        self.what.setCurrentIndex(self.what.findData(pid))
        if pu.choices(self.session(), pid) is None:
            self.text.setText(value)
        elif value:
            self.choice.setCurrentIndex(self.choice.findData(value))
        return self.update_offer()
