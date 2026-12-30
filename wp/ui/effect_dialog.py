"""The effect editor dialog (package 38 P5, owner decision 9; ARCH decision D37; wp/app/effect_editor.py).

Opened from the entry editors (the Feats, Inventory, Injuries and Training tabs: the "Effects" button) and from the
catalog window. Character mode: a carrier chooser (every feat / race ability, item, status, quirk, training, injury)
and, for an item, the tab (not activated / activated); catalog mode: one catalog entry. The list of effects; the form
of one effect: the target (a search field over the view effect_targets, const:<id> included), the value or formula,
add or replace, the condition, the scope, the situational note, the bonus type; buttons Add / Change / Remove.
Character carriers change only through commands (journal, undo); a catalog entry is saved to its user file with its
module tag. Invalid input is never saved: the refusal text shows instead.
"""
from PySide6.QtWidgets import (QCheckBox, QDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget, QVBoxLayout)

from wp.app import condition_words as cw
from wp.app import effect_editor as ee
from wp.app import effect_targets as etg
from wp.app import effect_text as et
from wp.app import form_words
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui import popups
from wp.ui.condition_box import ConditionBox
from wp.ui.grow_box import GrowBox
from wp.ui.ns_button import Word
from wp.ui.dialog_size import SizedDialog

MODES = ("add", "replace")
SCOPES = ("", "melee", "ranged", "natural", "melee_natural")
OPS = ("add", "change", "remove")
HITS = 6                               # lines of the list of what was found (UI)


class EffectDialog(SizedDialog, QDialog):
    def __init__(self, win, catalog=None, collection="", oid="", draft=None):
        super().__init__(draft if draft is not None else win)
        self.draft = draft                     # package 79b: a list not saved yet (.rows, .field, .title)
        self.win, self.session, self.catalog = win, win.session, catalog       # catalog = (kind, eid) or None
        lay = QVBoxLayout(self)
        top = QHBoxLayout()
        self.carrier = popups.Combo()
        self.carrier.currentIndexChanged.connect(lambda _=0: self.reload())
        self.field = popups.Combo()
        self.field.currentIndexChanged.connect(lambda _=0: self._list())     # noqa: E731
        top.addWidget(self.carrier, 1)
        top.addWidget(self.field)
        lay.addLayout(top)
        self.list = QListWidget()
        self.list.currentRowChanged.connect(self._pick)
        lay.addWidget(self.list, 1)
        form = QFormLayout()
        self.labels = {}
        self.search = QLineEdit()
        self.search.textChanged.connect(self._filter)
        self.target = popups.Combo()
        self.target.setEditable(True)
        self.value, self.condition, self.situational = GrowBox(win), ConditionBox(win.tr, win.session), QLineEdit()
        self.hits = QListWidget()              # package 99: several fit = they are shown, none is taken silently
        self.hits.setMaximumHeight(self.hits.fontMetrics().lineSpacing() * HITS + self.hits.frameWidth() + self.hits.frameWidth())
        self.hits.itemClicked.connect(lambda it: self.choose_hit(self.hits.row(it)))
        self.hits.itemActivated.connect(lambda it: self.choose_hit(self.hits.row(it)))
        self.hits.hide()
        self.numbers = QCheckBox()             # the numbers of the rules (const:<id>) only on request
        self.numbers.toggled.connect(lambda _on: self._filter(self.search.text()))
        self.mode, self.scope, self.btype = popups.Combo(), popups.Combo(), popups.Combo()
        for box, items in ((self.mode, MODES), (self.scope, SCOPES), (self.btype, ee.BTYPES)):
            for x in items:
                box.addItem(x, x)              # their words: retranslate
        for key, w in (("search", self.search), ("target", self.target), ("value", self.value), ("mode", self.mode),
                       ("condition", self.condition), ("scope", self.scope), ("situational", self.situational),
                       ("btype", self.btype)):
            lab = QLabel()
            self.labels[key] = lab
            form.addRow(lab, w)
            if key == "search":
                form.addRow("", self.numbers)
                form.addRow("", self.hits)
        self.stacks = QCheckBox()              # package 74: only a DR adds up with the others (Q115)
        form.addRow("", self.stacks)
        self.target.editTextChanged.connect(self._for_target)
        lay.addLayout(form)
        bar = QHBoxLayout()
        self.buttons = {}
        for op in OPS:
            b = Word("", op)
            b.clicked.connect(lambda _=False, o=op: self.act(o))
            self.buttons[op] = b
            bar.addWidget(b)
        bar.addStretch(1)
        lay.addLayout(bar)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        lay.addWidget(self.message)
        self.offers = etg.offers(self.session, win.tr, consts=True)        # package 77: in words, the families by member
        self.effects = ()
        self._fill_carriers(collection, oid)
        self._filter("")                   # package 77: the list of targets is full before a search too
        self.target.setEditText("")
        self.retranslate()
        self.setup_size(win, "effect_editor")

    def tr(self, key, **params):
        return self.win.tr(key, **params)

    # ------------------------------------------------------------ carriers, fields, list
    def _fill_carriers(self, collection, oid):
        self.carrier.blockSignals(True)
        self.carrier.clear()
        if self.draft is not None:
            self.carrier.addItem(self.draft.title, ("draft",))
            self.carrier.setVisible(False)
        elif self.catalog is not None:
            kind, eid = self.catalog
            self.carrier.addItem("%s: %s" % (self.tr("catalog.kind." + kind), form_words.entry_name(self.session, kind, eid,
                                                                                                    self.win.lang())),
                                 ("catalog", kind, eid))
        else:
            for coll, cid, name, _fields in ee.carriers(self.session):
                self.carrier.addItem("%s: %s" % (self.tr("effects.kind." + coll), name), (coll, cid))
            here = [i for i in range(self.carrier.count()) if tuple(self.carrier.itemData(i)) == (collection, oid)]
            if here:                       # package 77: findData finds no pair of texts, the first carrier was shown instead
                self.carrier.setCurrentIndex(here[0])
        self.carrier.blockSignals(False)
        self.reload()

    def source(self):
        return self.carrier.currentData()

    def fields(self):
        s = self.source()
        if s is None:
            return ()
        if s[0] == "draft":
            return (self.draft.field,)
        if s[0] == "catalog":
            return ee.CATALOG_KINDS.get(s[1], ("effects",))
        return next((f for c, _k, f in ee.CHARACTER if c == s[0]), ("effects",))

    def reload(self):
        keep = self.field.currentData()
        self.field.blockSignals(True)
        self.field.clear()
        for f in self.fields():
            self.field.addItem(self.tr("effects.field." + f), f)
        if keep is not None and self.field.findData(keep) >= 0:
            self.field.setCurrentIndex(self.field.findData(keep))
        self.field.blockSignals(False)
        self.field.setVisible(len(self.fields()) > 1)
        self._list()

    def _list(self, keep=-1):
        s, field = self.source(), self.field.currentData() or "effects"
        if s is None:
            self.effects = ()
        elif s[0] == "draft":
            self.effects = ee.draft_effects(self.draft.rows)
        elif s[0] == "catalog":
            _c, kind, eid = s
            self.effects = ee.catalog_effects(self.session, kind, eid, field)
        else:
            self.effects = ee.effects(self.session, s[0], s[1], field)
        self.list.blockSignals(True)
        self.list.clear()
        for e in self.effects:
            self.list.addItem(self.describe(e))
        if 0 <= keep < len(self.effects):
            self.list.setCurrentRow(keep)          # the edited row stays selected (its form stays as typed)
        self.list.blockSignals(False)

    def describe(self, e):
        parts = [et.effect(self.tr, self.session.character, e)]
        if e.condition:
            parts.append("[%s]" % cw.words(self.tr, self.session.character, e.condition))
        if e.scope:
            parts.append(self.tr("effects.scope." + e.scope))
        if e.situational:
            parts.append("(%s)" % e.situational)
        return " ".join(parts)

    def _filter(self, text):
        """The list of the targets that fit; the one that is sure goes into the field, several are shown to choose from."""
        current = self.target.currentText()
        offered = self.offers if self.numbers.isChecked() else tuple(x for x in self.offers if not x[0].startswith(etg.CONST))
        self.found, sure = etg.find(offered, text)
        self.target.clear()
        for x, words in self.found:
            self.target.addItem(words, x)
        self.target.setEditText(sure[1] if sure is not None else current)
        self.hits.clear()
        self.hits.addItems([words for _x, words in self.found])
        self.hits.setVisible(bool(str(text or "").strip()) and len(self.found) > 1)

    def choose_hit(self, i):
        """A press on a line of the list: that target."""
        if 0 <= i < len(self.found):
            self.target.setEditText(self.found[i][1])
            self.hits.setCurrentRow(i)

    def _for_target(self, text):
        """The tick "adds up" of a DR and of temporary HP; the way to write what goes through a DR, and the dice of temporary HP."""
        target = etg.id_of(self.offers, text)
        self.stacks.setVisible(target in (ee.DR, ee.TEMP_HP))
        self.value.setPlaceholderText(self.tr({ee.DR: "effects.dr_hint", ee.TEMP_HP: "effects.temp_hint"}[target])
                                      if target in (ee.DR, ee.TEMP_HP) else "")

    def _pick(self, row):
        if not 0 <= row < len(self.effects):
            return
        e = self.effects[row]
        self.target.setEditText(etg.words_of(self.offers, e.target))
        self.value.setText(ee.form_of(e)["value"])
        self.stacks.setChecked(e.stacks)
        self.mode.setCurrentIndex(MODES.index("replace" if e.note == "replace" else "add"))
        self.condition.setText(e.condition)
        self.scope.setCurrentIndex(max(0, self.scope.findData(e.scope)))
        self.situational.setText(e.situational)
        self.btype.setCurrentIndex(max(0, self.btype.findData(e.btype)))

    def form(self):
        return {"target": etg.id_of(self.offers, self.target.currentText()), "value": self.value.text(),
                "mode": self.mode.currentData(), "condition": self.condition.text(), "scope": self.scope.currentData(),
                "situational": self.situational.text(), "btype": self.btype.currentData(),
                "stacks": self.stacks.isChecked()}

    def set_form(self, **values):
        """Tests and the pages: fill the form fields by name."""
        if "target" in values:
            self.target.setEditText(values["target"])
        if "stacks" in values:
            self.stacks.setChecked(bool(values["stacks"]))
        for key, w in (("value", self.value), ("condition", self.condition), ("situational", self.situational)):
            if key in values:
                w.setText(str(values[key]))
        for key, box in (("mode", self.mode), ("scope", self.scope), ("btype", self.btype)):
            if key in values:
                box.setCurrentIndex(max(0, box.findData(values[key])))

    # ------------------------------------------------------------ actions
    def act(self, op):
        s, field, row = self.source(), self.field.currentData() or "effects", self.list.currentRow()
        if s is None or (op != "add" and row < 0):
            return None
        if s[0] == "draft":
            r, rows = ee.draft_apply(self.draft.rows, op, row, self.form())
            self.draft.set_rows(rows)
        elif s[0] == "catalog":
            _c, kind, eid = s
            r = ee.catalog_apply(self.session, kind, eid, op, row, self.form(), field)
        else:
            r = ee.apply(self.session, op, s[0], s[1], row, self.form(), field)
        cp.say(self.message, "" if r.ok else i18n.text_for(r, self.win.lang()), cp.ERROR)
        self._list(len(self.effects) if op == "add" and r.ok else (row if op != "remove" else -1))
        return r

    def retranslate(self):
        tr = self.tr
        self.setWindowTitle(tr("effects.title"))
        for key, lab in self.labels.items():
            lab.setText(tr("effects.form." + key))
        self.condition.retranslate(tr)
        self.value.retranslate(tr)
        self.numbers.setText(tr("effects.form.numbers"))
        self.stacks.setText(tr("effects.form.stacks"))
        self.stacks.setToolTip(tr("effects.form.stacks_tip"))
        self._for_target(self.target.currentText())
        for op, b in self.buttons.items():
            b.setText(tr("effects." + op))
        for i, m in enumerate(MODES):
            self.mode.setItemText(i, tr("effects.mode." + m))
        for i, sc in enumerate(SCOPES):
            self.scope.setItemText(i, tr("effects.scope." + (sc or "all")))
        for i, b in enumerate(ee.BTYPES):
            self.btype.setItemText(i, tr("btype." + b))


def open_effects(win, catalog=None, collection="", oid=""):
    dlg = EffectDialog(win, catalog, collection, oid)
    win.effect_dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg
