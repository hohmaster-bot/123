"""The window of the first setup (package 97 B; drawing ergo/ux8_setup.html): the style, the size of the text, the scale, the abbreviations and
where a throw goes; at the right a real main window with an example hero that follows every choice at once. It keeps nothing of its own: every
choice is the same setting as in the settings window. It comes by itself before the very first creation of a hero (creation_start.first_start),
later: View > "Set up for me...". "Skip" and Esc = everything as it was when the window opened (at the first start: the start values)."""
import os
import shutil

from PySide6.QtCore import QRect, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QPainter, QPixmap
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget

from wp.app.session import Session
from wp.i18n import abbreviations as abb
from wp.theme import qss, themes
from wp.ui import auto_scale as asc
from wp.ui import components as cp
from wp.ui import demo, look, skins
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_parts as np
from wp.ui import theme_logic as thl
from wp.ui.dialog_size import SizedDialog
from wp.ui.ns_button import Word

FOLDER = "example-tmp"                 # beside the settings, as the trial hero of the creation; removed on leaving
KEYS = ("theme", "theme_follow_system", "font_size", asc.KEY, "abbreviations", "roll_target", "roll_read")
SIZES, SCALES, PERCENT = (13, 14, 16, 18), (1.0, 1.1, 1.25, 1.4, 1.5), 100
COPY, ROLL20 = "copy", "roll20"
SAMPLE = QSize(1366, 698)              # px of the window of the example
WINDOW, LEFT, TILE, PICTURE = QSize(1366, 720), 560, (84, 78), (74, 42)


def picture(theme, size, ratio):
    """A small live picture of a style: a window with a block, a chosen part, a main button and a bar, in its own colours and shapes."""
    toks = qss.scaled(theme)
    own = skins.fresh(toks)
    out = QPixmap(size * ratio)
    out.setDevicePixelRatio(ratio)
    p = QPainter(out)
    p.setRenderHint(QPainter.Antialiasing)
    whole = QRect(0, 0, size.width(), size.height())
    block = whole.adjusted(5, 5, -5, -5)
    pick, main, bar = QRect(10, 10, 26, 10), QRect(39, 10, 25, 10), QRect(10, 25, 54, 7)
    if own is not None:
        own.desk(p, QRectF(whole))
        own.sheet(p, block, "mini", ratio)
        own.button(p, pick, lk.PICK, skins.State(on=True))
        own.button(p, main, lk.ACT, skins.State(main=True), flat=True)
        own.bar(p, bar, 0.7, "hp")
    else:
        colour = lambda name: skins.tint(toks[name])
        p.fillRect(whole, colour("background"))
        for r, fill, line in ((block, "surface", "border"), (pick, "thumb", "accent"), (main, "accent", "accent"), (bar, "tube_empty", "control_outline")):
            p.setPen(colour(line))
            p.setBrush(colour(fill))
            p.drawRoundedRect(QRectF(r).adjusted(0.5, 0.5, -0.5, -0.5), 2, 2)
        p.fillRect(bar.adjusted(1, 1, -bar.width() // 3, -1), colour("hp"))
    p.end()
    return out


class Tile(nk.Button):
    """A style: its picture and its name under it; one of six."""

    def __init__(self, theme, name, on_pick):
        super().__init__(name, "b", look=lk.PICK)
        self.theme = theme
        self.setCheckable(True)
        self.setProperty("tile", True)
        self.clicked.connect(lambda _=False: on_pick(theme["id"]))

    def set_scale(self, scale):
        self.setFixedSize(*(round(v * scale) for v in TILE))
        self.shot = picture(self.theme, QSize(*(round(v * scale) for v in PICTURE)), self.devicePixelRatioF())

    def paintEvent(self, _event):
        p = QPainter(self)
        r, wide = self.rect(), self.shot.deviceIndependentSize().toSize()
        if skins.now() is not None:
            skins.now().counter(p, r, self.isChecked(), False, self.underMouse())
        else:
            p.setRenderHint(QPainter.Antialiasing)
            p.setPen(skins.pen(lk.ink("accent" if self.isChecked() or self.hasFocus() else "control_outline"), 2 if self.isChecked() else 1))
            p.setBrush(lk.ink("thumb" if self.isChecked() else "button_secondary"))
            p.drawRoundedRect(QRectF(r).adjusted(1, 1, -1, -1), 4, 4)
        top = (r.width() - wide.width()) // 2
        p.drawPixmap(top, top, self.shot)
        if self.hasFocus():
            p.setBrush(Qt.NoBrush)
            p.setPen(skins.pen(lk.ink("focus_ring"), 2))
            p.drawRect(r.adjusted(1, 1, -2, -2))
        f = self.face()
        p.setFont(f)
        p.setPen(self.ink())
        p.drawText(QRect(0, top + wide.height(), r.width(), r.height() - top - wide.height()), Qt.AlignCenter, self.text())
        p.end()


class Example:
    """A real main window with the example hero, never shown: it is painted into a picture."""

    def __init__(self, win):
        from wp.ui.window import MainWindow
        self.win, self.folder = win, os.path.join(os.path.dirname(os.path.abspath(win.session.user_dir)), FOLDER)
        shutil.rmtree(self.folder, ignore_errors=True)
        self.session = Session(os.path.join(self.folder, "characters"), os.path.join(self.folder, "settings"), win.session.clock)
        demo.build(self.session)
        self.follow()
        self.main = MainWindow(self.session, True, win._system_dark, preview=True)
        self.main.setAttribute(Qt.WA_DontShowOnScreen)
        self.main.resize(SAMPLE)
        self.main.show()

    def follow(self):
        """The settings and the own styles of the program; what the example must have, over them."""
        real = self.win.session
        self.session.themes = real.themes
        self.session.app = real.app
        for key, value in (("screen", "new"), ("hints_off", True), ("autosave", False)):
            self.session.settings("settings_set", key=key, value=value)

    def shot(self):
        """The picture for the settings of now."""
        self.follow()
        self.session.auto_scale = asc.WHOLE
        self.main.apply_settings()
        self.main.adapt()
        return self.main.grab()

    def close(self):
        self.main.gone = True
        self.main.close()
        self.main.deleteLater()
        shutil.rmtree(self.folder, ignore_errors=True)


class SetupWindow(SizedDialog, QDialog):
    """Its size is not remembered: a stored size would be a setting, and "nobody has chosen anything yet" would be over."""

    def __init__(self, win, first=False):
        super().__init__(win)
        self.win, self.first, self.example, self.tiles, self.heads = win, first, None, {}, []
        self.before = {k: win.session.app.values.get(k) for k in KEYS if k in win.session.app.values}
        self.waiting = QTimer(self)
        self.waiting.setSingleShot(True)
        self.waiting.timeout.connect(self.show_example)
        self._build()
        self.retranslate(win.tr)
        self.setup_size(win, "setup")
        self.waiting.start(0)

    def _least(self, _size):
        return WINDOW.width(), WINDOW.height()

    def remember(self):
        return False

    # ------------------------------------------------------------ the parts
    def _build(self):
        out = QVBoxLayout(self)
        self.title, self.note = QLabel(), nk.label("", "word")
        self.title.setObjectName("title")
        out.addWidget(self.title)
        out.addWidget(self.note)
        middle = QHBoxLayout()
        side = QWidget()
        self.left = QVBoxLayout(side)
        self._styles()
        self.strips, self.words = {}, {}
        for key in ("font_size", asc.KEY, "abbreviations", "roll_target"):
            self.words[key] = nk.label("", "title")
            self.strips[key] = np.Strip(lambda value, k=key: self.choose(k, value))
            self.left.addWidget(self.words[key])
            self.left.addWidget(self.strips[key])
        self.roll_row = QWidget()
        row = QHBoxLayout(self.roll_row)
        row.setContentsMargins(0, 0, 0, 0)
        self.read, self.check, self.facts = Word("", look=lk.LAMP), Word(), nk.label("", "word")
        self.read.setCheckable(True)
        self.read.clicked.connect(lambda on: self.choose("roll_read", bool(on)))
        self.check.clicked.connect(lambda _=False: self.check_roll20())
        self.facts.setWordWrap(True)
        row.addWidget(self.read)
        row.addStretch(1)
        row.addWidget(self.check)
        self.left.addWidget(self.roll_row)
        self.left.addWidget(self.facts)
        self.left.addStretch(1)
        self.area = QScrollArea()                    # a low screen scrolls this side; the buttons below stay seen
        self.area.setObjectName("list_area")
        self.area.setWidgetResizable(True)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        side.setObjectName("list_inner")
        self.area.setWidget(side)
        middle.addWidget(self.area)
        right = QVBoxLayout()
        self.right_head, self.shot, self.right_note = nk.label("", "title"), QLabel(), nk.label("", "word")
        self.shot.setMinimumSize(1, 1)
        self.shot.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        for w, share in ((self.right_head, 0), (self.shot, 1), (self.right_note, 0)):
            right.addWidget(w, share)
        middle.addLayout(right, 1)
        out.addLayout(middle, 1)
        end = QHBoxLayout()
        self.skip, self.go = Word(), Word(kind=cp.PRIMARY)
        self.skip.clicked.connect(lambda _=False: self.reject())
        self.go.clicked.connect(lambda _=False: self.accept())
        self.go.setDefault(True)
        end.addWidget(self.skip)
        end.addStretch(1)
        end.addWidget(self.go)
        out.addLayout(end)

    def _styles(self):
        """The two groups side by side; own styles of the player are chosen in the settings."""
        row = QHBoxLayout()
        rows = tuple((e["id"], e) for e in themes.shipped().entries)
        for group, found in themes.groups(rows):
            col, line, head = QVBoxLayout(), QHBoxLayout(), nk.section("")            # package 101, B14: a heading, never the shape of a button
            self.heads.append((group, head))
            col.addWidget(head)
            for tid, theme in found:
                t = self.tiles[tid] = Tile(theme, "", self.choose_style)
                line.addWidget(t)
            line.addStretch(1)
            col.addLayout(line)
            row.addLayout(col, 1)
        self.left.addLayout(row)

    # ------------------------------------------------------------ the words and what is chosen
    def retranslate(self, tr):
        self.setWindowTitle(tr("setup.title"))
        self.title.setText(tr("setup.title"))
        self.note.setText(tr("setup.note"))
        for group, head in self.heads:
            head.setText(tr("theme.group." + group))
        for tid, t in self.tiles.items():
            t.setText(tr("theme.short." + tid) if tr("theme.short." + tid) != "theme.short." + tid else dict(thl.names(tr, ((tid, ""),))[0][1])[tid])
            t.setAccessibleName(tr("theme." + tid))
        for key, lab in self.words.items():
            lab.setText(tr("setup." + key))
        self.read.setText(tr("roll_read.tick"))
        self.read.setToolTip(tr("settings.roll_read.desc"))
        self.check.setText(tr("roll20.check"))
        self.right_head.setText(tr("setup.example"))
        self.right_note.setText(tr("setup.example_note"))
        self.skip.setText(tr("setup.skip" if self.first else "dialog.cancel"))
        self.go.setText(tr("setup.create" if self.first else "setup.done"))
        self.refresh()

    def refresh(self):
        s, tr = self.win.session, self.win.tr
        self.setStyleSheet(self.win.qss)
        scale = asc.number(s)
        now = s.theme(self.win.system_dark())["id"]
        for tid, t in self.tiles.items():
            t.set_scale(scale)
            t.setChecked(tid == now)
            t.say()
        sizes = SIZES if s.setting("font_size") in SIZES else tuple(sorted(SIZES + (s.setting("font_size"),)))
        self.strips["font_size"].put([(n, tr("setup.size.%d" % n) if n in SIZES else str(n)) for n in sizes], s.setting("font_size"))
        at = "" if asc.is_auto(s) else float(s.setting(asc.KEY))
        steps = SCALES if at in SCALES + ("",) else tuple(sorted(SCALES + (at,)))
        self.strips[asc.KEY].put([("", tr("scale.auto_word"))] + [(v, tr("settings_tab.percent", n=round(v * PERCENT))) for v in steps], at)
        self.strips["abbreviations"].put([(name, ", ".join(abb.words(name).values())) for name in abb.SETS], s.setting("abbreviations"))
        for name, part in self.strips["abbreviations"].parts.items():         # the words themselves, not those of the set chosen now
            QPushButton.setText(part, ", ".join(abb.words(name).values()))
        self.strips["roll_target"].put([(COPY, tr("setup.roll.copy")), (ROLL20, tr("setup.roll.roll20"))], s.setting("roll_target"))
        for strip in self.strips.values():
            strip.set_scale(scale)
        live = s.setting("roll_target") == ROLL20
        self.roll_row.setVisible(live)
        self.read.setChecked(bool(s.setting("roll_read")))
        self.facts.setVisible(live and bool(self.facts.text()))
        self.area.setFixedWidth(round(LEFT * scale) + self.area.verticalScrollBar().sizeHint().width())

    # ------------------------------------------------------------ a choice is a setting at once
    def choose_style(self, tid):
        self.win.choose_theme(tid)
        self.after()

    def choose(self, key, value):
        if key == asc.KEY and value == "":
            self.win.session_settings("settings_reset", key=key)
        else:
            self.win.set_setting(key, value)
        self.after()

    def after(self):
        self.refresh()
        self.waiting.start(0)                        # the press is seen first, then the example follows

    def check_roll20(self):
        thrower = getattr(self.win, "roll20", None)
        if thrower is not None:
            thrower.check()
            self.facts.setText(thrower.facts or "")
            self.refresh()

    # ------------------------------------------------------------ the example
    def show_example(self):
        if self.example is None:
            self.example = Example(self.win)
        self.whole = self.example.shot()
        lk.dress(self.win.tokens, asc.number(self.win.session))        # the example has put its own colours on the drawn parts
        self.fit_example()

    def fit_example(self):
        if getattr(self, "whole", None) is None:
            return
        ratio, room = self.devicePixelRatioF(), self.shot.size()
        got = self.whole.scaled(room * ratio, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        got.setDevicePixelRatio(ratio)
        self.shot.setPixmap(got)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fit_example()

    # ------------------------------------------------------------ the end
    def reject(self):
        """Skip, Esc, the cross: every setting as it was."""
        values = self.win.session.app.values
        for key in KEYS:
            if key in self.before and values.get(key) != self.before[key]:
                self.win.set_setting(key, self.before[key])
            elif key not in self.before and key in values:
                self.win.session_settings("settings_reset", key=key)
        super().reject()

    def done(self, result):
        self.waiting.stop()
        if self.example is not None:
            self.example.close()
            self.example = None
        lk.dress(self.win.tokens, asc.number(self.win.session))
        super().done(result)


def open_setup(win, first=False):
    """The window; tests drive it without its loop."""
    dlg = win.setup = SetupWindow(win, first)
    if not win.quiet:
        dlg.exec()
    return dlg
