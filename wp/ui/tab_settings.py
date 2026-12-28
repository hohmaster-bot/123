"""The Settings page (package 35 P2; package 67, UI/DESIGN_SYSTEM.md 11): the sections on the left, their content on
the right, shown in the own window of the top menu "Settings".

Look: the theme (the shipped and own ones, "As in the system"), the density, the text-size slider, the scale, the
window background, a live preview. Modes: what opens at the start. Lite: lite_settings.py. Keys: keys_box.py. Quick access, Icons and
pictures: "Will come later". Language. More: the theme editor, the layout editor and "restore the default layout", the
exact fonts and flask sizes, the one-time hints, the backups, the rule constants (only in the editor mode), autosave,
the journal mode, the quick grid (until its gear stands on the panel itself), the editor mode.
Every change is an existing settings command (window.set_setting / session_settings: settings_set, hints_reset,
profile_set, profile_reset) or the Session editor mode; nothing here touches the character (D25).
w[key] = the control of a row, labels[key] = its name; SECTIONS = what stands where.
"""
from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import (QCheckBox, QComboBox, QFormLayout, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
                               QListWidget, QPushButton, QScrollArea, QSlider, QSpinBox, QStackedWidget, QVBoxLayout, QWidget)

from wp.app import bar_sizes as bs
from wp.app import quick_cells as qc
from wp.app import ui_data
from wp.i18n import i18n
from wp.i18n import abbreviations as abb
from wp.ui import auto_scale as asc
from wp.ui import big_tabs
from wp.ui import components as cp
from wp.ui import tab_logic
from wp.ui.background_box import BackgroundBox
from wp.ui.keys_box import KeysBox
from wp.ui.lite_settings import LiteBox
from wp.ui.look_preview import LookPreview
from wp.ui.radial_box import RadialBox
from wp.ui.roll_box import RollBox
from wp.ui.shell_data import SHELL

CLASSIC, LITE, KEYS, QUICK = "classic", "lite", "keys", "quick"
COMBO_CHARS = 10                       # a combo box shows about this many characters (it never widens the page)
JOURNAL_MODES = ("short", "full")
STYLES = ("glass", "flat")
DENSITIES = ("compact", "normal", "roomy")
SYSTEM = "system:follow"               # the theme list entry "As in the system" (not a theme id)
FLASKS = bs.GROUPS
W, H = range(2)
SIZES = ("quick_cells", "quick_columns", "resource_size")      # locked outside the editor mode (package 74)
PERCENT = 100
AUTO = "auto"                          # package 94B: the scale by the size of the window
SECTIONS = (
    ("look", ("theme", "density", "text_size", "ui_scale", "abbreviations", "background", "designs")),
    ("modes", ("default_mode", "big_tabs")),
    (QUICK, ()),                       # package 79: the radial menus
    ("lite", ()), (KEYS, ()),
    ("language", ("language",)),
    ("extra", ("theme_editor", "layout_editor", "profile_reset", "font_family", "font_family_numbers", "font_size",
               "resource_style", "resource_size", "hints_off", "hints_reset", "backups_count", "backups_folder",
               "autosave", "journal_mode", "quick_cells", "quick_columns", "editor_mode", "rule_constants")),
)
BUTTONS = ("designs", "hints_reset", "theme_editor", "layout_editor", "rule_constants", "profile_reset")


def _int_range(key):
    return ui_data.setting_range(key)


def _field_range(field):
    return ui_data.profile_field_range(CLASSIC, field)


class SettingsPage(QWidget):
    def __init__(self, block):
        super().__init__()
        self.block, self.session, self._tr, self._busy = block, None, None, False
        self.w, self.labels, self.forms, self.measured = {}, {}, {}, None
        self._controls()
        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.sections = QListWidget()
        self.sections.setObjectName("sections")
        self.sections.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.stack = QStackedWidget()
        for sid, keys in SECTIONS:
            self.sections.addItem(sid)
            self.stack.addWidget(self._section(sid, keys))
        self.sections.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.sections.setCurrentRow(0)
        outer.addWidget(self.sections)
        outer.addWidget(self.stack, 1)

    def set_scale(self, value):
        """A percent, or "auto" = no percent of the player."""
        return self.block.win.session_settings("settings_reset", key=asc.KEY) if value == AUTO else self.set(asc.KEY, float(value))

    def _controls(self):
        w = self.w
        w["theme"] = self._combo((), self.choose_theme)
        w["density"] = self._combo(DENSITIES, lambda v: self.set("density", v))
        w["text_size"] = self._text_size()
        w["ui_scale"] = self._combo((AUTO,) + tuple(str(x) for x in SHELL["scales"]), self.set_scale)
        w["abbreviations"] = self._combo(abb.SETS, lambda v: self.set("abbreviations", v))      # package 94B
        w["background"] = BackgroundBox(self.block.win)
        w["designs"] = self._button(self.open_designs)                    # package 75 A
        w["default_mode"] = self._combo((CLASSIC, LITE), lambda v: self.set("default_mode", v))
        w["big_tabs"] = self._combo(big_tabs.MODES, lambda v: self.set("big_tabs", v))       # package 79
        w["language"] = self._combo(i18n.LANGS, lambda v: self.set("language", v))
        w["theme_editor"] = self._button(self.open_theme_editor)          # package 35 P3
        w["layout_editor"] = self._button(self.open_layout_editor)        # package 35 P5
        w["profile_reset"] = self._button(lambda: self.run("profile_reset", mode=CLASSIC,
                                                           pid=self.session.profile(CLASSIC).get("id")))
        cp.by_key(w["profile_reset"], "profile_reset")
        fams = ("",) + cp.readable_families(QFontDatabase.families())
        w["font_family"] = self._combo(fams, lambda v: self.set("font_family", v))
        w["font_family_numbers"] = self._combo(fams, lambda v: self.set("font_family_numbers", v))
        w["font_size"] = self._spin(_int_range("font_size"), lambda v: self.set("font_size", v))
        w["resource_style"] = self._combo(STYLES, lambda v: self.set("resource_style", v))
        w["resource_size"] = self._flasks()
        w["hints_off"] = self._check(lambda on: self.set("hints_off", on))
        w["hints_reset"] = self._button(lambda: self.run("hints_reset"))
        w["backups_count"] = self._spin(_int_range("backups_count"), lambda v: self.set("backups_count", v))
        w["backups_folder"] = QLineEdit()
        w["backups_folder"].editingFinished.connect(self._folder)
        w["autosave"] = self._check(lambda on: self.set("autosave", on))    # package 51 (owner Q379)
        w["journal_mode"] = self._combo(JOURNAL_MODES, lambda v: self.set("journal_mode", v))
        w["quick_cells"] = self._spin(_field_range("quick_cells"), lambda v: self._quick(cells=v))
        w["quick_columns"] = self._spin(_field_range("quick_columns"), lambda v: self._quick(columns=v))
        w["editor_mode"] = self._check(self.editor)
        w["rule_constants"] = self._button(self.open_rules)               # package 41 P4 (editor mode)

    def _section(self, sid, keys):
        """One page: a scroll area with a form (a narrow window: the field goes under its name) or a box of its own."""
        area = QScrollArea()
        area.setObjectName("list_area")
        area.setWidgetResizable(True)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        inner = QWidget()
        lay = QVBoxLayout(inner)
        if sid == LITE:                    # package 75 D
            self.lite = LiteBox(self.block.win)
            lay.addWidget(self.lite)
        elif sid == QUICK:                 # package 79 D
            self.rolls = RollBox(self.block.win)     # package 79b E: on top, the menus below are long
            lay.addWidget(self.rolls)
            self.radial = RadialBox(self.block.win)
            lay.addWidget(self.radial)
        elif sid == KEYS:                  # package 76 A
            self.keys = KeysBox(self.block.win)
            lay.addWidget(self.keys)
        else:
            form = self.forms[sid] = QFormLayout()
            form.setRowWrapPolicy(QFormLayout.WrapLongRows)
            lay.addLayout(form)
            for key in keys:
                form.addRow(key, self.w[key])
                self.labels[key] = form.labelForField(self.w[key])
        if sid == "look":
            self.preview = LookPreview(self.block.win)
            lay.addWidget(self.preview)
        lay.addStretch(1)
        area.setWidget(inner)
        return area

    def open_section(self, sid):
        self.sections.setCurrentRow([s for s, _k in SECTIONS].index(sid))

    # ------------------------------------------------------------ widgets
    def _combo(self, values, fn):
        c = QComboBox()
        c.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        c.setMinimumContentsLength(COMBO_CHARS)
        for v in values:
            c.addItem(v or "-", v)
        c.activated.connect(lambda i, c=c: None if self._busy else fn(c.itemData(i)))
        return c

    def _check(self, fn):
        b = QCheckBox()
        b.toggled.connect(lambda on: None if self._busy else fn(bool(on)))
        return b

    def _spin(self, rng, fn):
        s = QSpinBox()
        s.setRange(*rng)
        s.editingFinished.connect(lambda s=s: None if self._busy else fn(int(s.value())))
        return s

    def _button(self, fn):
        b = QPushButton()
        b.setObjectName("small")
        b.clicked.connect(lambda _=False: fn())
        return b

    def _text_size(self):
        """The slider of the text size with its number beside it."""
        box = QWidget()
        lay = QHBoxLayout(box)
        lay.setContentsMargins(0, 0, 0, 0)
        self.size = QSlider(Qt.Horizontal)
        self.size.setRange(*SHELL["text_sizes"])
        self.size.setPageStep(1)
        self.size.valueChanged.connect(self._sized)
        self.size.sliderReleased.connect(lambda: self._sized(self.size.value()))
        self.size_value = QLabel()
        self.size_value.setObjectName("value")
        lay.addWidget(self.size, 1)
        lay.addWidget(self.size_value)
        return box

    def _sized(self, value):
        """A drag tries the size in the preview; let go (or a key, the wheel) = the setting."""
        self.size_value.setText(str(int(value)))
        if self._busy or self.session is None:
            return None
        if self.size.isSliderDown():
            return self.preview.refresh(self.session, int(value))
        return self.set("font_size", int(value))

    def _flasks(self):
        """The exact sizes of the flasks: the width and the height of every kind (the setting resource_size)."""
        box = QWidget()
        lay = QGridLayout(box)
        lay.setContentsMargins(0, 0, 0, 0)
        self.flasks, self.flask_names = {}, {}
        for row, kind in enumerate(FLASKS):
            self.flask_names[kind] = QLabel()
            lay.addWidget(self.flask_names[kind], row, 0)
            for axis, rng in ((W, "flask_width"), (H, "flask_height")):
                self.flasks[kind, axis] = self._spin(SHELL[rng], lambda v, k=kind, a=axis: self._flask(k, a, v))
                lay.addWidget(self.flasks[kind, axis], row, axis + 1)
        return box

    def _flask(self, kind, axis, value):
        sizes = bs.changed(self.session, kind, axis, value)
        return None if sizes is None else self.set("resource_size", sizes)

    def _folder(self):
        name = self.w["backups_folder"].text().strip()
        if not self._busy and name != self.session.setting("backups_folder"):
            self.set("backups_folder", name)
            self._show()                   # a refused name goes back to the saved one

    # ------------------------------------------------------------ commands (settings only)
    def set(self, key, value):
        return self.block.win.set_setting(key, value)

    def run(self, command, **params):
        return self.block.win.session_settings(command, **params)

    def profile(self, **fields):
        return self.run("profile_set", mode=CLASSIC, pid=self.session.profile(CLASSIC).get("id"), **fields)

    def _quick(self, **size):
        """The size of the quick panel (package 74: the same way as its gear, wp/app/quick_cells.py)."""
        now = qc.view(self.session)
        if self._busy or all(now[k] == v for k, v in size.items()):
            return None
        got = dict({k: now[k] for k in ("cells", "columns")}, **size)
        return self.profile(**qc.size_fields(self.session, got["cells"], got["columns"]))

    def _lock_sizes(self, editing):
        """Package 74 (owner): the size of any part of the window changes only in the editor mode."""
        tip = "" if editing else self._tr("tip.size_editor")
        for key in SIZES:
            self.w[key].setEnabled(editing)
            self.w[key].setToolTip(tip)

    def choose_theme(self, tid):
        if tid == SYSTEM:
            return self.set("theme_follow_system", True)
        return self.block.win.choose_theme(tid)

    def open_theme_editor(self):
        from wp.ui.theme_editor import open_editor
        return open_editor(self.block.win)

    def open_designs(self):
        from wp.ui.design_dialog import open_designs
        return open_designs(self.block.win)

    def open_layout_editor(self):
        from wp.ui.layout_editor import open_layout_editor
        return open_layout_editor(self.block.win)

    def open_rules(self):
        from wp.ui.rules_dialog import open_rules
        return open_rules(self.block.win)

    def editor(self, on):
        self.session.set_editor_mode(bool(on))

    # ------------------------------------------------------------ show
    def retranslate(self, tr):
        self._tr = tr
        for i, (sid, _keys) in enumerate(SECTIONS):
            self.sections.item(i).setText(tr("settings_tab.section." + sid))
        for key, lab in self.labels.items():
            lab.setText(tr("settings_tab." + key))
        for key in BUTTONS:
            self.w[key].setText(tr("settings_tab.%s_button" % key))
        for key, prefix in (("language", "lang."), ("journal_mode", "journal.mode."), ("default_mode", "settings_tab.mode."),
                            ("big_tabs", "settings_tab.big."),
                            ("resource_style", "settings_tab.style."), ("density", "settings_tab.density.")):
            combo = self.w[key]
            for i in range(combo.count()):
                combo.setItemText(i, tr(prefix + combo.itemData(i)))
        for i, name in enumerate(abb.SETS):                    # the words themselves, whatever is chosen now
            self.w["abbreviations"].setItemText(i, ", ".join(abb.words(name).values()))
        for i in range(self.w["ui_scale"].count()):
            said = self.w["ui_scale"].itemData(i)
            self.w["ui_scale"].setItemText(i, tr("scale.auto_word") if said == AUTO else tr("settings_tab.percent", n=round(float(said) * PERCENT)))
        for kind, lab in self.flask_names.items():
            lab.setText(tr(bs.LABELS[kind]))
        for (_kind, axis), spin in self.flasks.items():
            spin.setPrefix(tr("settings_tab.flask_width" if axis == W else "settings_tab.flask_height") + " ")
        self.w["background"].retranslate(tr)
        self.preview.retranslate(tr)
        self.lite.retranslate(tr)
        self.keys.retranslate(tr)
        self.radial.retranslate(tr)
        self.rolls.retranslate(tr)
        self._show()
        self.fit_content()

    def fit_content(self):
        """The list is as wide as its longest name; no control of a section is cut at the side."""
        self.sections.ensurePolished()
        bar = self.sections.verticalScrollBar().sizeHint().width()
        self.sections.setFixedWidth(self.sections.sizeHintForColumn(0) + self.sections.fontMetrics().height() + bar)
        for i in range(self.stack.count()):
            area = self.stack.widget(i)
            for w in area.widget().findChildren(QWidget):
                w.ensurePolished()
            area.setMinimumWidth(area.widget().minimumSizeHint().width() + bar)

    def sizeHint(self):
        scale = asc.number(self.session) if self.session is not None else 1.0
        return QSize(*(int(v * scale) for v in SHELL["settings_size"])).expandedTo(self.minimumSizeHint())

    def refresh(self, session):
        self.session = session
        self._show()
        look = (asc.number(session),) + tuple(session.setting(k) for k in ("font_size", "density"))
        if look != self.measured and self._tr is not None:
            self.measured = look
            self.fit_content()

    def _pick(self, combo, value):
        i = combo.findData(value)
        combo.setCurrentIndex(max(0, i))

    def _show_theme(self, s):
        box = self.w["theme"]
        box.clear()
        for tid, name, _layer, _warn in s.themes_view()["themes"]:
            box.addItem(tab_logic.label(self._tr, "theme." + tid, name or tid), tid)   # p62: shipped in Russian
        box.addItem(self._tr("menu.theme_follow_system"), SYSTEM)
        self._pick(box, SYSTEM if s.setting("theme_follow_system") else s.setting("theme"))

    def _show(self):
        if self._tr is None or self.session is None:
            return
        s, w = self.session, self.w
        self._busy = True
        try:
            self._show_theme(s)
            for key in ("language", "font_family", "font_family_numbers", "journal_mode", "resource_style", "density",
                        "default_mode", "big_tabs", "abbreviations"):
                self._pick(w[key], s.setting(key))
            self._pick(w["ui_scale"], AUTO if asc.is_auto(s) else str(asc.number(s)))
            for key in ("hints_off", "autosave"):
                w[key].setChecked(bool(s.setting(key)))
            for key in ("font_size", "backups_count"):
                w[key].setValue(int(s.setting(key)))
            w["backups_folder"].setText(str(s.setting("backups_folder")))
            self.size.setValue(int(s.setting("font_size")))
            self.size_value.setText(str(int(s.setting("font_size"))))
            for (kind, axis), spin in self.flasks.items():
                spin.setValue(int(bs.size(s, kind)[axis]))
            quick = qc.view(s)
            for key in ("cells", "columns"):
                w["quick_" + key].setValue(quick[key])
            self._lock_sizes(bool(s.editor_mode))
            w["editor_mode"].setChecked(bool(s.editor_mode))
            editing = bool(s.editor_mode) and s.character is not None       # package 41 (owner decision 2)
            w["rule_constants"].setVisible(editing)
            self.labels["rule_constants"].setVisible(editing)
            w["background"].refresh(s)
            self.preview.refresh(s)
            self.lite.refresh(s)
            self.keys.refresh(s)
            self.radial.refresh(s)
            self.rolls.refresh(s)
        finally:
            self._busy = False
