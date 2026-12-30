"""The damage window, one for the whole program (package 73, UI/DESIGN_SYSTEM.md 10.3).

Simple form (the first one): a number, Enter = one hit without a type; the field is empty again, the next Enter is the
next hit (its own pain). Complex form (the button or Ctrl+Enter): one hit = several rows, a row = a number and up to three
tags (a damage type / a stat and the kind of its loss). Under both: what the hit WILL do (a dry run of the same command)
and what reduction works in which row; the gear shows the reductions that fit this hit, an unticked one does not work.
The first row says where the hit goes (package 94): the hero, the balance, a weapon in the hands, the shield, the armor
(wp/app/hit_where.py); for anything but the hero one number is enough. The window stays open until Esc or "Done". Rows and words: wp/app/hit_data.py. One hit = one command take_hit.
"""
from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
                               QVBoxLayout, QWidget)

from wp.app import hit_data as hd
from wp.app import hit_where as hw
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui import popups
from wp.ui.dialog_size import SizedDialog
from wp.ui.flow_layout import FlowLayout, flow_policy

SIMPLE, COMPLEX = "damage", "damage_complex"       # the dialog ids: each form keeps its own size
FIRST_ROWS = 3                         # rows of a fresh complex form (the owner's example has three)
MAX_ROWS = 12
LINES = 2                              # lines of the grid per row: the fields, then what worked in the row
NUMBER_WIDTH = 72                      # px of a number field
TAG_CHARS = 16                         # the width of a tag list in letters
RESULT_LINES = 4                       # lines kept free for the result, so that the window does not jump


def number_field(maximum, hint):
    f = QLineEdit()
    f.setValidator(QIntValidator(0, int(maximum), f))
    f.setPlaceholderText(hint)
    f.setAlignment(Qt.AlignRight)
    f.setMinimumWidth(NUMBER_WIDTH)
    return f


class TagBox(popups.Combo):
    """One tag of a row: typed (the list narrows) or picked."""

    def __init__(self, tr):
        super().__init__()
        self.setEditable(True)
        self.setInsertPolicy(QComboBox.NoInsert)
        self.addItem(tr("hit.tag.none"), "")
        for _group, tags in hd.tag_groups():
            self.insertSeparator(self.count())
            for t in tags:
                self.addItem(hd.tag_name(tr, t), t)
        self.completer().setFilterMode(Qt.MatchContains)
        self.setMinimumContentsLength(TAG_CHARS)
        self.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)

    def tag(self):
        """The id of the shown text; a half-typed word = None (the window says so)."""
        text = self.currentText().strip()
        i = self.findText(text, Qt.MatchFixedString) if text else 0
        return self.itemData(i) if i >= 0 else None

    def set_tag(self, tag):
        self.setCurrentIndex(max(0, self.findData(tag)))


class DamageWindow(SizedDialog, QDialog):
    def __init__(self, win, maximum, report=None, where=hw.HERO):
        super().__init__(win)
        self.win, self.session, self.tr, self.maximum = win, win.session, win.tr, maximum
        self.report = report               # report(result): the block that opened it shows warnings and refusals too
        self.skip, self.checks, self.rows, self.complex, self.result_ = set(), {}, [], False, None
        self.lines = []                    # per row: what worked in it
        tr = self.tr
        self.setWindowTitle(tr("resources.button.take_damage"))
        self.where = hw.HERO
        lay = QVBoxLayout(self)
        lay.addWidget(self._where_row(tr))
        lay.addWidget(self._simple_page(tr))
        lay.addWidget(self._complex_page(tr))
        self.total = QLabel()
        self.total.setWordWrap(True)
        self.total.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.total.setMinimumHeight(self.total.fontMetrics().lineSpacing() * RESULT_LINES)
        self.half = [self._half_box(name) for name in hd.halves(self.session)]     # package 87C: in both forms
        for box in self.half:
            lay.addWidget(box)
        lay.addWidget(self.total, 1)
        self.gear = QPushButton(tr("hit.gear"))
        self.gear.setToolTip(tr("hit.gear.tip"))
        self.gear.setCheckable(True)
        self.gear.toggled.connect(lambda _on: self._show_gear())
        self.gear_box = QWidget()
        self.gear_lines = QVBoxLayout(self.gear_box)
        self.gear_lines.setContentsMargins(0, 0, 0, 0)
        self.gear_none = QLabel(tr("hit.gear.none"))
        self.gear_none.setObjectName("muted")
        self.gear_none.setWordWrap(True)
        self.gear_lines.addWidget(self.gear_none)
        lay.addWidget(self.gear, 0, Qt.AlignLeft)
        lay.addWidget(self.gear_box)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        lay.addWidget(self.message)
        bar = QHBoxLayout()
        self.form_button = QPushButton()
        self.form_button.setToolTip(tr("hit.form.tip"))
        self.form_button.clicked.connect(lambda: self.set_complex(not self.complex))
        self.apply_button = cp.by_key(QPushButton(tr("hit.apply")), "apply", small=False)
        self.apply_button.clicked.connect(self.apply)
        self.done_button = QPushButton(tr("hit.close"))
        self.done_button.clicked.connect(self.accept)
        bar.addWidget(self.form_button)
        bar.addStretch(1)
        bar.addWidget(self.apply_button)
        bar.addWidget(self.done_button)
        lay.addLayout(bar)
        for b in (self.gear, self.form_button, self.apply_button, self.done_button, self.more):
            b.setAutoDefault(False)        # Enter is one thing here: the hit (keyPressEvent)
        self._show_form()
        self.setup_size(win, SIMPLE)
        if where != hw.HERO:
            self.set_where(where)
        self.amount.setFocus()

    # ------------------------------------------------------------ where the hit goes
    def _where_row(self, tr):
        box = QWidget()
        row = FlowLayout(box)
        flow_policy(box)
        row.addWidget(QLabel(tr("hit.where")))
        self.places = {}
        for place, name in hw.places(self.session):
            b = self.places[place] = QPushButton(name or tr("hit.where.balance" if place == hw.BALANCE else "hit.where.hero"))
            b.setToolTip(tr("hit.where.tip.%s" % ("thing" if name else place or "hero")))
            cp.kind(b, cp.SEGMENT)
            b.setCheckable(True)
            b.setChecked(place == self.where)
            b.setAutoDefault(False)
            b.clicked.connect(lambda _=False, p=place: self.set_where(p))
            row.addWidget(b)
        return box

    def set_where(self, place):
        """Another target; a thing and the balance take one number, so the simple form is enough."""
        self.where = place if place in self.places else hw.HERO
        if self.where != hw.HERO and self.complex:
            self.set_complex(False)
        for p, b in self.places.items():
            b.setChecked(p == self.where)
        hero = self.where == hw.HERO
        self.form_button.setEnabled(hero)
        self.hint.setVisible(hero)
        self.typed_hint.setVisible(hero and hd.has_reductions(self.session))
        for box in self.half:
            box.setVisible(hero)
        self.preview()
        self.amount.setFocus()

    def _number(self):
        return int(self.amount.text() or 0)

    def _half_box(self, name):
        box = QCheckBox(self.tr("hit.half", name=name))
        box.setToolTip(self.tr("hit.half.tip"))
        box.toggled.connect(lambda _on: self.preview())
        return box

    def halved(self):
        return any(box.isChecked() for box in self.half)

    # ------------------------------------------------------------ the two forms
    def _simple_page(self, tr):
        self.simple = QWidget()
        lay = QVBoxLayout(self.simple)
        lay.setContentsMargins(0, 0, 0, 0)
        row = QHBoxLayout()
        row.addWidget(QLabel(tr("hit.amount")))
        self.amount = number_field(self.maximum, "0")
        self.amount.textChanged.connect(lambda _t: self.preview())
        row.addWidget(self.amount, 1)
        lay.addLayout(row)
        self.hint = QLabel(tr("hit.simple_hint"))
        self.hint.setObjectName("muted")
        self.hint.setWordWrap(True)
        lay.addWidget(self.hint)
        self.typed_hint = QLabel(tr("hit.typed_hint"))      # the sheet has reductions: a hit without a type passes them
        self.typed_hint.setObjectName("muted")
        self.typed_hint.setWordWrap(True)
        self.typed_hint.setVisible(hd.has_reductions(self.session))
        lay.addWidget(self.typed_hint)
        return self.simple

    def _complex_page(self, tr):
        self.parts = QWidget()
        lay = QVBoxLayout(self.parts)
        lay.setContentsMargins(0, 0, 0, 0)
        hint = QLabel(tr("hit.complex_hint"))
        hint.setObjectName("muted")
        hint.setWordWrap(True)
        lay.addWidget(hint)
        self.grid = QGridLayout()
        lay.addLayout(self.grid)
        low = QHBoxLayout()
        self.more = QPushButton(tr("hit.add_row"))
        self.more.clicked.connect(self.add_row)
        low.addWidget(self.more)
        low.addStretch(1)
        lay.addLayout(low)
        line = QHBoxLayout()
        line.addWidget(QLabel(tr("ability_hit.note")))
        self.note = QLineEdit()
        self.note.setPlaceholderText(tr("ability_hit.note_hint"))
        self.note.setToolTip(tr("hit.note.tip"))
        line.addWidget(self.note, 1)
        lay.addLayout(line)
        for _ in range(FIRST_ROWS):
            self.add_row()
        return self.parts

    def add_row(self):
        """One more row: the number, three tags; under them what worked in this row."""
        if len(self.rows) >= MAX_ROWS:
            return None
        i = len(self.rows)
        n = number_field(self.maximum, "0")
        tags = [TagBox(self.tr) for _ in range(hd.TAGS_IN_ROW)]
        how = QLabel()
        how.setObjectName("muted")
        how.setWordWrap(True)
        how.hide()
        n.textChanged.connect(lambda _t: self.preview())
        self.grid.addWidget(n, LINES * i, 0)
        for k, t in enumerate(tags):
            t.currentTextChanged.connect(lambda _t: self.preview())
            self.grid.addWidget(t, LINES * i, 1 + k)
            self.grid.setColumnStretch(1 + k, 1)
        self.grid.addWidget(how, LINES * i + 1, 0, 1, 1 + len(tags))
        self.rows.append((n, tags, how))
        self.lines.append(how)
        if len(self.rows) >= MAX_ROWS:
            self.more.setEnabled(False)
        return self.rows[-1]

    def set_row(self, i, amount, *tags):
        """Fill the row i (the other windows that open a ready hit, and the tests)."""
        while len(self.rows) <= i:
            self.add_row()
        n, boxes, _how = self.rows[i]
        n.setText(str(amount))
        for k, box in enumerate(boxes):
            box.set_tag(tags[k] if k < len(tags) else "")

    def set_complex(self, on):
        """The other form; a typed number goes along."""
        if on == self.complex:
            return
        self.remember()
        if on and self.amount.text() and not any(n.text() for n, _t, _h in self.rows):
            self.rows[0][0].setText(self.amount.text())
        self.complex = on
        self._show_form()
        self.dialog_id = COMPLEX if on else SIMPLE
        self.fit()
        (self.rows[0][0] if on else self.amount).setFocus()

    def _show_form(self):
        self.simple.setVisible(not self.complex)
        self.parts.setVisible(self.complex)
        self.gear.setVisible(self.complex)
        self.form_button.setText(self.tr("hit.form.simple" if self.complex else "hit.form.complex"))
        self._show_gear()
        self.preview()

    def _show_gear(self):
        self.gear_box.setVisible(self.complex and self.gear.isChecked())

    # ------------------------------------------------------------ what the hit will do
    def raws(self):
        if not self.complex:
            return ((self.amount.text(),),)
        return tuple((n.text(),) + tuple(t.tag() for t in tags) for n, tags, _how in self.rows)

    def hit_rows(self):
        raws = self.raws()
        if any(None in r for r in raws):
            raise hd.TagError("hit.tag_unknown")
        return hd.rows_of(raws)

    def skipped(self):
        return tuple(sorted(self.skip)) if self.complex else ()

    def preview(self):
        """The result of the hit before it happens; the reductions of the gear follow the types of the rows."""
        if not hasattr(self, "form_button"):
            return None                        # still being built
        for _n, _t, how in self.rows:
            how.hide()
        if self.where != hw.HERO:
            n, refusal, words = self._number(), None, self.tr("hit.total.empty")
            if n:
                words, refusal = hw.preview(self.session, self.tr, self.where, n)
                words = i18n.text_for(refusal, self.win.lang()) if refusal is not None else "\n".join([self.tr("hit.total"), words])
            cp.state(self.total, "")
            self.total.setText(words)
            cp.grey(self.apply_button, bool(n) and refusal is None, "no_amount")
            return None
        try:
            rows = self.hit_rows()
        except hd.TagError as e:
            self.total.setText(self.tr(e.key))
            cp.state(self.total, cp.ERROR)
            cp.grey(self.apply_button, False, "wrong_text")
            return None
        cp.state(self.total, "")
        o = hd.offer(self.session, self.tr, rows, self.skipped(), self.note.text().strip(), self.halved())
        for i, text in zip(hd.filled(self.raws()) if self.complex else (), o.rows):
            self.lines[i].setText(text)
            self.lines[i].setVisible(bool(text))
        if o.refusal is not None:
            text = i18n.text_for(o.refusal, self.win.lang())
        else:
            text = "\n".join([self.tr("hit.total")] + [t for _id, t in o.totals]) if rows else self.tr("hit.total.empty")
        self.total.setText(text)
        cp.grey(self.apply_button, bool(rows) and o.refusal is None, "no_amount")
        self._checks(o.reductions)
        return o

    def _grow(self):
        """The window follows its content (a line of a row, a tick more): it grows, it never shrinks under the hand."""
        if getattr(self, "fitted", None) is None:
            return
        need = self.layout().totalHeightForWidth(self.width())
        if need > self.height():
            own = (self.width(), self.height()) == self.fitted
            self.resize(self.width(), need)
            if own:
                self.fitted = (self.width(), self.height())     # not the size the player chose

    def event(self, e):
        """A line shown or hidden inside asks for a new layout: the window takes the height it needs then."""
        out = super().event(e)
        if e.type() == QEvent.LayoutRequest:
            self._grow()
        return out

    def _checks(self, reductions):
        """The gear: one tick per reduction that fits a type of these rows."""
        have = dict(reductions)
        for key in [k for k in self.checks if k not in have]:
            box = self.checks.pop(key)
            box.hide()
            box.hide()
            box.setParent(None)
            box.deleteLater()
        for key, value in have.items():
            box = self.checks.get(key)
            if box is None:
                box = self.checks[key] = QCheckBox()
                box.setChecked(key not in self.skip)
                box.toggled.connect(lambda on, k=key: self.use(k, on))
                self.gear_lines.addWidget(box)
            box.setText(hd.reduction_text(self.tr, key, value))
            box.setToolTip(hd.reduction_tip(self.session, key))
        self.gear_none.setVisible(not have)

    def use(self, key, on):
        """Tick = the reduction works in this hit, no tick = it does not."""
        (self.skip.discard if on else self.skip.add)(key)
        self.preview()

    # ------------------------------------------------------------ the hit
    def apply(self):
        """One hit = one command = one line of the journal and one undo; then the form is empty for the next one."""
        if self.where != hw.HERO:
            return self._apply_there()
        try:
            rows = self.hit_rows()
        except hd.TagError:
            return None
        if not rows:
            return None
        params = dict(rows=rows, skip=self.skipped(), **({"half": True} if self.halved() else {}))
        if self.complex and self.note.text().strip():
            params["note"] = self.note.text().strip()
        r = self.result_ = self.session.dispatch(hd.COMMAND, **params)
        if not r.ok:
            cp.say(self.message, i18n.text_for(r, self.win.lang()), cp.ERROR)
            return r
        if self.report is not None:
            self.report(r, rows)
        cp.say(self.message, hd.hit_text(self.tr, rows, vars(r.info["report"])), cp.SUCCESS)
        self.clear()
        return r

    def _apply_there(self):
        n = self._number()
        if not n:
            return None
        words, _refusal = hw.preview(self.session, self.tr, self.where, n)
        command, params = hw.command(self.session, self.where, n)
        r = self.result_ = self.session.dispatch(command, **params)
        if not r.ok:
            cp.say(self.message, i18n.text_for(r, self.win.lang()), cp.ERROR)
            return r
        cp.say(self.message, words, cp.SUCCESS)
        if self.where not in dict(hw.places(self.session)):        # the thing broke for good
            self.places[self.where].setEnabled(False)
            self.set_where(hw.HERO)
        self.clear()
        return r

    def clear(self):
        self.skip = set()                      # a skipped reduction is the choice of one hit
        for box in self.checks.values():
            box.blockSignals(True)
            box.setChecked(True)
            box.blockSignals(False)
        for box in self.half:                  # one hit, like the skipped reductions
            box.setChecked(False)
        self.amount.clear()
        self.note.clear()
        for n, tags, _how in self.rows:
            n.clear()
            for t in tags:
                t.set_tag("")
        self.preview()
        (self.rows[0][0] if self.complex else self.amount).setFocus()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            if event.modifiers() & Qt.ControlModifier:
                self.set_complex(not self.complex)
            else:
                self.apply()
            event.accept()
            return
        super().keyPressEvent(event)           # Esc closes


def open_damage(win, maximum, report=None, rows=(), where=hw.HERO):
    """rows: ((number, tag, ...), ...) = the complex form, filled; where = the target chosen at once."""
    dlg = DamageWindow(win, maximum, report, where)
    if rows:
        dlg.set_complex(True)
        for i, (n, *tags) in enumerate(rows):
            dlg.set_row(i, n, *tags)
    if not win.quiet:
        dlg.open()
    return dlg
