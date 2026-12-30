"""Package 79b part A: "Create..." - first the chooser (five groups of types), then the form of that type only (data:
forms.json "views"): the main section is open, the others folded, every field the view does not name is in "All fields".
A new entry may start from a pattern of the catalog; it is saved to the player's own catalog and, with the tick, taken
at once. The same form edits an existing entry. Works in play and in the editor mode."""
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (QCheckBox, QDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QVBoxLayout, QWidget)

from wp.app import create as cr
from wp.app import forms
from wp.app import gear_data as gd
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui import create_boxes as cb
from wp.ui import ns_look as lk
from wp.ui import popups
from wp.ui.ns_button import Word
from wp.ui.dialog_size import SizedDialog
from wp.ui.flow_layout import FlowLayout
from wp.ui.form_dialog import FormDialog, label_of
from wp.ui.live_card import LiveCard, room, side_width

WORN = "worn"
CARDS = ("weapons", "armor_shields", "items", "spells", "statuses", "feats")       # the forms with the live card at the right
WIDE = 0.95                             # at most this part of the screen is the width of a form with its card (UI)
ENCHANT = ("enchant", "activation_day", "activation_decade")
ABILITIES, SHARE = ("feats", "class_abilities", "race_abilities"), 0.8
HIGH = 0.9                              # at most this part of the screen is the height of the form (UI)


class ViewDialog(FormDialog):
    def __init__(self, win, view, oid="", title="", path="", take=False, preset=None, pattern=""):
        self.view, self.preset, self.kind = view, dict(preset or {}), cr.kind_of(view)
        self.entry = cr._entry(win.session, self.kind, oid) if oid else {}
        self.start = {} if oid else self.seeded(win, pattern)
        self.note, self.seed_id = None, pattern
        super().__init__(win, forms.CATALOG + self.kind, oid,
                         title or win.tr("create.title", what=win.tr("create.type." + view)), path)
        tr = win.tr
        self.pattern_button = None
        if not oid and cr.patterns(self.session, view):
            row = QHBoxLayout()
            row.addWidget(QLabel(tr("create.pattern")))
            self.pattern_button = Word(tr("create.pattern_pick"))
            self.pattern_button.clicked.connect(lambda _=False: self.pick_pattern())
            row.addWidget(self.pattern_button)
            row.addStretch(1)
            self.head.addLayout(row)
        self.take = QCheckBox(tr("create.take"))
        self.take.setChecked(bool(take))
        self.take.setVisible(not oid and cr.can_take(self.session, view))
        self.foot.addWidget(self.take)
        self.enchant_note()
        self.only_button, self.kinds = None, None
        self.want_take = bool(take)
        if not oid:
            self.save_button.setText(tr("create.save"))
            self.two_buttons(tr)
            self.strip_of_kinds(tr, path, take)
        self.again_button = Word(tr("create.save_again"))
        self.again_button.setToolTip(tr("create.save_again_tip"))
        self.again_button.setAutoDefault(False)
        self.again_button.clicked.connect(lambda _=False: self.save_again())
        bar = self.layout().itemAt(self.layout().count() - 1).layout()
        bar.insertWidget(bar.indexOf(self.cancel_button), self.again_button)
        self.next_form = None
        self.live = LiveCard(self) if self.kind in CARDS else None

    def enchant_note(self):
        """Package 99: "+N" of a weapon that nobody can activate would do nothing, silently."""
        if not all(k in self.widgets for k in ENCHANT):
            return
        if self.note is None:
            self.note = QLabel()
            self.note.setObjectName("message")
            self.note.setWordWrap(True)
            self.foot.addWidget(self.note)

        def show():
            n, day, decade = (self.number_of(k) for k in ENCHANT)
            self.note.setText(self.win.tr("form.enchant_no_price", n=n) if n > 0 and day <= 0 and decade <= 0 else "")
            self.note.setVisible(bool(self.note.text()))
        for k in ENCHANT:
            self.widgets[k].textChanged.connect(lambda _="": show())
        show()

    def number_of(self, key):
        text = self.widgets[key].text().strip()
        return int(text) if text.lstrip("+-").isdigit() else 0

    def two_buttons(self, tr):
        """C12: "Save and take" (main) and "Only save" in the place of the tick; the tick stays out of sight, it is what save() reads."""
        self.can = not self.take.isHidden()
        self.take.hide()
        if not self.can:
            return
        self.save_button.setText(tr("create.save_take"))
        self.save_button.clicked.disconnect()
        self.save_button.clicked.connect(lambda _=False: self.save_as(True))
        self.only_button = Word(tr("create.save_only"))
        self.only_button.setAutoDefault(False)
        self.only_button.clicked.connect(lambda _=False: self.save_as(False))
        bar = self.layout().itemAt(self.layout().count() - 1).layout()
        bar.insertWidget(bar.indexOf(self.save_button) + 1, self.only_button)

    def roomy(self):
        """The card at the right takes its part of the screen."""
        super().roomy()
        if self.kind in CARDS and room(self):
            wide = (self.screen() or QGuiApplication.primaryScreen()).availableGeometry().width() * WIDE
            self.scroll.setMinimumWidth(int(min(self.scroll.minimumWidth(), wide - side_width())))

    def entry_now(self):
        """The entry as the fields say it now; FormError = a field that cannot be read."""
        raws = self.raws()
        named = str(raws.get("name", "")).strip()
        values = forms._schema_types(self.kind, forms.parse_all(self.fields, dict(raws, name=named or "?")))
        values["name"] = named                 # no name yet is no reason to show no numbers
        return cr.compose(self.view, dict(self.entry) if self.oid else self.start, values, self.drafts())

    def save_again(self):
        """"Save and another similar one" (package 99): the next form is filled from the one just saved, the cursor in its name."""
        if not (self.save_as(self.want_take) if not self.oid else self.save()):
            return None
        self.next_form = same_as(self.win, self.kind, self.oid or self.new_id, self.want_take)
        return self.next_form

    def save_as(self, take):
        self.take.setChecked(take)
        return self.save()

    def strip_of_kinds(self, tr, path, take):
        """C12: what exactly it is ("plain, used up, worn") stands in the form, not in a question before it."""
        same = [v for _g, types in cr.CHOOSER for v in types if cr.kind_of(v) == self.kind]
        if len(same) < 2:
            return
        row = QHBoxLayout()
        self.kinds = {}
        for v in same:
            b = self.kinds[v] = Word(tr("create.type." + v), look=lk.PICK)
            b.setCheckable(True)
            b.setAutoDefault(False)
            b.setChecked(v == self.view)
            b.clicked.connect(lambda _=False, x=v: self.turn_into(x, path, take))
            row.addWidget(b)
        row.addStretch(1)
        self.head.insertLayout(0, row)

    def turn_into(self, view, path, take):
        """The same thing as another kind: the name goes with it."""
        if view == self.view:
            self.kinds[view].setChecked(True)
            return self
        name = self.widgets["name"].text() if "name" in self.widgets else ""
        self.reject()
        return open_view(self.win, view, path=path, take=take, preset={"name": name} if name.strip() else {})

    # ------------------------------------------------------------ the form
    def seeded(self, win, pattern):
        return cr.seed(win.session, self.view, pattern, lambda n: win.tr("create.own_name", name=n), self.preset)

    def load_fields(self):
        return cr.fields(self.session, self.view, self.start, self.oid)

    def make_body(self):
        tr = self.win.tr
        values = self.entry if self.oid else self.start
        by_key = {f.key: f for f in self.fields}
        box = QWidget()
        lay = QVBoxLayout(box)
        self.sections, self.boxes, self.widgets = {}, {}, {}
        for name, keys in cr.layout(self.view, self.fields):
            if not keys:
                continue
            said = any(cr.filled(self.view, k, values.get(k)) for k in keys) or any(
                values.get(cr.EFFECTS.get(k, "")) for k in keys)
            sec = cb.Section(tr("create.section." + name), name == "main" or said)
            self.sections[name] = sec
            lay.addWidget(sec)
            for key in keys:
                if key in by_key:
                    self.add_rows(sec.form, (by_key[key],))
                elif key.startswith(cr.SPECIAL):
                    self.add_box(sec.form, key, values)
        lay.addStretch(1)
        return box

    def add_box(self, grid, key, values):
        tr = self.win.tr
        if key in cr.EFFECTS:
            field = cr.EFFECTS[key]
            w = cb.EffectsBox(self.win, field, values.get(field, ()), tr("effects.field." + field))
            grid.addRow(tr("effects.field." + field), w)
        elif key == cr.USAGE:
            w = cb.UsageBox(tr, values.get("usage"), cr.VIEWS[self.view].get("recharge_first", ""))
            grid.addRow(tr("create.usage"), w)
        elif key == cr.COST:
            w = cb.CostBox(self.win, values, spell=self.kind == "spells")
            grid.addRow(tr("create.cost.title"), w)
        else:
            from wp.ui import attack_box, group_boxes, org_boxes, press_status_box, strike_box
            boxes = dict(group_boxes.BOXES, **{"@attacks": attack_box.AttacksBox, "@press_status": press_status_box.PressStatusBox, "@orglines": org_boxes.OrgLinesBox, "@strike": strike_box.StrikeBox})
            w = boxes[key](self.win, values.get(boxes[key].field, ()))
            w.group = self.oid or ""           # package 83 D: the kinds and stances of a saved style
            grid.addRow(tr("create." + key[1:]), w)
        self.boxes[key] = w

    # ------------------------------------------------------------ the pattern
    def pick_pattern(self):
        dlg = PatternDialog(self, cr.patterns(self.session, self.view))
        self.pattern_dialog = dlg
        if not self.win.quiet:
            dlg.open()
        return dlg

    def use_pattern(self, eid):
        """The fields filled from a catalog entry; the new entry has its own id and the name "<name> (own)"."""
        self.start, self.seed_id = self.seeded(self.win, eid), eid
        self.fields = self.load_fields()
        self.scroll.setWidget(self.make_body())
        self.roomy()
        self.enchant_note()

    def fit(self):
        """As high as its fields, as far as the screen allows (package 99): a scroll area by itself asks for a few lines only."""
        body = self.scroll.widget()
        body.ensurePolished()
        room = int((self.screen() or QGuiApplication.primaryScreen()).availableGeometry().height() * HIGH)
        others = self.sizeHint().height() - self.scroll.sizeHint().height()
        self.scroll.setMinimumHeight(0)
        size = super().fit()
        if self.saved_size() is None and self.kind in ABILITIES:          # package 101, B12: the window of an ability takes 80 % of the screen
            area = (self.screen() or QGuiApplication.primaryScreen()).availableGeometry()
            self.resize(int(area.width() * SHARE), int(area.height() * SHARE))
            self.fitted = (self.width(), self.height())
        elif self.saved_size() is None:
            need = others + body.sizeHint().height() + 2 * self.scroll.frameWidth()
            self.resize(size[0], max(size[1], min(room, need)))
            self.fitted = (self.width(), self.height())
        return self.fitted

    # ------------------------------------------------------------ saving
    def drafts(self):
        out = {}
        for box in self.boxes.values():
            out.update(box.value())
        return out

    def save(self):
        lang = self.win.lang()
        try:
            r = self.save_old() if self.oid else self.save_new()
        except forms.FormError as e:
            cp.say(self.message, self.error_text(e), cp.ERROR)
            return False
        if r is not None and not r.ok:
            cp.say(self.message, i18n.text_for(r, lang), cp.ERROR)
            return False
        cp.say(self.message, "")
        self.accept()
        return True

    def save_new(self):
        raws = self.raws()
        values = forms._schema_types(self.kind, forms.parse_all(self.fields, raws))
        entry = cr.compose(self.view, self.start, values, self.drafts())
        if not str(entry.get("name", "")).strip():
            raise forms.FormError("form.name_needed", ("name",))
        r = self.session.catalog_command(self.kind, "catalog_add_entry", fields=entry, path=self.path)
        self.results = [r]
        if r.ok:
            self.new_id = r.info["id"]
            if self.can and self.take.isChecked():
                self.taken = cr.take(self.session, self.kind, self.new_id)
                if self.taken is not None and not self.taken.ok:
                    self.win.refusal(self.taken)
        return r

    def save_old(self):
        changed = {}
        for _kind, (_command, fields) in forms.plan(self.session, self.form, self.raws(), self.oid):
            changed.update({k: v for k, v in fields.items() if k != "eid"})
        self.results = []
        for key, v in self.drafts().items():
            old = self.entry.get(key)
            if (v or None) != (old or None):
                changed[key] = v if v is not None else {} if key in ("usage", "use_cost", "strike", "use_status") else []
        if changed:                            # one command: the copy on the hero follows it in one undo step (package 99)
            self.results.append(self.session.catalog_command(self.kind, "catalog_edit_entry", eid=self.oid, **changed))
        if self.kind == "weapon_groups" and all(r.ok for r in self.results):
            self.results.extend(cr.refresh_group(self.session, self.oid))
        return next((r for r in self.results if not r.ok), None)


class PatternDialog(SizedDialog, QDialog):
    def __init__(self, form, rows):
        super().__init__(form)
        self.form_window, self.rows = form, rows
        tr = form.win.tr
        self.setWindowTitle(tr("create.pattern_pick"))
        lay = QVBoxLayout(self)
        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("tabs_page.catalogs.search"))
        self.search.textChanged.connect(lambda _="": self.fill())
        lay.addWidget(self.search)
        self.list = QListWidget()
        self.list.itemDoubleClicked.connect(lambda _=None: self.choose())
        lay.addWidget(self.list, 1)
        bar = QHBoxLayout()
        bar.addStretch(1)
        self.ok = Word(tr("create.pattern_ok"))
        self.ok.clicked.connect(lambda _=False: self.choose())
        bar.addWidget(self.ok)
        lay.addLayout(bar)
        self.shown = ()
        self.fill()
        self.setup_size(form.win, "create_pattern")

    def fill(self):
        text = self.search.text().strip().casefold()
        self.shown = tuple(r for r in self.rows if text in r[1].casefold())
        self.list.clear()
        for _eid, name in self.shown:
            self.list.addItem(name)

    def choose(self):
        i = self.list.currentRow()
        if i < 0:
            return
        self.form_window.use_pattern(self.shown[i][0])
        self.accept()


class ChooserDialog(SizedDialog, QDialog):
    """The five groups of "Create..."; the one that fits the catalog tab has the focus."""

    def __init__(self, win, kind="", take=False, path_of=None):
        super().__init__(win)
        self.win, self.take, self.path_of = win, take, path_of or (lambda _k: "")
        tr = win.tr
        self.setWindowTitle(tr("create.chooser"))
        lay = QVBoxLayout(self)
        self.buttons, self.titles = {}, {}
        here = cr.group_of(kind) if kind else ""
        self.group = here
        self.slot = popups.Combo()
        for sid in gd.slot_ids(win.session):
            if sid:
                self.slot.addItem(tr("slot." + sid), sid)
        for group, types in cr.CHOOSER:
            title = QLabel(tr("create.group." + group))
            title.setObjectName("block_title")
            self.titles[group] = title
            lay.addWidget(title)
            line = QWidget()
            flow = FlowLayout(line)
            for t in types:
                b = Word(tr("create.type." + t))
                b.clicked.connect(lambda _=False, v=t: self.pick(v))
                b.setAutoDefault(True)
                self.buttons[t] = b
                flow.addWidget(b)
                if t == WORN:
                    flow.addWidget(self.slot)
            lay.addWidget(line)
        lay.addStretch(1)
        if here:
            first = next(t for t in dict(cr.CHOOSER)[here] if cr.kind_of(t) == kind)
            self.buttons[first].setDefault(True)
            self.buttons[first].setFocus()
            self.titles[here].setText(tr("create.group_here", name=tr("create.group." + here)))
        self.setup_size(win, "create_chooser")

    def pick(self, view):
        preset = {"slot": self.slot.currentData()} if view == WORN and self.slot.count() else {}
        self.accept()
        return open_view(self.win, view, take=self.take, path=self.path_of(cr.kind_of(view)), preset=preset)


def show(win, dlg):
    win.form_dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg


def open_view(win, view, oid="", title="", path="", take=False, preset=None, pattern=""):
    return show(win, ViewDialog(win, view, oid, title, path, take, preset, pattern))


def edit_own(win, kind, oid, title=""):
    """The form of an own entry, in the play too (package 99): the one of its type, else the plain one."""
    return edit_dialog(win, kind, oid, title) or show(win, FormDialog(win, forms.CATALOG + kind, oid, title))


def same_as(win, kind, eid, take=False):
    """"Make a similar one" (package 99): the form of a new entry, filled from this one."""
    entry = cr._entry(win.session, kind, eid)
    view = cr.view_of(kind, entry) if entry else ""
    return open_view(win, view, take=take, pattern=eid) if view else None


def edit_dialog(win, kind, oid, title=""):
    """The form of the type of this entry, or None (a kind without a view keeps the plain form). A shipped entry only in the editor mode,
    the player's own ones always (package 99)."""
    from wp.app import own_things
    if not getattr(win.session, "editor_mode", False) and not own_things.is_own(win.session, kind, oid):
        return None
    entry = cr._entry(win.session, kind, oid)
    view = cr.view_of(kind, entry) if entry else ""
    return open_view(win, view, oid, title) if view else None


def open_chooser(win, kind="", take=False, path_of=None):
    dlg = ChooserDialog(win, kind, take, path_of)
    win.create_chooser = dlg
    if not win.quiet:
        dlg.open()
    return dlg
