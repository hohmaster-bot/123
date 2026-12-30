"""The fields "the button puts a status on" (package 99, stage 4 point 1; wp/model/press_status.py): on whom, the name, the rounds, the
effects, the text. No name = no status."""
from PySide6.QtWidgets import QFormLayout, QLineEdit, QSpinBox, QWidget

from wp.ui import popups
from wp.ui.create_boxes import EffectsBox

MANY = 1000                            # the spin box range (UI, not a rule)
WHOM = ("", "others")


class PressStatusBox(QWidget):
    field = "use_status"

    def __init__(self, win, value):
        super().__init__()
        tr, self.old = win.tr, dict(value or {})
        form = self.form = QFormLayout(self)
        form.setContentsMargins(0, 0, 0, 0)
        form.setRowWrapPolicy(QFormLayout.WrapLongRows)
        self.name = QLineEdit(str(self.old.get("name") or ""))
        self.name.setPlaceholderText(tr("press_status.none"))
        self.whom = popups.Combo()
        for w in WHOM:
            self.whom.addItem(tr("press_status.whom." + (w or "self")), w)
        self.whom.setCurrentIndex(max(0, self.whom.findData(self.old.get("whom") or "")))
        self.rounds = QSpinBox()
        self.rounds.setRange(0, MANY)
        self.rounds.setSpecialValueText(tr("special.form.until_ended"))
        self.rounds.setValue(int(self.old.get("rounds") or 0))
        self.effects = EffectsBox(win, "effects", self.old.get("effects") or (), tr("press_status.title"))
        self.text = QLineEdit(str(self.old.get("text") or ""))
        for key, w in (("name", self.name), ("whom", self.whom), ("rounds", self.rounds), ("effects", self.effects), ("text", self.text)):
            form.addRow(tr("press_status." + key), w)
        self.whom.currentIndexChanged.connect(lambda _=0: self.sync())
        self.sync()

    def sync(self):
        """Somebody else: his numbers are not the hero's, only the text and the timer."""
        self.form.setRowVisible(self.effects, self.whom.currentData() == "")

    def value(self):
        name = self.name.text().strip()
        if not name:
            return {self.field: None}
        out = dict(self.old, name=name, whom=self.whom.currentData(), rounds=self.rounds.value(), text=self.text.text().strip(),
                   effects=self.effects.value()["effects"] if self.whom.currentData() == "" else [])
        return {self.field: {k: v for k, v in out.items() if v not in ("", 0, [], None)}}
