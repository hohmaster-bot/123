"""Package 52 Part 3 (owner): the Class tab, trimmed. It shows only: the class record (name, level, mana, BAB, base
saves, caster type), each number with its source (the class name: D-SRC, Sources), the professionalism number, the
tower "X of Y used", package 54: the max circle (its source: the class table / a progression / own) and the
buttons "Class magic" (the circle progression and the class mana by the table or by hand, set_class_magic) and "Own
class" (a class record made by hand, set_own_class), and the player's OWN abilities with the button "Add own ability" (owner: "Class abilities are
NOT built by us: the player creates his own"). An own ability is a permanent effect (the effect editor), an on / off
buff (its own status: switched on the statuses panel; the effects of that status) or an active (a panel button,
use_active, with the charges and the live number on hover). Every change is a command (add_own_ability, the short
form feats_own, the effect editor): journal, undo, saved with the character.
"""
from PySide6.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QFormLayout, QGridLayout, QLabel, QLineEdit,
                               QPlainTextEdit, QSpinBox, QVBoxLayout)

from wp.app import gear_data as cc
from wp.ui import gear_logic as gl
from wp.ui.pool_rows import PoolRows
from wp.ui.tab_pages import Page

CHARGES_MAX = 1000                     # the spin box range (an input limit, not a rule)
MANA_MAX = 100000                      # the spin box range of the typed class mana (an input limit, not a rule)
LEVELS = 20                            # the rows of the own circle table (levels 1..20, the class tables' length)
TOP_CIRCLE = 9                         # the spin box range of a circle (circles 0-9, package 16 B)
TABLE_COLS = 5
PERCENT = 100                          # the default damage percent of an own metamagic (no change)


def class_lines(tr, s):
    """The lines of the class record: (text) each with its source."""
    ch = s.character
    v = s.view("class")
    head = v["class"]
    rec = cc.class_record(s)
    if not head or rec is None:
        return [tr("class_tab.no_class")]
    src = head.get("name") or head.get("id")
    nums, caster = rec
    out = [tr("class_tab.record", name=src, level=ch.level)]
    magic = cc.class_magic(s)
    for k, val in nums:
        source = src
        if k == "mana":                    # package 54/55: the class table, a mana progression, "vruchnuyu", none
            mode, name = magic["mana_source"]
            source = {magic["manual_mode"]: tr("class_tab.src.manual"),
                      magic["progression_mode"]: tr("class_tab.src.mana_progression", name=name),
                      magic["none_mode"]: tr("class_tab.src.none")}.get(mode, tr("class_tab.src.table", name=src))
        out.append(tr("class_tab.number", label=tr("class_tab.n." + k), value=val, source=source))
    out.append(max_circle_line(tr, magic))
    out.append(tr("class_tab.number", label=tr("class_tab.n.caster"),
                  value=tr("class_tab.caster." + (caster or "none")), source=src))
    out.append(tr("class_tab.professionalism", n=v["professionalism"]))
    gear = s.view("items")["gear"]
    out.append(gl.counter(tr, "gear.tower_counter", *gear["tower"]))
    return out


def max_circle_line(tr, magic):
    """Package 54: "Maksimal'nyj krug: 1 (istochnik: Volshebnik, tablica klassa)"."""
    kind, name = magic["circle_source"]
    if magic["max_circle"] is None:
        return tr("class_tab.max_circle_none")
    source = {"class": tr("class_tab.src.table", name=name), "progression": tr("class_tab.src.progression", name=name),
              magic["own"]: tr("class_tab.src.own")}.get(kind, name)
    return tr("class_tab.number", label=tr("class_tab.n.max_circle"), value=magic["max_circle"], source=source)


class ClassMagicDialog(QDialog):
    """Package 54 (owner: "bez kataloga nastroit' sebe togo zhe otstupnika (stavit', naprimer, manu vruchnuyu i vybrat'
    progressiyu krugov)"): the circle progression (the class tables / own: a level -> circle table the player fills)
    and the class mana (by the class table / typed by hand)."""

    def __init__(self, win, tr, magic):
        super().__init__(win)
        self.magic = magic
        self.setWindowTitle(tr("class_tab.magic_title"))
        lay = QVBoxLayout(self)
        form = QFormLayout()
        self.progression = QComboBox()
        self.progression.addItem(tr("class_tab.prog.class"), "")
        for cid, name in magic["progressions"]:
            self.progression.addItem(name, cid)
        self.progression.addItem(tr("class_tab.prog.own"), magic["own"])
        i = self.progression.findData(magic["progression"])
        self.progression.setCurrentIndex(max(0, i))
        form.addRow(tr("class_tab.magic.progression"), self.progression)
        self.mana_mode = QComboBox()           # package 55 (Q393): only the modes this class may choose
        for mode in magic["mana_modes"]:
            self.mana_mode.addItem(tr("class_tab.mana." + mode), mode)
        self.mana_mode.setCurrentIndex(max(0, self.mana_mode.findData(magic["mana_mode"])))
        form.addRow(tr("class_tab.magic.mana_mode"), self.mana_mode)
        self.mana_class = QComboBox()          # package 55: the class whose MANA table is used (separate from circles)
        for cid, name in magic["mana_progressions"]:
            self.mana_class.addItem(name, cid)
        self.mana_class.setCurrentIndex(max(0, self.mana_class.findData(magic["mana_progression"])))
        form.addRow(tr("class_tab.magic.mana_class"), self.mana_class)
        self.mana = QSpinBox()
        self.mana.setRange(0, MANA_MAX)
        self.mana.setValue(int(magic["typed_mana"]))
        form.addRow(tr("class_tab.magic.mana"), self.mana)
        lay.addLayout(form)
        lay.addWidget(QLabel(tr("class_tab.magic.table")))
        grid = QGridLayout()
        self.levels = []
        table = tuple(magic["table"])
        for lvl in range(1, LEVELS + 1):
            box = QSpinBox()
            box.setRange(0, TOP_CIRCLE)
            box.setPrefix(tr("class_tab.magic.level", n=lvl))
            box.setValue(int(table[min(lvl, len(table)) - 1]) if table else 0)
            grid.addWidget(box, (lvl - 1) // TABLE_COLS, (lvl - 1) % TABLE_COLS)
            self.levels.append(box)
        lay.addLayout(grid)
        self.progression.currentIndexChanged.connect(lambda _i: self._enable())
        self.mana_mode.currentIndexChanged.connect(lambda _i: self._enable())
        self._enable()
        box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        lay.addWidget(box)

    def _enable(self):
        own = self.progression.currentData() == self.magic["own"]
        for b in self.levels:
            b.setEnabled(own)
        self.mana.setEnabled(self.mana_mode.currentData() == self.magic["manual_mode"])
        self.mana_class.setEnabled(self.mana_mode.currentData() == self.magic["progression_mode"])

    def params(self):
        p = {"progression": self.progression.currentData(), "mana_mode": self.mana_mode.currentData()}
        if p["progression"] == self.magic["own"]:
            p["circle_table"] = [b.value() for b in self.levels]
        if p["mana_mode"] == self.magic["manual_mode"]:
            p["mana"] = self.mana.value()
        if p["mana_mode"] == self.magic["progression_mode"]:
            p["mana_progression"] = self.mana_class.currentData()
        return p


class OwnAbilityDialog(QDialog):
    """The form of a new own ability: name, text, kind (permanent / on-off / active), charges and their recharge, a
    number shown on the hover of the active (a name and a formula)."""

    def __init__(self, win, tr):
        super().__init__(win)
        self.setWindowTitle(tr("class_tab.own_title"))
        lay = QVBoxLayout(self)
        form = QFormLayout()
        self.title, self.text = QLineEdit(), QPlainTextEdit()
        self.mode, self.recharge = QComboBox(), QComboBox()
        for m in cc.MODES:
            self.mode.addItem(tr("class_tab.mode." + m), m)
        for r in cc.RECHARGES:
            self.recharge.addItem(tr("class_tab.recharge." + r), r)
        self.charges = QSpinBox()
        self.charges.setRange(0, CHARGES_MAX)
        self.number_name, self.number_formula = QLineEdit(), QLineEdit()
        self.meta_circles, self.meta_effect, self.meta_pct = QSpinBox(), QLineEdit(), QSpinBox()   # package 54
        self.meta_circles.setRange(0, TOP_CIRCLE)
        self.meta_pct.setRange(0, CHARGES_MAX)
        self.meta_pct.setValue(PERCENT)
        for key, w in (("name", self.title), ("text", self.text), ("mode", self.mode), ("charges", self.charges),
                       ("recharge", self.recharge), ("number_name", self.number_name),
                       ("number_formula", self.number_formula), ("meta_circles", self.meta_circles),
                       ("meta_effect", self.meta_effect), ("meta_pct", self.meta_pct)):
            form.addRow(tr("class_tab.own." + key), w)
        lay.addLayout(form)
        box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        lay.addWidget(box)

    def params(self):
        return {"title": self.title.text().strip(), "text": self.text.toPlainText(), "mode": self.mode.currentData(),
                "charges_max": self.charges.value(), "recharge": self.recharge.currentData(),
                "number_name": self.number_name.text().strip(), "number_formula": self.number_formula.text().strip(),
                "metamagic_circles": self.meta_circles.value(), "metamagic_effect": self.meta_effect.text().strip(),
                "metamagic_damage_percent": self.meta_pct.value()}


class ClassPage(Page):
    TAB = "class"
    COLS = ("name", "mode", "charges")
    ACTIONS = ("add_own", "own_edit", "effects", "class_magic", "own_class", "toggle", "status_edit")
    pools, dialog = None, None             # package 68: the PoolRows and its last dialog

    def show_data(self, tr, s):
        self.summary.setText("\n".join(class_lines(tr, s)))
        from wp.app import number_tips as nt      # package 59 (GP31): the tower line "zanyato X iz Y" by its parts
        self.summary.setToolTip(nt.tip(tr, s, "base_slots"))
        own = [f for f in s.character.feats if f.source == cc.OWN]
        rows = [(f.fid,) for f in own]
        self.fill(rows, [(f.title or f.fid, self.mode_text(tr, f),
                          "" if f.usage is None else "%d/%d" % (f.usage.charges_current, f.usage.charges_max))
                         for f in own])
        for r, f in enumerate(own):
            self.table.item(r, 0).setToolTip(f.text)
        if self.pools is None:                    # package 68: the resources whose place is this tab
            self.pools = PoolRows(self)
            self.layout().insertWidget(1, self.pools)
        self.pools.show_rows(tr, s)
        self.buttons["add_own"].setEnabled(True)
        self.buttons["class_magic"].setEnabled(cc.class_magic(s) is not None)      # package 54
        self.buttons["own_class"].setEnabled(True)

    def toggle_status(self, f):
        """Package 56: the status of an on / off ability (the SAME record the status window switches), or None."""
        sid = next((b.split(":", 1)[1] for b in f.brought if b.startswith("statuses:")), "")
        return next((s for s in self.session.character.statuses if s.sid == sid), None) if sid else None

    def mode_text(self, tr, f):
        text = tr("class_tab.mode." + self.mode_of(f))
        st = self.toggle_status(f)
        if st is None:
            return text
        if not st.active:
            return tr("class_tab.toggle_off", mode=text)
        return tr("class_tab.toggle_rounds" if st.duration == "ticks" else "class_tab.toggle_on", mode=text,
                  n=st.remaining)

    @staticmethod
    def mode_of(f):
        if f.actives:
            return "active"
        return "toggle" if any(b.startswith("statuses:") for b in f.brought) else "permanent"

    def feat(self, fid):
        return next((f for f in self.session.character.feats if f.fid == fid), None)

    def act(self, key):
        win = self.block.win
        if key == "class_magic":
            magic = cc.class_magic(self.session)
            if win is None or magic is None:
                return None
            dlg = self.magic_dialog = ClassMagicDialog(win, self._tr, magic)
            dlg.accepted.connect(lambda: self.run("set_class_magic", **dlg.params()))
            if not win.quiet:
                dlg.open()
            return dlg
        if key == "own_class":
            if win is None:
                return None
            from PySide6.QtWidgets import QInputDialog
            dlg = self.own_class_dialog = QInputDialog(win)
            dlg.setWindowTitle(self._tr("class_tab.own_class_title"))
            dlg.setLabelText(self._tr("class_tab.own_class_name"))
            dlg.accepted.connect(lambda: self.run("set_own_class", name=dlg.textValue()))
            if not win.quiet:
                dlg.open()
            return dlg
        if key == "add_own":
            if win is None:
                return None
            dlg = OwnAbilityDialog(win, self._tr)
            self.own_dialog = dlg
            dlg.accepted.connect(lambda: self.run("add_own_ability", **dlg.params()))
            if not win.quiet:
                dlg.open()
            return dlg
        row = self.selected()
        f = self.feat(row[0]) if row is not None else None
        if f is None or win is None:
            return None
        if key == "own_edit":
            from wp.ui.form_dialog import open_form
            return open_form(win, "feats_own", f.fid, title=self._tr("tabs_page.edit_record"))
        st = self.toggle_status(f)
        if key in ("toggle", "status_edit"):      # package 56: on / off here AND in the status window (one state)
            if st is None:
                return None
            if key == "status_edit":
                from wp.ui.form_dialog import open_form
                return open_form(win, "statuses_own", st.sid, title=self._tr("status_window.edit"))
            if st.active:
                return self.run("remove_status", sid=st.sid)
            ticks = None
            if st.duration == "ticks" and not st.full_ticks:
                ticks = win.ask_int(self._tr("status_window.title"),
                                    self._tr("status_window.ask.rounds", name=st.name), 1)
                if not ticks:
                    return None
            return self.run("activate_status", sid=st.sid, ticks=ticks)
        status = next((b.split(":", 1)[1] for b in f.brought if b.startswith("statuses:")), "")
        return self.open_effects("statuses", status) if status else self.open_effects("feats", f.fid)
