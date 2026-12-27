"""The form of a creature (package 89A A2): a new one and "Edit". Every number is a text: a number or a formula of the owner
("level + 3", "int_mod"), said in the hover. The lists (attacks, skills, ways of moving, abilities ...) are rows with a "+"
and a cross. What the player did not touch is not sent, so a card of an ability follows it further."""
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QFormLayout, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
                               QPlainTextEdit, QPushButton, QScrollArea, QVBoxLayout, QWidget)

from wp.app import creature_view as cv
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui.dialog_size import SizedDialog
from wp.ui.flow_layout import FlowLayout, flow_policy

TEXT, LONG, CHECK, CHOICE, WHOLE = "text", "long", "check", "choice", "whole"
SHORT, WIDE = 6, 16                    # letters seen in a field (UI)
NOTE_LINES = 3
KINDS = ("melee", "ranged")
NUMBERS = ("hp_max", "actions", "reactions", "rounds", "balance")
DEFENCE = ("touch", "flat_footed", "cmd")
# a list: its field, its columns (key, sort, wide)
LISTS = (
    ("attacks", (("name", TEXT, True), ("bonus", TEXT, False), ("damage", TEXT, True), ("dtype", CHOICE, False),
                 ("kind", CHOICE, False), ("actions", WHOLE, False), ("touch", CHECK, False), ("save", CHOICE, False),
                 ("dc", TEXT, False), ("crit_range", WHOLE, False), ("crit_mult", WHOLE, False), ("note", TEXT, True))),
    ("skills", (("name", TEXT, True), ("bonus", TEXT, False))),
    ("speeds", (("name", TEXT, True), ("value", TEXT, False))),
    ("abilities", (("name", TEXT, True), ("text", TEXT, True), ("charges", WHOLE, False))),
    ("defences", (("name", TEXT, True), ("value", TEXT, True))),
    ("offences", (("name", TEXT, True), ("value", TEXT, True))),
)
CHOICES = {"kind": KINDS, "save": ("",) + cv.SAVES, "dtype": ("",) + cv.damage_types()}
WORDS = {"kind": "creature.kind.", "save": "number.", "dtype": "damage_type."}
START = {"attacks": {"kind": "melee", "actions": 1}}


def edit(text, wide=False):
    w = QLineEdit(str(text))
    w.setMinimumWidth(w.fontMetrics().averageCharWidth() * (WIDE if wide else SHORT) + w.fontMetrics().height())
    return w


class Row(QWidget):
    """One row of a list: its fields with small words over them, the cross. data = the stored dict; only the touched keys change."""

    def __init__(self, box, tr, field, columns, data):
        super().__init__()
        self.data, self.fields, self.first = dict(data), {}, {}
        lay = FlowLayout(self)
        flow_policy(self)
        for key, sort, wide in columns:
            cell = QWidget()
            col = QVBoxLayout(cell)
            col.setContentsMargins(0, 0, 0, 0)
            word = QLabel(tr("creature.f.%s.%s" % (field, key)))
            word.setObjectName("muted")
            value = self.data.get(key, "")
            if sort == CHECK:
                w = QCheckBox()
                w.setChecked(bool(value))
            elif sort == CHOICE:
                w = QComboBox()
                for c in CHOICES[key]:
                    w.addItem(tr(WORDS[key] + c) if c else "-", c)
                w.setCurrentIndex(max(0, w.findData(value)))
            else:
                w = edit("" if sort == WHOLE and not value else value, wide)
            w.setToolTip(tr("creature.formula_tip") if sort == TEXT and not wide else "")
            col.addWidget(word)
            col.addWidget(w)
            lay.addWidget(cell)
            self.fields[key], self.first[key] = (sort, w), self.read(sort, w)
        cross = cp.by_key(QPushButton("\u2715"), "effect_drop")
        cross.setToolTip(tr("creature.row_drop"))
        cross.clicked.connect(lambda _=False: box.drop(self))
        lay.addWidget(cross)

    @staticmethod
    def read(sort, w):
        if sort == CHECK:
            return w.isChecked()
        if sort == CHOICE:
            return w.currentData()
        text = w.text().strip()
        return int(text or 0) if sort == WHOLE else text

    def value(self):
        out = dict(self.data)
        for key, (sort, w) in self.fields.items():
            v = self.read(sort, w)
            if v != self.first[key]:
                out[key] = v
        return out


class Rows(QWidget):
    def __init__(self, tr, field, columns, rows):
        super().__init__()
        self.tr_, self.field, self.columns, self.rows = tr, field, columns, []
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.plus = cp.by_key(QPushButton(tr("creature.add." + field)), "add")
        self.plus.clicked.connect(lambda _=False: self.add(dict(START.get(field, {}))))
        self.lay.addWidget(self.plus)
        for r in rows:
            self.add(r)

    def add(self, data):
        row = Row(self, self.tr_, self.field, self.columns, data)
        self.rows.append(row)
        self.lay.insertWidget(self.lay.count() - 1, row)
        return row

    def drop(self, row):
        self.rows.remove(row)
        row.hide()
        self.lay.removeWidget(row)
        row.deleteLater()

    def value(self):
        """Rows without a word in them are not kept."""
        out = [r.value() for r in self.rows]
        return [d for d in out if any(str(d.get(k) or "").strip() for k in ("name", "text", "value", "bonus", "damage"))]


class CreatureForm(SizedDialog, QDialog):
    LEAST = (720, 620)

    def __init__(self, win, run, cid="", session=None):
        super().__init__(win if win.isVisible() else None)
        self.win, self.cid, self.session = win, cid, session or win.session
        self.run_ = run or self.session.dispatch
        self.old = cv.entry(self.session, cid)
        tr, e = win.tr, self.old
        if not win.isVisible():                # Lite: no window over it gives the look
            self.setStyleSheet(getattr(win, "qss", ""))
        self.setWindowTitle(tr("creature.edit_title", name=e["name"]) if cid else tr("creature.new"))
        lay = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        inner.setObjectName("list_inner")
        form = QFormLayout(inner)
        form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        scroll.setWidget(inner)
        lay.addWidget(scroll, 1)
        self.name = edit(e["name"], True)
        form.addRow(tr("creature.f.name"), self.name)
        self.companion = QCheckBox(tr("creature.companion_tip"))
        self.companion.setChecked(e.get("tier") == cv.COMPANION)
        form.addRow(tr("creature.companion"), self.companion)
        self.plain = {}
        self._line(form, "creature.group.main", NUMBERS + ("bab", "cmb", "cr"))
        cells = QWidget()
        grid = QGridLayout(cells)
        grid.setContentsMargins(0, 0, 0, 0)
        self.ac, self.cells = edit(e.get("ac", "")), {}
        for i, c in enumerate(cv.CELLS):
            w = self.ac if not c else edit(dict(e.get("ac_cells", {})).get(c, ""))
            w.setToolTip(tr("ac_cell." + c) + "\n" + tr("creature.cell_tip") if c else tr("creature.ac_tip"))
            if c:
                self.cells[c] = w
            grid.addWidget(w, i // 3, i % 3)
        form.addRow(tr("creature.group.ac"), cells)
        self._line(form, "creature.group.defence", DEFENCE)
        self.plain["flat_footed"].setToolTip(tr("creature.flat_tip") + "\n" + tr("creature.formula_tip"))
        self.loses = QCheckBox(tr("creature.loses_dex_tip"))
        self.loses.setChecked(bool(e.get("loses_dex", True)))
        form.addRow(tr("creature.f.loses_dex"), self.loses)
        self.saves = self._map(form, "creature.group.saves", "saves", cv.SAVES, "number.")
        self.scores = self._map(form, "creature.group.stats", "stats", cv.SCORES, "stat.")
        self.lists = {}
        for field, columns in LISTS:
            rows = e.get(field, ())
            if field == "speeds":
                rows = [{"name": cv.speed_name(tr, k), "value": v} for k, v in dict(rows or {}).items()]
            if field == "abilities":
                rows = [dict(a, charges=(a.get("usage") or {}).get("charges", 0)) for a in rows]
            self.lists[field] = Rows(tr, field, columns, rows)
            form.addRow(tr("creature.group." + field), self.lists[field])
        self.notes = QPlainTextEdit(e.get("notes", ""))
        self.notes.setFixedHeight(int(self.notes.fontMetrics().lineSpacing() * (NOTE_LINES + 1)))
        form.addRow(tr("creature.f.notes"), self.notes)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        lay.addWidget(self.message)
        bar = QHBoxLayout()
        bar.addStretch(1)
        self.ok = cp.by_key(QPushButton(tr("form.save")), "apply", small=False)
        self.ok.clicked.connect(self.save)
        self.cancel = QPushButton(tr("form.cancel"))
        self.cancel.clicked.connect(self.reject)
        bar.addWidget(self.ok)
        bar.addWidget(self.cancel)
        lay.addLayout(bar)
        self.setup_size(win, "creature_form")

    def _fields(self, form, title, names, words, texts):
        box = QWidget()
        lay = FlowLayout(box)
        flow_policy(box)
        out = {}
        for n in names:
            cell = QWidget()
            col = QHBoxLayout(cell)
            col.setContentsMargins(0, 0, 0, 0)
            w = out[n] = edit(texts(n))
            w.setToolTip(self.win.tr("creature.formula_tip"))
            col.addWidget(QLabel(self.win.tr(words + n)))
            col.addWidget(w)
            lay.addWidget(cell)
        form.addRow(self.win.tr(title), box)
        return out

    def _line(self, form, title, names):
        def text(n):
            v = self.old.get(n, "")
            return "" if v is None or (n == "rounds" and not v) else v
        self.plain.update(self._fields(form, title, names, "creature.f.", text))
        for n in ("cr", "actions", "reactions"):
            if n in names:
                self.plain[n].setToolTip(self.win.tr("creature.%s_tip" % n))

    def _map(self, form, title, field, names, words):
        have = dict(self.old.get(field, {}))
        return self._fields(form, title, names, words, lambda n: have.get(n, ""))

    # ------------------------------------------------------------ what it sends
    def values(self):
        """Every field in its stored form; ValueError when a whole number is not one."""
        def filled(d):
            return {k: w.text().strip() for k, w in d.items() if w.text().strip()}
        out = {"name": self.name.text().strip(), "tier": cv.COMPANION if self.companion.isChecked() else "simple",
               "ac": self.ac.text().strip() or "10", "ac_cells": filled(self.cells), "saves": filled(self.saves),
               "loses_dex": self.loses.isChecked(), "stats": filled(self.scores), "notes": self.notes.toPlainText()}
        for k, w in self.plain.items():
            out[k] = w.text().strip()
        out["hp_max"] = out["hp_max"] or "0"
        out["rounds"] = int(out["rounds"] or 0)
        for k in ("actions", "reactions"):
            out[k] = int(out[k]) if out[k] else None
        for field, rows in self.lists.items():
            got = rows.value()
            if field == "speeds":
                got = {cv.speed_key(self.win.tr, d["name"]): d["value"] for d in got if d.get("value")}
            if field == "abilities":
                got = [self._ability(d) for d in got]
            out[field] = got
        return out

    @staticmethod
    def _ability(d):
        n = int(d.pop("charges", 0) or 0)
        usage = dict(d.pop("usage", None) or {"recharge": "long_rest"})
        return dict(d, usage=dict(usage, charges=n)) if n else d

    def changed(self):
        """Only what differs from what stood there ("" and nothing are the same)."""
        was = dict({"loses_dex": True}, **self.old)      # package 91: a card says it only when it is off
        return {k: v for k, v in self.values().items() if v != was.get(k) and (v or was.get(k))}

    def save(self):
        try:
            fields = self.changed()
        except ValueError:
            cp.say(self.message, self.win.tr("creature.whole_needed"), cp.ERROR)
            return None
        if self.cid:
            if not fields:
                self.accept()
                return None
            r = self.run_("edit_creature", cid=self.cid, fields=fields)
        else:
            r = self.run_("create_creature", fields=dict(self.old, **fields))
        if not r.ok:
            cp.say(self.message, i18n.text_for(r, self.win.lang()), cp.ERROR)
            return r
        self.accept()
        return r


def open_creature_form(win, run=None, cid="", session=None):
    dlg = win.creature_form = CreatureForm(win, run, cid, session)
    if not win.quiet:
        dlg.open()
    return dlg
