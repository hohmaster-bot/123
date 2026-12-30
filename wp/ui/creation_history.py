"""Step 5 of the creation window (package 82 B4, 102 A10): the drives as strips 0..5 ("left X of 12", a principle from level 2), as many stories as
he likes, the quirks. The brands are no part of it any more: they come with the things and stand under "Narrative"."""
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLineEdit, QPlainTextEdit

from wp.app import creation_view as cv
from wp.ui import auto_scale as asc
from wp.ui import components as cp
from wp.ui import creation_widgets as cw
from wp.ui import ns_parts as np

DIGIT, STORY_LINES, TYPED = 26, 5, 400                     # px at scale 1 of a digit; the lines of a story; ms after the last letter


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
        lay.addWidget(self.stories())
        lay.addWidget(self.quirks())
        lay.addStretch(1)

    # ------------------------------------------------------------ the drives: the strip 0..5 of the page "Drives" (package 80), free here
    def drives(self):
        tr, draft = self.tr, self.win.draft
        lang, scale = self.win.lang(), asc.number(self.win.main.session)
        types = {e["id"]: e for e in cv.entries(self.session, "drive_types")}
        most = self.session.view("notebook")["drive_summary"]["max"]
        box, lay = cw.frame(tr("creation.drives"))
        left = cv.drives_left(draft)
        self.total = cw.label(tr("creation.drives_left", left=left, total=cv.drive_points()), "big")
        if left < 0:
            cp.state(self.total, cp.ERROR)
        lay.addWidget(self.total)
        grid = QGridLayout()
        grid.setColumnStretch(2, 1)
        lay.addLayout(grid)
        mine = {d["dtype"]: i for i, d in enumerate(draft["drives"]) if d.get("dtype")}
        rows = [(tid, type_name(e, lang), str(e.get("description", "")), mine.get(tid)) for tid, e in types.items()]
        rows += [("", d.get("name", ""), "", i) for i, d in enumerate(draft["drives"]) if not d.get("dtype")]
        self.strips = {}
        for n, (tid, name, about, at) in enumerate(rows):
            level = 0 if at is None else int(draft["drives"][at].get("level", 0))
            word = cw.label(name, "row_label", False)
            word.setToolTip(about)
            strip = self.strips[tid or name] = np.Levels(lambda v, t=tid, x=name, k=at: self.to_level(t, x, k, v))
            strip.put([(v, str(v)) for v in range(most + 1)], level)
            strip.set_scale(scale)
            strip.setFixedWidth(round(DIGIT * scale) * (most + 1))
            grid.addWidget(word, n, 0)
            grid.addWidget(strip, n, 1)
            if level >= cv.principle_level():
                field = QLineEdit(draft["drives"][at].get("principle", ""))
                field.setPlaceholderText(tr("creation.principle"))
                field.setProperty(cw.FOCUS, "principle_" + (tid or name))
                field.editingFinished.connect(lambda f=field, k=at: self.set_drive(k, principle=f.text().strip()))
                grid.addWidget(field, n, 2)
        own = QLineEdit()
        own.setPlaceholderText(tr("creation.own_drive"))
        own.setProperty(cw.FOCUS, "own_drive")
        lay.addWidget(cw.flow(own, cw.button(tr("creation.add_own_drive"), lambda: self.add_drive(name=own.text()),
                                             focus="add_own_drive")))
        return box

    def to_level(self, dtype, name, at, level):
        """A press on a digit: free, 0 takes the drive away."""
        if at is None:
            return self.change("drives", self.win.draft["drives"] + [{"dtype": dtype, "name": "" if dtype else name, "level": level, "principle": ""}]) if level else None
        return self.set_drive(at, level=level) if level else self.drop("drives", at)

    # ------------------------------------------------------------ the stories: as many as he likes
    def set_story(self, at, **values):
        rows = [dict(x) for x in self.win.draft.get("stories", ())]
        if 0 <= at < len(rows) and dict(rows[at], **values) != rows[at]:
            rows[at].update(values)
            self.change("stories", rows)

    def stories(self):
        tr = self.tr
        box, lay = cw.frame(tr("creation.stories"))
        for i, x in enumerate(self.win.draft.get("stories", ())):
            name, text = QLineEdit(x.get("name", "")), QPlainTextEdit(x.get("text", ""))
            name.setPlaceholderText(tr("creation.story_name"))
            name.setProperty(cw.FOCUS, "story%d" % i)
            name.editingFinished.connect(lambda f=name, k=i: self.set_story(k, name=f.text().strip()))
            text.setPlaceholderText(tr("creation.story_text"))
            text.setProperty(cw.FOCUS, "story_text%d" % i)
            text.setTabChangesFocus(True)
            text.setFixedHeight(text.fontMetrics().lineSpacing() * STORY_LINES)
            text.textChanged.connect(lambda f=text, k=i: self.typed(f, k))
            line = QHBoxLayout()
            line.addWidget(name, 1)
            line.addWidget(cw.button("\u2715", lambda k=i: self.drop("stories", k), focus="story%dx" % i, tip=tr("creation.remove")))
            lay.addLayout(line)
            lay.addWidget(text)
        lay.addWidget(cw.flow(cw.button(tr("ns.story.add.story"), lambda: self.change(
            "stories", list(self.win.draft.get("stories", ())) + [{"name": "", "text": ""}]), focus="add_story")))
        return box

    def typed(self, field, at):
        """The draft takes the text a moment after the last letter."""
        QTimer.singleShot(TYPED, field, lambda now=field.toPlainText(): field.toPlainText() == now and self.set_story(at, text=now.strip()))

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

