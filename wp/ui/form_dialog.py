"""The ONE generic form dialog (package 41, owner decision 3, D40): it shows the fields of any form of the Qt-free
form model (wp/app/forms.py: the sheet, a taken record, a catalog entry) and gives back the typed texts. A field
kind picks its widget: text -> a line, long text -> a text box, bool -> a check box, enum / reference -> a list to
choose from, a list / table field -> a table of rows (wp/ui/form_table.py, package 42 P1), every other kind -> a
line checked by the form model (int with limits, formula, list of texts, data).
Save runs the commands of the changed fields (forms.apply: journal, undo); an invalid field is never saved: its
message is shown under the form and the dialog stays open. Opened only in the editor mode (owner decision 2).
"""
from PySide6.QtGui import QIcon
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (QAbstractSpinBox, QCheckBox, QComboBox, QDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit,
                               QPlainTextEdit, QScrollArea, QVBoxLayout, QWidget)

from wp.app import change_text, form_enums, form_picks, form_words, forms
from wp.app import status_end as se
from wp.i18n import i18n
from wp.ui.ns_button import Word
from wp.ui.brand_field import BrandField
from wp.ui import icons as ui_icons
from wp.ui import components as cp
from wp.ui import popups
from wp.ui import tab_logic as tl
from wp.ui.dialog_size import SizedDialog
from wp.ui.end_field import EndField
from wp.ui.form_picks import TypeTicks, number_box
from wp.ui.form_table import TableField


def label_of(tr, key, form=""):
    """form.field.<key> (a stat field: the stat name and form.field.ability_<field>, else form.field.<field>), else
    catalog.field.<key>, else the key."""
    if key.startswith(forms.ABILITY):
        _, a, f = key.split(":")
        own = "form.field.ability_" + f        # package 61: the damage / drain words of a stat
        return "%s (%s)" % (tr("stat." + a), tr(own) if tr(own) != own else tr("form.field." + f))
    if key.startswith(forms.COURSE):           # package 87B: a course of attention
        return tr("form.field.course", name=tr("exchange." + key[len(forms.COURSE):]))
    for k in ("form.field.%s.%s" % (form, key), "form.field." + key, "catalog.field." + key):
        if tr(k) != k:
            return tr(k)
    return key


class RawWords(QLabel):
    """A field that is data of the program (buttons, numbers, grants of an ability): its names to read, never its text to spoil (package 99)."""

    def __init__(self, tr, value):
        rows = value if isinstance(value, (list, tuple)) else [value] if value else []
        names = [str(x.get("name") or x.get("id") or x.get("aid") or "") if isinstance(x, dict) else str(x) for x in rows]
        said = ", ".join(n for n in names if n)
        super().__init__((said + ": " if said else "") + tr("form.from_file") if rows else tr("form.from_file_empty"))
        self.setObjectName("muted")
        self.setWordWrap(True)


END, ROUNDS = "duration", "full_ticks"   # the two stored fields of the one field "when it ends"
GROUPS = "groups"                       # the weapon groups of a weapon: the table says what an empty one means
ROOM = 0.9                              # at most this part of the screen is the width of a form (UI)
SPELL_FORMS = ("spells", "spells_own")   # the forms of a taken spell


class FormDialog(SizedDialog, QDialog):
    def __init__(self, win, form, oid="", title="", path="", texts=None):
        super().__init__(win)
        self.win, self.session, self.form, self.oid, self.path = win, win.session, form, oid, path
        self.texts = texts or {}           # {field: {value: shown text}} of the choices (package 42 P3)
        if form in forms.USE_FORMS:        # package 78: "use as" by the names of the groups
            from wp.app import mastery_data
            self.texts = dict({forms.USE_WAY: mastery_data.use_texts(win.session, oid),
                               forms.CONTINUES: mastery_data.continues_texts(win.session, oid)}, **self.texts)
        if form == "pools" and self.session.character is not None:      # package 68: the resources by their names
            named = {"pool:" + p.pid: p.name for p in self.session.character.pools}
            self.texts = dict({"source": named, "target": named}, **self.texts)
        tr = win.tr
        ch = self.session.character
        self.texts = dict({"resource": change_text.names(tr, ch),              # package 73: every counter by its name
                           "damage_type": change_text.damage_types(tr), "extra_type": change_text.damage_types(tr),
                           "aftermath": dict(form_enums.aftermaths(self.session)),
                           "on_use_status": dict(form_enums.aftermaths(self.session)),
                           "target": change_text.target_names(tr, ch, win.lang())}, **self.texts)
        self.fields = self.load_fields()
        self.widgets = {}
        lay = QVBoxLayout(self)
        self.head = QVBoxLayout()
        lay.addLayout(self.head)
        if form in SPELL_FORMS and oid:                    # package 84: the picture is set at the spell
            from wp.ui.spell_picture import form_bar
            form_bar(self)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setWidget(self.make_body())
        lay.addWidget(self.scroll, 1)
        self.foot = QVBoxLayout()
        lay.addLayout(self.foot)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        lay.addWidget(self.message)
        bar = QHBoxLayout()
        bar.addStretch(1)
        self.save_button, self.cancel_button = Word(tr("form.save")), Word(tr("form.cancel"))
        cp.by_key(self.save_button, "save", small=False)
        self.save_button.clicked.connect(self.save)
        self.cancel_button.clicked.connect(self.reject)
        bar.addWidget(self.save_button)
        bar.addWidget(self.cancel_button)
        lay.addLayout(bar)
        self.results = []
        self.setWindowTitle(title or tr("form.title"))
        self.roomy()
        self.setup_size(win, "form:" + form.split(":")[0])

    def roomy(self):
        """Package 95 point 8: the form is as wide as its widest row, the folded parts counted too: never a sideways bar (a screen that is
        too small still scrolls)."""
        body = self.scroll.widget()
        parts = [s.body for s in getattr(self, "sections", {}).values()]
        for w in [body] + parts:
            w.ensurePolished()
        m = body.layout().contentsMargins() if body.layout() is not None else body.contentsMargins()
        need = max([body.minimumSizeHint().width()] + [p.minimumSizeHint().width() + m.left() + m.right() for p in parts])
        bar = self.scroll.verticalScrollBar().sizeHint().width() + self.scroll.frameWidth() + self.scroll.frameWidth()
        most = (self.screen() or QGuiApplication.primaryScreen()).availableGeometry().width() * ROOM
        self.scroll.setMinimumWidth(int(min(need + bar, most)))

    def showEvent(self, e):
        """Package 80: the cursor is in the first field (the name of a new thing), not on "Save": typing lands."""
        super().showEvent(e)
        for w in self.widgets.values():
            if isinstance(w, (QLineEdit, QAbstractSpinBox)) and w.isEnabled() and w.isVisibleTo(self):
                w.setFocus()
                return

    def load_fields(self):
        return forms.fields(self.session, self.form, self.oid)

    def make_body(self):
        box = QWidget()
        grid = QFormLayout(box)
        self.add_rows(grid, self.fields)
        self._when(grid)
        return box

    def _when(self, grid):
        """Package 80: the fields of a weapon are there while the kind says weapon."""
        spec = form_picks.when(self.form)
        if not spec:
            return
        box = self.widgets[spec["field"]]

        def show():
            for key in spec["fields"]:
                grid.setRowVisible(self.widgets[key], box.currentData() == spec["is"])
        box.currentIndexChanged.connect(lambda _=0: show())
        show()

    def add_rows(self, grid, fields):
        """The rows of these fields into a form layout."""
        tr = self.win.tr
        have = {f.key: f.value for f in self.fields}
        self.one_end = END in have and ROUNDS in have      # package 72 D: how a status ends is ONE field
        for f in fields:
            if self.one_end and f.key == ROUNDS:
                continue
            w = EndField(tr, f.value or "", have[ROUNDS] or 0) if self.one_end and f.key == END else self._widget(f)
            self.widgets[f.key] = w
            grid.addRow(tr("status_end.label") if isinstance(w, EndField) else label_of(tr, f.key, self.form), w)

    def _widget(self, f):
        if f.kind == forms.TABLE:
            sub = f.table.get("enums", f.key)
            table = TableField(f, label_of, self.win.tr, self.texts, lambda key, value: self.word(sub, key, value))
            if f.key == GROUPS and self._is_weapon():
                table.say(self.win.tr("form.no_group"))
            return table
        if forms.is_data(self.form, f):
            return RawWords(self.win.tr, f.value)
        text = forms.text(f)
        if self.form == forms.ITEMS and f.key == forms.BRAND:          # package 84: a list, not a line
            return BrandField(self.session, self.win.tr, text)
        if f.key == form_picks.TYPES_KEY:
            return TypeTicks(self.win.tr, f.value)
        rows = form_picks.picks(f.key)
        if rows is not None:
            return number_box(rows, f.value, f.empty)
        if f.kind == forms.BOOL:
            w = QCheckBox()
            w.setChecked(bool(f.value))
        elif f.kind in (forms.ENUM, forms.REF, forms.BOOL3):
            w = popups.Combo()
            for c in f.choices or ():
                shown = self.texts.get(f.key, {}).get(c) or self.word(self.form, f.key, c)
                w.addItem(shown or "-", c)       # package 50 (GP61): a choice by its locale text when it has one
            if f.key == "icon":
                self._pictures(w)
            i = w.findData(text)
            if i < 0 and text:
                w.addItem(text, text)
                i = w.count() - 1
            w.setCurrentIndex(max(i, 0))
        elif f.kind == forms.LONG:
            w = QPlainTextEdit(text)
            w.setFixedHeight(int(w.fontMetrics().height() * forms.DEF["long_text_lines"]))
        else:
            w = QLineEdit(text)
            w.setPlaceholderText(form_picks.hint(f.key))
        return w

    def _is_weapon(self):
        return self.form in ("catalog:weapons", "items_own") or any(x.key == "kind" and x.value == "weapon" for x in self.fields)

    def _pictures(self, box):
        """Package 79b: the weapon picture is chosen by its look."""
        toks, side = ui_icons.tokens(self.win)
        box.setIconSize(ui_icons.size(side))
        for i in range(box.count()):
            name = box.itemData(i)
            if name:
                box.setItemIcon(i, QIcon(ui_icons.weapon_pixmap(name, toks["text"], side)))
            else:
                box.setItemText(i, self.win.tr("choice.icon.none"))

    def word(self, form, key, value):
        """A choice in words, never an id of the program (package 77)."""
        return form_words.word(self.session, self.win.tr, form, key, value, self.win.lang())

    def raws(self):
        """{key: the typed text (a bool for a check box)} of every field."""
        out = {}
        for key, w in self.widgets.items():
            if isinstance(w, RawWords):            # nothing was typed: it stays as it is in the file
                continue
            if isinstance(w, EndField):
                try:
                    out.update({k: str(v) for k, v in w.stored().items()})
                except se.EndError as e:
                    raise forms.FormError("status_end.bad_field", (key, e.raw))
            elif isinstance(w, TableField):
                out[key] = w.rows()
            elif isinstance(w, (TypeTicks, BrandField)):
                out[key] = w.value()
            elif isinstance(w, QCheckBox):
                out[key] = w.isChecked()
            elif isinstance(w, QComboBox):
                out[key] = w.currentData() if w.currentData() is not None else ""
            elif isinstance(w, QPlainTextEdit):
                out[key] = w.toPlainText()
            else:
                out[key] = w.text()
        return out

    def set_text(self, key, value):
        """Tests: type a value into a field."""
        w = self.widgets[key]
        if isinstance(w, EndField):
            w.set_value(value)
        elif isinstance(w, QCheckBox):
            w.setChecked(bool(value))
        elif isinstance(w, QComboBox):
            w.setCurrentIndex(w.findData(value))
        elif isinstance(w, QPlainTextEdit):
            w.setPlainText(value)
        elif isinstance(w, (TypeTicks, BrandField)):
            w.set_value(value)
        else:
            w.setText(value)

    def error_text(self, e):
        """The message of a FormError (the field and column labels)."""
        tr = self.win.tr
        vals = list(e.values)
        if vals:
            vals[0] = label_of(tr, str(vals[0]))
        if e.key == "form.bad_row":                      # (field, row, column, value): the column label
            field_, row, column, value = vals
            vals = [field_, row, label_of(tr, str(column)) if column else "", value]
        return tr(e.key, values=tuple(vals))

    def save(self):
        lang = self.win.lang()
        try:
            self.results = forms.apply(self.session, self.form, self.raws(), self.oid, self.path)
        except forms.FormError as e:
            cp.say(self.message, self.error_text(e), cp.ERROR)
            return False
        bad = next((r for r in self.results if not r.ok), None)
        if bad is not None:
            cp.say(self.message, i18n.text_for(bad, lang), cp.ERROR)
            return False
        cp.say(self.message, "")
        self.accept()
        return True


PLAY_FORMS = ("items_own", "items_base", "items_use", "items_unarmed", "feats_own", "spells_own", "statuses_own", "drives_quest",
              "quests", "courts", "stories", "lenses")   # pkg 52 / 53 / 56: also in play


def open_form(win, form, oid="", title="", path=""):
    """Open the form of the sheet / a record / a catalog entry (only in the editor mode, owner decision 2; package
    52: the short forms of the player's own items and abilities also in play; package 79b: an entry with a view of its
    type is edited by it, wp/ui/create_dialog.py)."""
    from wp.app import own_things
    if form in PLAY_FORMS and win.session.character is not None:
        pass
    elif form.startswith(forms.CATALOG) and oid and own_things.is_own(win.session, form[len(forms.CATALOG):], oid):
        pass                                   # package 99: the player's own entry, in the play too
    elif not getattr(win.session, "editor_mode", False) or win.session.character is None and not form.startswith(
            forms.CATALOG):
        if win.session.character is not None:       # package 101, A4: a button is never silent
            win.message(win.tr("form.editor_only"))
        return None
    if form.startswith(forms.CATALOG) and oid:
        from wp.ui.create_dialog import edit_dialog
        dlg = edit_dialog(win, form[len(forms.CATALOG):], oid, title)
        if dlg is not None:
            return dlg
    dlg = FormDialog(win, form, oid, title, path)
    win.form_dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg
