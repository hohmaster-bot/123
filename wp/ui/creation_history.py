"""Step 5 of the creation window (package 82 B4): the drives ("left X of 12", a principle from level 2) and the
player's quirks as free entries."""
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QCheckBox, QLineEdit, QSpinBox

from wp.app import creation_view as cv
from wp.app import org_data
from wp.app import ui_data
from wp.ui import components as cp
from wp.ui import creation_widgets as cw
from wp.ui import popups


def type_name(entry, lang):
    return (entry.get("name_i18n") or {}).get(lang) or entry.get("name") or entry["id"]


class HistoryPage(cw.Page):
    def change(self, key, value):
        QTimer.singleShot(0, self, lambda: self.session.change(**{key: value}))

    def set_drive(self, at, **values):
        drives = [dict(d) for d in self.win.draft["drives"]]
        drives[at].update(values)
        if drives != self.win.draft["drives"]:
            self.change("drives", drives)

    def drop(self, key, at):
        self.change(key, [x for i, x in enumerate(self.win.draft[key]) if i != at])

    def add_drive(self, dtype="", name=""):
        if not (dtype or name.strip()):
            return
        drive = {"dtype": dtype, "name": name.strip(), "level": 1, "principle": ""}
        self.change("drives", self.win.draft["drives"] + [drive])

    def add_quirk(self, name, text=""):
        if name.strip():
            self.change("quirks", self.win.draft["quirks"] + [{"name": name.strip(), "text": text.strip()}])

    def build(self, lay):
        lay.addWidget(self.drives())
        lay.addWidget(self.quirks())
        if org_data.shown(self.session):       # package 84: the organisations, only with the brand line
            lay.addWidget(self.orgs())
        lay.addStretch(1)

    def drives(self):
        tr, draft = self.tr, self.win.draft
        lang = self.win.lang()
        types = {e["id"]: e for e in cv.entries(self.session, "drive_types")}
        box, lay = cw.frame(tr("creation.drives"))
        left = cv.drives_left(draft)
        total = tr("creation.drives_left", left=left, total=cv.drive_points())
        line = cw.label(total, "big")
        if left < 0:
            cp.state(line, cp.ERROR)
        lay.addWidget(line)
        for i, d in enumerate(draft["drives"]):
            entry = types.get(d.get("dtype"))
            title = cw.label(type_name(entry, lang) if entry else d.get("name", ""), "row_label", False)
            if entry:
                title.setToolTip(str(entry.get("description", "")))
            level = QSpinBox()
            level.setRange(1, cv.drive_points())
            level.setKeyboardTracking(False)
            level.setValue(int(d.get("level", 1)))
            level.setProperty(cw.FOCUS, "drive%d" % i)
            level.valueChanged.connect(lambda v, k=i: self.set_drive(k, level=v))
            lay.addWidget(cw.flow(title, cw.label(tr("creation.drive_level"), "muted", False), level,
                                  cw.button("\u2715", lambda k=i: self.drop("drives", k), focus="drive%dx" % i,
                                            tip=tr("creation.remove"))))
            if int(d.get("level", 1)) >= cv.principle_level():
                field = QLineEdit(d.get("principle", ""))
                field.setPlaceholderText(tr("creation.principle"))
                field.setProperty(cw.FOCUS, "principle%d" % i)
                field.editingFinished.connect(lambda f=field, k=i: self.set_drive(k, principle=f.text().strip()))
                lay.addWidget(field)
        combo = popups.Combo()
        taken = {d.get("dtype") for d in draft["drives"]}
        for tid, entry in types.items():
            if tid not in taken:
                combo.addItem(type_name(entry, lang), tid)
                combo.setItemData(combo.count() - 1, str(entry.get("description", "")), Qt.ToolTipRole)
        combo.setProperty(cw.FOCUS, "drive_type")
        lay.addWidget(cw.flow(combo, cw.button(tr("creation.add_drive"), lambda: self.add_drive(combo.currentData() or ""),
                                              focus="add_drive")))
        own = QLineEdit()
        own.setPlaceholderText(tr("creation.own_drive"))
        own.setProperty(cw.FOCUS, "own_drive")
        lay.addWidget(cw.flow(own, cw.button(tr("creation.add_own_drive"), lambda: self.add_drive(name=own.text()),
                                             focus="add_own_drive")))
        return box

    def set_org(self, at, **values):
        rows = [dict(o) for o in self.win.draft.get("orgs", ())]
        rows[at].update(values)
        self.change("orgs", rows)

    def tick(self, at, lid, on):
        have = [x for x in self.win.draft["orgs"][at].get("ticked", ()) if x != lid]
        self.set_org(at, ticked=have + [lid] if on else have)

    def add_org(self, eid):
        if eid:
            self.change("orgs", list(self.win.draft.get("orgs", ())) + [{"id": eid, "ticked": []}])

    def orgs(self):
        tr = self.tr
        box, lay = cw.frame(tr("org.block"))
        rows = self.win.draft.get("orgs", ())
        for i, o in enumerate(rows):
            entry = ui_data.catalog_entry(self.session, org_data.KIND, o["id"]) or {"name": o["id"]}
            lay.addWidget(cw.flow(cw.label(entry["name"], "row_label", False), cw.button(
                "\u2715", lambda k=i: self.change("orgs", [x for j, x in enumerate(rows) if j != k]),
                focus="org%dx" % i, tip=tr("creation.remove"))))
            if entry.get("text"):
                lay.addWidget(cw.label("%s: %s" % (tr("org.always"), entry["text"]), "muted"))
            for line in entry.get("lines", ()):
                tick = QCheckBox("%s - %s" % (line.get("condition", ""), line.get("text", "")))
                tick.setChecked(line["lid"] in o.get("ticked", ()))
                tick.setProperty(cw.FOCUS, "org%d%s" % (i, line["lid"]))
                tick.toggled.connect(lambda on, k=i, lid=line["lid"]: self.tick(k, lid, on))
                lay.addWidget(tick)
        combo = popups.Combo()
        taken = {o["id"] for o in rows}
        for eid, name in org_data.catalog(self.session):
            if eid not in taken:
                combo.addItem(name, eid)
        combo.setProperty(cw.FOCUS, "org_choice")
        lay.addWidget(cw.flow(combo, cw.button(tr("org.add"), lambda: self.add_org(combo.currentData()), focus="add_org")))
        return box

    def quirks(self):
        tr = self.tr
        box, lay = cw.frame(tr("creation.quirks"))
        for i, q in enumerate(self.win.draft["quirks"]):
            text = q["name"] + (": " + q["text"] if q.get("text") else "")
            lay.addWidget(cw.flow(cw.label(text, "row_label", False), cw.button(
                "\u2715", lambda k=i: self.drop("quirks", k), focus="quirk%dx" % i, tip=tr("creation.remove"))))
        name, text = QLineEdit(), QLineEdit()
        name.setPlaceholderText(tr("creation.quirk_name"))
        name.setProperty(cw.FOCUS, "quirk_name")
        text.setPlaceholderText(tr("creation.quirk_text"))
        text.setProperty(cw.FOCUS, "quirk_text")
        lay.addWidget(name)
        lay.addWidget(text)
        lay.addWidget(cw.flow(cw.button(tr("creation.add_quirk"), lambda: self.add_quirk(name.text(), text.text()),
                                        focus="add_quirk")))
        return box

