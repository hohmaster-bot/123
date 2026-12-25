"""The window "Creation of a character" (package 82; RULES/creation.md, ARCH/creation.md): a narrow column of step
buttons on the left with "Preview" and "Create" under them, the step on the right with the numbers of the draft in a
line at its bottom. The window works on a DraftSession: the parts of the program it reuses see it as the open session
of a window (messages, questions, texts), the program window behind keeps its own character."""
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (QComboBox, QDialog, QFrame, QHBoxLayout, QPushButton, QStackedWidget, QVBoxLayout,
                               QWidget)

from wp.app import creation as cr
from wp.app import creation_view as cv
from wp.app import module_view as mv
from wp.i18n import names
from wp.app.creation_session import DraftSession, numbers
from wp.ui import components as cp
from wp.ui import creation_widgets as cw
from wp.ui.dialog_size import SizedDialog
from wp.ui.window import MainWindow

COLUMN = 210                           # px of the column of the steps at scale 1 (UI)
LEAST = (1000, 640)                    # the first size of the window at scale 1 (UI)


class CreationWindow(SizedDialog, QDialog):
    LEAST = LEAST

    # the messages and questions of the program window, shown over this window
    tr = MainWindow.tr
    lang = MainWindow.lang
    message = MainWindow.message
    refusal = MainWindow.refusal
    ask = MainWindow.ask
    ask_text = MainWindow.ask_text
    ask_int = MainWindow.ask_int
    ask_choice = MainWindow.ask_choice
    choice_box = MainWindow.choice_box
    ask_path = MainWindow.ask_path
    session_settings = MainWindow.session_settings
    set_setting = MainWindow.set_setting

    def __init__(self, main, draft=None):
        super().__init__(main)
        self.main, self.quiet = main, main.quiet
        self.session = main.session    # the texts before the draft is built
        self.answer, self.answer_text, self.answer_choice = False, "", ""
        self.messages = []
        self.draft = draft or cr.new_draft(main.session.setting("creation_rules") or cr.data()["default_rules"])
        self.session = DraftSession(main.session, self.draft, self.tr("creation.notes_name"))
        self.look = None               # the design of the new character (None: the look of the program)
        self.created = ""              # the name of the character made here
        self.step, self.preview = 0, None
        self.seen = None               # the numbers before the last change
        self.page_windows = {}
        self.searches = {}             # the search field of a list by its tile: kept over rebuilds
        self.setWindowTitle(self.tr("creation.title"))
        self.setWindowFlags(self.windowFlags() | Qt.WindowMaximizeButtonHint)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.stack = QStackedWidget()          # 0: the creation, 1: the preview
        outer.addWidget(self.stack)
        self.stack.addWidget(self._editor())
        self.session.subscribe(self._changed)
        names.follow(self.session)                 # package 86 N: the words of the new character's rules
        self.named = names.mid()
        for keys, way in (("Ctrl+Up", -1), ("Ctrl+Down", 1)):
            QShortcut(QKeySequence(keys), self, activated=lambda w=way: self.go(self.step + w))
        self.steps_back = [QShortcut(QKeySequence(keys), self, activated=way)           # package 87B
                           for keys, way in (("Ctrl+Z", self.undo), ("Ctrl+Y", self.redo))]
        self.setup_size(main, "creation")
        self.go(0)

    # ------------------------------------------------------------ the two parts
    def _editor(self):
        from wp.ui.creation_basics import BasicsPage
        from wp.ui.creation_history import HistoryPage
        from wp.ui.creation_pick import ClassPage, RacePage
        from wp.ui.creation_things import ThingsPage
        from wp.ui.creation_training import TrainingPage
        root = QWidget()
        row = QHBoxLayout(root)
        self.column = QFrame()
        self.column.setObjectName("block")
        left = QVBoxLayout(self.column)
        self.buttons = []
        for i, sid in enumerate(cv.STEPS):
            b = QPushButton()
            b.setCheckable(True)
            b.setAutoDefault(False)
            b.clicked.connect(lambda _=False, n=i: self.go(n))
            left.addWidget(b)
            self.buttons.append(b)
        left.addStretch(1)
        self.module_label = cw.label("", "muted")         # package 86 F4: whose things are offered
        self.module_box = QComboBox()
        self.module_box.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.module_box.activated.connect(lambda _=0: self.choose_module(self.module_box.currentData()))
        left.addWidget(self.module_label)
        left.addWidget(self.module_box)
        self.undo_button = cw.button("", self.undo, small=False)
        left.addWidget(self.undo_button)
        self.preview_button = cw.button("", self.open_preview, small=False)
        self.create_button = cw.button("", self.create, kind=cp.PRIMARY, small=False)
        left.addWidget(self.preview_button)
        left.addWidget(self.create_button)
        row.addWidget(self.column)
        right = QVBoxLayout()
        row.addLayout(right, 1)
        self.head = cw.label("", "title")
        self.about = cw.label("", "muted")
        right.addWidget(self.head)
        right.addWidget(self.about)
        self.pages = [cls(self) for cls in (BasicsPage, RacePage, ClassPage, TrainingPage, HistoryPage, ThingsPage)]
        self.area = QStackedWidget()
        for page in self.pages:
            self.area.addWidget(page)
        right.addWidget(self.area, 1)
        self.numbers = cw.label("", "muted")
        self.change = cw.label("", "")
        right.addWidget(self.numbers)
        right.addWidget(self.change)
        return root

    # ------------------------------------------------------------ steps
    def go(self, step):
        self.step = max(0, min(len(self.pages) - 1, step))
        self.area.setCurrentIndex(self.step)
        self.session.section = cr.THINGS if cv.STEPS[self.step] == "things" else ""
        self.retitle()
        self.pages[self.step].refresh()
        self.update_column()
        self.update_numbers()

    def choose_module(self, value):
        mv.put(mv.mid_of(self.session), value)
        self._changed(None)

    def fill_modules(self):
        mid = mv.mid_of(self.session)
        self.module_label.setText(self.tr("catalog.field.module"))
        self.module_box.clear()
        for v, text in mv.options(self.tr, mid):
            self.module_box.addItem(text, v)
        self.module_box.setCurrentIndex(max(0, self.module_box.findData(mv.choice(mid))))

    def retitle(self):
        sid = cv.STEPS[self.step]
        self.head.setText(self.tr("creation.step_title", n=self.step + 1, name=self.tr("creation.steps." + sid)))
        self.about.setText(self.tr("creation.about." + sid))
        self.undo_button.setText(self.tr("journal.undo"))
        self.undo_button.setToolTip(self.tr("creation.undo_tip"))
        self.preview_button.setText(self.tr("creation.preview"))
        self.create_button.setText(self.tr("creation.create"))

    def extra(self, sid):
        ch = self.session.character
        if sid == "training":
            return self.tr("creation.left", n=ch.training)
        if sid == "things":
            return self.tr("creation.left_money", n=ch.coins, unit=self.money_name())
        return ""

    def money_name(self):
        key = cr.rule_data(self.draft["rules"]).get("money_name")
        return self.tr(key) if key else ""

    def update_column(self):
        self.undo_button.setEnabled(bool(self.session.past))
        self.fill_modules()
        signs = {cv.DONE: cp.KINDS["signs"]["success"], cv.QUESTION: cp.KINDS["signs"]["warning"], cv.EMPTY: ""}
        for i, (sid, mark, words) in enumerate(cv.marks(self.tr, self.session)):
            b = self.buttons[i]
            text = "%d. %s %s" % (i + 1, self.tr("creation.steps." + sid), signs[mark])
            extra = self.extra(sid)
            b.setText(text.rstrip() + ("\n" + extra if extra else ""))
            b.setToolTip(words)
            b.setChecked(i == self.step)
        scale = float(self.main.session.setting("ui_scale"))
        need = max([b.sizeHint().width() for b in self.buttons] + [self.create_button.sizeHint().width()])
        self.column.setFixedWidth(max(int(COLUMN * scale), need + self.column.layout().contentsMargins().left() * 2))

    def update_numbers(self):
        now = numbers(self.session)
        parts = [self.tr("creation.pair", name=self.tr("creation.num." + k), value=now[k]) for k in cv.NUMBERS]
        self.numbers.setText("   ".join(parts))
        if self.seen is not None and self.seen != now:
            self.change.setText(cv.change_text(self.tr, self.seen, now))
        self.seen = now

    def undo(self):
        self.session.undo()

    def redo(self):
        self.session.redo()

    def _changed(self, _topics):
        """The draft was built again (or a catalog changed): the shown step, the marks and the numbers."""
        if names.mid() != self.named:
            self.named = names.mid()
            self.retitle()
        self.pages[self.step].refresh()
        self.update_column()
        self.update_numbers()

    # ------------------------------------------------------------ preview, create, close
    def open_preview(self):
        from wp.ui.creation_preview import Preview
        if self.preview is None:
            for key in self.steps_back:            # the hero of the preview has its own
                key.setEnabled(False)
            self.preview = Preview(self)
            self.stack.addWidget(self.preview)
            self.stack.setCurrentWidget(self.preview)

    def close_preview(self):
        if self.preview is None:
            return
        view, self.preview = self.preview, None
        for key in self.steps_back:
            key.setEnabled(True)
        self.stack.setCurrentIndex(0)
        self.stack.removeWidget(view)
        view.shut()
        self.preview_button.setFocus()

    def create(self):
        from wp.ui.creation_finish import create
        return create(self)

    def focus_name(self):
        """The cursor into the field of the name (step 1)."""
        self.go(0)
        self.pages[0].focus_name()

    def remember(self):
        """The rule set chosen here is the default of the next new character (B4)."""
        if self.main.session.setting("creation_rules") != self.draft["rules"]:
            self.main.set_setting("creation_rules", self.draft["rules"])

    def keep(self):
        """The draft is kept by itself when the window closes (D1)."""
        from wp.app import creation_drafts
        if not self.created:
            creation_drafts.keep(self.main.session, self.draft)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            return                     # never "Create" by accident
        if event.key() == Qt.Key_Escape and self.preview is not None:
            self.close_preview()
            return
        super().keyPressEvent(event)

    def done(self, result):
        self.close_preview()
        self.keep()
        self.remember()
        names.unfollow(self.session)
        self.main.creation = None
        super().done(result)
        QTimer.singleShot(0, self, self.deleteLater)


def open_creation(main, draft=None):
    """Character > New character: the window (one at a time). Tests (quiet) get it without showing it."""
    win = getattr(main, "creation", None)
    if win is None:
        win = main.creation = CreationWindow(main, draft)
    if not main.quiet:
        win.setWindowModality(Qt.WindowModal)
        win.show()
        win.raise_()
    return win
