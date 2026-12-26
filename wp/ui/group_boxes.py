"""Package 79b part B: what a weapon group / combat style brings, in the creation window (RULES/combat.md "What a combat
STYLE can give"): the list of maneuvers with a small form for one maneuver, the list of stances. Resources are the
ordinary table "pools". Every box gives value() -> {catalog entry field: rows}."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout, QLabel,
                               QLineEdit, QListWidget, QListWidgetItem, QMenu, QPlainTextEdit, QPushButton, QScrollArea, QSpinBox,
                               QVBoxLayout, QWidget)

from wp.app import create as cr
from wp.app import effect_editor as ee
from wp.app import effect_text as et
from wp.app import press_data as pd
from wp.app import special_form as sf
from wp.ui import components as cp
from wp.ui import create_boxes as cb
from wp.ui.dialog_size import SizedDialog
from wp.ui.dialogs import _Base
from wp.ui.special_fields import SpecialFields

TEXT_ROWS = 4                           # the height of a text field in lines (UI, not a rule)
LIST_ROWS = 6                           # how many rows a list shows before it scrolls (UI, not a rule)
FIRST_LEVEL = 1
PRICE = ("spirit", "bp", "mana", "balance")   # what a stance can be paid with
PRICE_MAX = 9999                        # the widest number of a price field (UI, not a rule)


def _text_edit(text):
    box = QPlainTextEdit(str(text or ""))
    box.setTabChangesFocus(True)
    box.setFixedHeight(box.fontMetrics().lineSpacing() * TEXT_ROWS)
    return box


class StanceForm(_Base):
    """One stance: the name, the text, its effects (a maneuver adds its level and numbers). OK hands the row back."""
    title_key = "create.stance.title"
    text_key = "text"

    def __init__(self, win, row, done, title=""):
        tr = win.tr
        super().__init__(win, title or tr(self.title_key), tr)
        self.win, self.row, self.done_row = win, dict(row or {}), done
        self.name = QLineEdit(str(self.row.get("name", "")))
        self.form.addRow(tr("create.row.name"), self.name)
        self.text = _text_edit(self.row.get(self.text_key, ""))
        self.form.addRow(tr("create.row.text"), self.text)
        self.more(tr)
        self.effects = cb.EffectsBox(win, "effects", self.row.get("effects", ()), tr("create.row.effects"))
        self.form.addRow(tr("create.row.effects"), self.effects)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.form.addRow(self.message)
        self.setup_size(win, "group_row")

    def more(self, tr):
        price = {str(d.get("resource")): int(d.get("amount", 0)) for d in self.row.get("price") or ()}
        line = QHBoxLayout()
        self.price = {}
        for key in PRICE:                  # package 83 D2: what taking the stance costs, one of them
            spin = self.price[key] = QSpinBox()
            spin.setMaximum(PRICE_MAX)
            spin.setValue(price.get(key, 0))
            line.addWidget(QLabel(tr("resource." + key)))
            line.addWidget(spin)
        line.addStretch(1)
        holder = QWidget()
        line.setContentsMargins(0, 0, 0, 0)
        holder.setLayout(line)
        self.form.addRow(tr("create.stance.price"), holder)

    def values(self):
        out = dict(self.row, name=self.name.text().strip())
        out[self.text_key] = self.text.toPlainText().strip()
        out["effects"] = self.effects.value()["effects"]
        price = [{"resource": k, "amount": s.value()} for k, s in self.price.items() if s.value()]
        price += [d for d in self.row.get("price") or () if d.get("resource") not in self.price]
        if price or "price" in out:
            out["price"] = price
        return out

    def accept(self):
        if not self.name.text().strip():
            cp.say(self.message, self.tr_("form.name_needed"), cp.ERROR)
            return
        if self.done_row(self.values()) is False:
            return
        super().accept()


def _until_box(tr, row):
    """Package 85: from this level the row is offered no more (an improved one replaced it)."""
    box = QComboBox()
    box.addItem(tr("create.row.until_never"), 0)
    for n in range(1, cr.GROUP_LEVELS + 1):
        box.addItem(tr("mastery.level.%d" % n), n)
    box.setCurrentIndex(max(0, box.findData(int(row.get("until_level", 0)))))
    return box


def _until_kept(row, until):
    out = dict(row, until_level=until)
    if not until:
        del out["until_level"]
    return out


class ManeuverForm(SizedDialog, QDialog):
    """One special attack or maneuver of a style (package 83 C4): the level and the fields of a special attack. OK hands
    the row of the catalog entry back."""

    def __init__(self, win, row, done, title="", group=""):
        super().__init__(win)
        tr = self.tr_ = win.tr
        self.win, self.row, self.done_row = win, dict(row or {}), done
        self.setWindowTitle(title or tr("create.maneuver.title"))
        outer = QVBoxLayout(self)
        area, page = QScrollArea(), QWidget()
        area.setWidgetResizable(True)
        area.setFrameShape(QScrollArea.NoFrame)
        area.setWidget(page)
        outer.addWidget(area, 1)
        lay = QVBoxLayout(page)
        form = QFormLayout()
        lay.addLayout(form)
        self.name = QLineEdit(str(self.row.get("name", "")))
        form.addRow(tr("create.row.name"), self.name)
        self.level = QComboBox()
        self.level.addItem(tr("create.maneuver.at_once"), 0)
        for n in range(1, cr.GROUP_LEVELS + 1):
            self.level.addItem(tr("mastery.level.%d" % n), n)
        self.level.setCurrentIndex(max(0, self.level.findData(int(self.row.get("level", 0)))))
        form.addRow(tr("create.maneuver.level"), self.level)
        self.until = _until_box(tr, self.row)
        form.addRow(tr("create.row.until"), self.until)
        data = dict(self.row)
        data["with"] = dict(self.row.get("special") or {}).get("with_what") or ("unarmed" if self.row.get("unarmed") else "")
        self.fields = SpecialFields(win, form, data, sf.row_choices(win.session, tr, group, self.row))
        lay.addWidget(self.fields.more)
        lay.addStretch(1)
        self.message = QLabel()
        self.message.setObjectName("message")
        outer.addWidget(self.message)
        box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        box.button(QDialogButtonBox.Ok).setText(tr("dialog.ok"))
        box.button(QDialogButtonBox.Cancel).setText(tr("dialog.cancel"))
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        outer.addWidget(box)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        gap = lay.contentsMargins().left() + lay.contentsMargins().right()
        area.setMinimumWidth(max(page.sizeHint().width(), self.fields.more.body.sizeHint().width() + gap)
                             + area.verticalScrollBar().sizeHint().width())
        self.setup_size(win, "group_row")

    def values(self):
        return _until_kept(sf.row_of(self.row, self.name.text().strip(), self.level.currentData(),
                                     self.fields.value()), self.until.currentData())

    def accept(self):
        if not self.name.text().strip():
            cp.say(self.message, self.tr_("special.form.name_needed"), cp.ERROR)
            return
        if self.done_row(self.values()) is False:
            return
        super().accept()


class LineForm(SizedDialog, QDialog):
    """One line of a level of a style (package 83 D1): it works by itself from its level. OK hands the row back."""

    def __init__(self, win, row, done, group=""):
        super().__init__(win)
        tr = self.tr_ = win.tr
        self.win, self.row, self.done_row = win, dict(row or {}), done
        self.setWindowTitle(tr("create.line.title"))
        outer = QVBoxLayout(self)
        form = QFormLayout()
        outer.addLayout(form)
        self.name = QLineEdit(str(self.row.get("name", "")))
        form.addRow(tr("create.row.name"), self.name)
        self.level = QComboBox()
        self.level.addItem(tr("create.maneuver.at_once"), 0)
        for n in range(1, cr.GROUP_LEVELS + 1):
            self.level.addItem(tr("mastery.level.%d" % n), n)
        self.level.setCurrentIndex(max(0, self.level.findData(int(self.row.get("level", FIRST_LEVEL)))))
        form.addRow(tr("create.maneuver.level"), self.level)
        self.until = _until_box(tr, self.row)
        form.addRow(tr("create.row.until"), self.until)
        self.kinds = QPushButton()
        menu = QMenu(self.kinds)
        have = tuple(self.row.get("kinds") or ())
        self.kind_actions = {}
        for key, name in sf.kind_choices(win.session, group) or ():
            act = self.kind_actions[key] = menu.addAction(name)
            act.setCheckable(True)
            act.setChecked(key in have)
            act.toggled.connect(lambda _=False: self.show_kinds())
        self.kinds.setMenu(menu)
        self.kinds.setEnabled(bool(self.kind_actions))
        self.show_kinds()
        form.addRow(tr("create.line.kinds"), self.kinds)
        self.stance_only = QCheckBox(tr("create.line.stance_only"))
        self.stance_only.setChecked(bool(self.row.get("stance_only")))
        form.addRow("", self.stance_only)
        self.stance_free = QCheckBox(tr("create.line.stance_free"))
        self.stance_free.setChecked(bool(self.row.get("stance_free")))
        form.addRow("", self.stance_free)
        self.text = _text_edit(self.row.get("text", ""))
        form.addRow(tr("create.row.text"), self.text)
        self.effects = cb.EffectsBox(win, "effects", self.row.get("effects", ()), tr("create.row.effects"))
        form.addRow(tr("create.row.effects"), self.effects)
        first = (tuple(self.row.get("triggers") or ()) or ({},))[0]
        self.event = QComboBox()
        self.event.addItem(tr("create.line.no_event"), "")
        for event in pd.trigger_events():
            self.event.addItem(tr("choice.event." + event), event)
        self.event.setCurrentIndex(max(0, self.event.findData(first.get("event", ""))))
        form.addRow(tr("create.line.event"), self.event)
        self.remind = QLineEdit(str(first.get("text", "")))
        self.remind.setPlaceholderText(tr("create.line.remind_hint"))
        form.addRow(tr("create.line.remind"), self.remind)
        outer.addStretch(1)
        self.message = QLabel()
        self.message.setObjectName("message")
        outer.addWidget(self.message)
        box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        box.button(QDialogButtonBox.Ok).setText(tr("dialog.ok"))
        box.button(QDialogButtonBox.Cancel).setText(tr("dialog.cancel"))
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        outer.addWidget(box)
        self.setup_size(win, "group_row")

    def show_kinds(self):
        chosen = [a.text() for a in self.kind_actions.values() if a.isChecked()]
        self.kinds.setText(", ".join(chosen) or self.tr_("special.form.all_kinds"))

    def values(self):
        out = dict(self.row, name=self.name.text().strip(), level=self.level.currentData(),
                   text=self.text.toPlainText().strip(), effects=self.effects.value()["effects"],
                   stance_only=self.stance_only.isChecked(), stance_free=self.stance_free.isChecked())
        kinds = [k for k, a in self.kind_actions.items() if a.isChecked()]
        kinds += [k for k in self.row.get("kinds") or () if k not in self.kind_actions]
        out["kinds"] = kinds
        rows = [dict(t) for t in self.row.get("triggers") or ()]
        event = self.event.currentData()
        if event:
            head = dict(rows[0] if rows else {}, tid=(rows[0].get("tid") if rows else "") or "t1", event=event,
                        text=self.remind.text().strip() or out["text"] or out["name"])
            rows = [head] + rows[1:]
        else:
            rows = rows[1:]
        out["triggers"] = rows
        return _until_kept(out, self.until.currentData())

    def accept(self):
        if not self.name.text().strip():
            cp.say(self.message, self.tr_("form.name_needed"), cp.ERROR)
            return
        if self.done_row(self.values()) is False:
            return
        super().accept()


class RowsBox(QWidget):
    """A list of rows with add / change / remove; the rows are kept until the entry is saved."""
    field, form_class, add_key = "", None, ""

    def __init__(self, win, rows):
        super().__init__()
        self.win = win
        self.rows = [dict(r) for r in rows or ()]
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.list = QListWidget()
        self.list.itemDoubleClicked.connect(lambda _=None: self.change())
        lay.addWidget(self.list)
        bar = QHBoxLayout()
        self.add_button = cp.by_key(QPushButton(win.tr(self.add_key)), "add")
        self.change_button = cp.by_key(QPushButton(win.tr("create.row.change")), "change")
        self.remove_button = cp.by_key(QPushButton(win.tr("create.row.remove")), "delete")
        for button, fn in ((self.add_button, self.add), (self.change_button, self.change),
                           (self.remove_button, self.remove)):
            button.clicked.connect(lambda _=False, f=fn: f())
            bar.addWidget(button)
        bar.addStretch(1)
        lay.addLayout(bar)
        self.dialog = None
        self.show_rows()

    def line(self, row):
        parts = [str(row.get("name", ""))]
        effects = [et.effect(self.win.tr, self.win.session.character, e) for e in ee.draft_effects(row.get("effects", ()))]
        return parts + effects

    def show_rows(self):
        self.list.clear()
        for row in self.rows:
            self.list.addItem("; ".join(x for x in self.line(row) if x))
        shown = min(max(len(self.rows), 1), LIST_ROWS)
        self.list.setFixedHeight(self.list.fontMetrics().height() * (shown + 1) + self.list.frameWidth() + self.list.frameWidth())
        self.change_button.setEnabled(bool(self.rows))
        self.remove_button.setEnabled(bool(self.rows))

    def _open(self, row, done):
        self.dialog = self.form_class(self.win, row, done)
        if not self.win.quiet:
            self.dialog.open()
        return self.dialog

    def add(self):
        return self._open({}, self._append)

    def _append(self, row):
        self.rows.append(row)
        self.show_rows()

    def current(self):
        i = self.list.currentRow()
        return i if 0 <= i < len(self.rows) else 0 if self.rows else -1

    def change(self):
        i = self.current()
        if i < 0:
            return None

        def put(row):
            self.rows[i] = row
            self.show_rows()
        return self._open(self.rows[i], put)

    def remove(self):
        i = self.current()
        if i >= 0:
            del self.rows[i]
            self.show_rows()

    def value(self):
        return {self.field: [dict(r) for r in self.rows]}


class ManeuversBox(RowsBox):
    """The techniques of a group in parts (package 84): "General", then one part for each weapon that has its own."""
    field, form_class, add_key = "granted_maneuvers", ManeuverForm, "create.maneuver.add"
    group = ""                             # the id of the style when it is saved already
    add_menu = None

    def kinds(self):
        """(id, name) of the weapons of the group; a kind a technique names is always there."""
        got = []                           # a group not saved yet has no weapon
        if self.group and self.win.session.character is not None:
            got = list(sf.kind_choices(self.win.session, self.group))
        known = {k for k, _n in got}
        for row in self.rows:
            for kind in only_kinds(row):
                if kind not in known:
                    known.add(kind)
                    got.append((kind, sf.kind_name(self.win.session, kind)))
        return tuple(got)

    def parts(self):
        """((head, (row numbers)), ...): the general ones, then each weapon that has some."""
        out = [(self.win.tr("create.maneuver.general"), tuple(i for i, r in enumerate(self.rows) if not only_kinds(r)))]
        for kind, name in self.kinds():
            out.append((name, tuple(i for i, r in enumerate(self.rows) if kind in only_kinds(r))))
        return tuple((head, rows) for head, rows in out if rows)

    def show_rows(self):
        self.list.clear()
        for head, rows in self.parts():
            title = QListWidgetItem(head)
            title.setFlags(Qt.ItemIsEnabled)
            font = title.font()
            font.setBold(True)
            title.setFont(font)
            title.setData(Qt.UserRole, -1)
            self.list.addItem(title)
            for i in rows:
                item = QListWidgetItem("    " + "; ".join(x for x in self.line(self.rows[i]) if x))
                item.setData(Qt.UserRole, i)
                self.list.addItem(item)
        shown = min(max(self.list.count(), 1), LIST_ROWS)
        self.list.setFixedHeight(self.list.fontMetrics().height() * (shown + 1) + self.list.frameWidth()
                                 + self.list.frameWidth())
        self.change_button.setEnabled(bool(self.rows))
        self.remove_button.setEnabled(bool(self.rows))

    def current(self):
        item = self.list.currentItem()
        i = -1 if item is None else item.data(Qt.UserRole)
        return i if i >= 0 else 0 if self.rows else -1

    def add(self, kind=None):
        """Asks first: for every weapon of the group, or for which one. kind: "" = every one, an id = that one."""
        kinds = self.kinds()
        if kind is None and kinds:
            menu = self.add_menu = QMenu(self)
            menu.addAction(self.win.tr("create.maneuver.for_all")).triggered.connect(lambda _=False: self.add(""))
            for key, name in kinds:
                menu.addAction(self.win.tr("create.maneuver.for_one", name=name)).triggered.connect(
                    lambda _=False, k=key: self.add(k))
            if not self.win.quiet:
                menu.popup(self.add_button.mapToGlobal(self.add_button.rect().bottomLeft()))
            return menu
        row = {"special": {"only_kinds": [kind]}} if kind else {}
        return self._open(row, self._append)

    def line(self, row):
        tr = self.win.tr
        out = super().line(row)
        level = int(row.get("level", 0))
        if level:
            out.insert(1, tr("create.maneuver.from", level=tr("mastery.level.%d" % level)))
        return out + list(sf.row_words(tr, row))

    def _open(self, row, done):
        self.dialog = ManeuverForm(self.win, row, done, group=self.group)
        if not self.win.quiet:
            self.dialog.open()
        return self.dialog


class StancesBox(RowsBox):
    field, form_class, add_key = "stances", StanceForm, "create.stance.add"

    def line(self, row):
        tr = self.win.tr
        out = super().line(row)
        price = " / ".join("%d %s" % (int(d.get("amount", 0)), tr("resource." + str(d.get("resource"))))
                           for d in row.get("price") or ())
        return out + ([tr("create.stance.price") + ": " + price] if price else [])


class LinesBox(RowsBox):
    field, form_class, add_key = "lines", LineForm, "create.line.add"
    group = ""

    def line(self, row):
        tr = self.win.tr
        out = super().line(row)
        level = int(row.get("level", 0))
        if level:
            out.insert(1, tr("create.maneuver.from", level=tr("mastery.level.%d" % level)))
        if row.get("stance_only"):
            out.append(tr("create.line.stance_only"))
        return out + ([str(row["text"])] if row.get("text") else [])

    def _open(self, row, done):
        self.dialog = LineForm(self.win, row, done, group=self.group)
        if not self.win.quiet:
            self.dialog.open()
        return self.dialog


def only_kinds(row):
    return tuple(dict(row.get("special") or {}).get("only_kinds") or ())


BOXES = {"@maneuvers": ManeuversBox, "@stances": StancesBox, "@lines": LinesBox}


def box(win, key, values):
    cls = BOXES[key]
    return cls(win, values.get(cls.field, ()))
