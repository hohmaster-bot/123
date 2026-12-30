"""The Classic main window shell (package 32, D32; UI_WISHES "Classic screen v2").

Package 70 (stage 4): the blocks stand on the board (wp/ui/board.py): the layout of wp/ui/data/layout_spec.json for the
width of the window, changed by what the player set in the classic layout profile. Blocks scroll inside; the whole area
scrolls only when even the tightest layout does not fit (a very small window, a big scale).

Rules (D25): the window reads only session.view(...) / settings / theme and changes the character only through
session.dispatch (here: nothing yet besides the files); app settings through session.settings(...). It subscribes to
the Session: a command result refreshes the blocks whose views are in its topics ("all" = every block); the topic
"settings" re-applies the theme, the language and the scale LIVE. The window geometry is the app setting
window_classic (saved on close, restored on open). The first-run hint shows until "Understood!" (hint_dismiss).
"""
import os

from PySide6.QtCore import QEvent, Qt, QTimer
from PySide6.QtWidgets import QFrame, QMainWindow, QMessageBox

from wp.app.about import app_name
from wp.app.session import EDITOR_TOPICS, SETTINGS_TOPICS
from wp.i18n import i18n
from wp.i18n import names
from wp.i18n import numbers as num
from wp.app import change_text, ui_data
from wp.ui import auto_scale as asc
from wp.ui import ns_look
from wp.ui import big_tabs, creature_strip, hold_keys, look, menus, note_marks, press_ask, qt_words, roll20_ui
from wp.ui import components as cp
from wp.ui import ok_box
from wp.ui import screen_pick as sp
from wp.ui import theme_logic as thl
from wp.ui.board import GAP, Area
from wp.ui.files_ui import Files
from wp.ui.hint_bar import HintBar
from wp.ui.shell_data import SHELL
from wp.ui import undo_keys

ALL = "all"
STATUS_MS = 6000                       # ms: how long a line of the status bar stays (the bar is hidden without one)
ASK_INT_MAX = 1000                     # the number prompt range (an input limit, not a rule)


class MainWindow(QMainWindow):
    def __init__(self, session, quiet=False, system_dark=None, preview=False):
        super().__init__()
        self.preview = preview             # package 82: a trial inside the creation window: no keys, nothing kept
        self.creation = None               # the open creation window (wp/ui/creation_window.py)
        self.session, self.shell = session, SHELL
        self.quiet = quiet                 # tests: messages are recorded, questions get self.answer
        self.answer = False
        self.gone = False
        self.messages = []
        self.qss, self.seen = "", None
        self._system_dark = system_dark    # tests set it; None = ask Qt
        self._system_contrast = None       # the same: {} = off, the five system colours = a Windows contrast theme
        self.files = Files(self)
        self.undo_keys = undo_keys.bind(self, session)     # package 84 L3
        self.asleep, self.lite_mode = False, None      # package 75: wp/ui/lite_mode.py
        self.radial = None                             # package 79: the open radial menu (wp/ui/radial_window.py)
        self.expanded = None               # a block expanded to the whole body (package 35 P4)
        self.big = big_tabs.BigTabs(self)  # package 79: big tabs take the whole window by themselves
        self.full_keys = None if preview else hold_keys.FullKeys(self)   # package 79: the radial menu keys
        self.rescaling = QTimer(self)      # package 94B: the automatic scale is counted again after the last resize
        self.rescaling.setSingleShot(True)
        self.rescaling.setInterval(asc.rules()["wait_ms"])
        self.rescaling.timeout.connect(self.rescale)
        self.adapting = False              # an adapt() is waiting for the next event
        self.page_windows = {}             # the own windows of the top menus Settings / Catalog (package 36 P1.3)
        self.hint = HintBar(self, SHELL["hint"])
        self.scroll = Area(self)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.creatures = creature_strip.Creatures(self)              # package 89A: the sheet, or the card of a companion
        self._build()
        menus.build(self)
        self.roll20 = None if preview else roll20_ui.Thrower(self)   # package 86 R: throws into Roll20
        self.statusBar().messageChanged.connect(lambda text: (self.statusBar().setVisible(bool(text)), self.adapt_soon()))
        self.statusBar().hide()
        session.subscribe(self.on_topics)
        names.follow(session)                      # package 86 N: the words of its rule set
        self.named = names.mid()
        self.creatures.join()
        session.ask_focus = lambda name, dc: press_ask.focus(self, name, dc)
        session.ask_pick = self.ask_pick
        session.ask_typed = self.ask_typed       # package 73: a one-time part with dice: the player types the number
        session.ask_negative_state = self.ask_negative_state     # package 64 (Q453): HP below 0 -> the question
        cp.tabular_app()                  # digits of one width in every window (package 67)
        if not preview:                    # package 82: a preview leaves nothing behind when it goes
            look.watch(self)
            self.restore_geometry()
        self.apply_settings()
        self.refresh_all()
        self.adapt()
        note_marks.apply(self)             # package 38: the "!" notes of the layout

    # ------------------------------------------------------------ layout from the profile
    def _build(self):
        self.built = sp.signature(self)
        self.board = sp.board(self)
        self.blocks = self.board.blocks
        self.scroll.setWidget(self.board)      # the old board is deleted by the scroll area
        self.board.show()

    def board_blocks(self):
        """The ids of the blocks of this layout (a hidden one is not among them)."""
        board = getattr(self, "board", None)
        return tuple(board.blocks) if board is not None else ()

    def rebuild(self):
        """The layout editor changed the profile panels (package 35 P5): the board is built again from it."""
        self.expanded, self.big.auto = None, False
        note_marks.clear(self)
        old = self.scroll.takeWidget()     # deleted later: no widget dies inside the signal that rebuilt it
        self.hint.setParent(None)
        self._build()
        self.session.auto_scale = asc.step(self.width(), self.height()) if sp.is_new(self) else asc.WHOLE
        if old is not None:
            old.hide()
            old.deleteLater()
        self.apply_settings()
        self.refresh_all()
        self.retranslate()
        self.adapt()
        note_marks.apply(self)

    # ------------------------------------------------------------ settings: theme, language, scale (live)
    def tr(self, key, **params):
        return num.pretty(i18n.t(key, self.lang(), **params))

    def lang(self):
        lg = self.session.setting("language")
        return lg if lg in i18n.LANGS else i18n.BASE

    def system_dark(self):
        return look.system_dark(self)

    def theme(self):
        """The theme shown now (package 67): the chosen one, or the system colours of a Windows contrast theme."""
        return look.theme(self)

    def fonts(self, theme):
        return look.fonts(self, theme)

    def apply_settings(self):
        colors, scale = self._style(), asc.number(self.session)
        self.board.set_look(int(colors[GAP]), scale)
        for b in self.blocks.values():
            b.scale = scale
            b.apply_look(colors, scale, self.session)
        self.retranslate()
        self.refit()
        QTimer.singleShot(0, self, self.refit)       # the new style sheet is polished on the next event: measure again

    def rescale(self, first=False):
        """The step of the automatic scale for the size of now (only the new screen); True = it changed."""
        s = self.session
        fit = asc.step(self.width(), self.height(), None if first else s.auto_scale) if sp.is_new(self) else asc.WHOLE
        changed, s.auto_scale = fit != s.auto_scale, fit
        if changed and asc.is_auto(s):
            self.apply_settings()
        return changed

    def _style(self):
        theme, self.contrast_shown = self.theme(), look.system_contrast(self)
        qss = look.style(self, theme) + self.background(theme)
        if qss != self.qss:            # package 90: the same style again = 0.7 s of standing still for nothing
            self.qss = qss
            self.setStyleSheet(qss)
        self.tokens = look.tokens(self, theme)
        ns_look.dress(self.tokens, asc.number(self.session))
        ns_look.words(self.tr)
        return self.tokens

    def refit(self):
        """Every block measures itself again (package 36 P1.5: a new font, scale or theme)."""
        for b in self.blocks.values():
            b.fit_content()
        self.adapt()

    def showEvent(self, event):
        self.gone = False
        super().showEvent(event)
        self.rescale(first=True)
        QTimer.singleShot(0, self, self.refit)

    def background(self, theme):
        """The own background picture (app settings background_image / background_dim / background_readable; package
        35 P3): painted by the board; the readable overlay = extra QSS behind the blocks. "" = none."""
        s = self.session
        path = ui_data.background_path(s)
        shown = bool(path)
        self.board.set_picture(path, thl.dim_alpha(s.setting("background_dim")))
        self.background_shown = shown
        return thl.background_qss(theme, bool(s.setting("background_readable"))) if shown else ""

    # ------------------------------------------------------------ the size of the window (package 70: wp/ui/board.py)
    def adapt(self, keep=False):
        """Place the blocks for the size of now; a board higher than the window gets a scroll bar beside it."""
        self.adapting = False
        if self.preview and not self.isVisible():    # package 82: measured once, when it is shown (under 1 s)
            return None
        have = self.room = self.scroll.contentsRect().size()
        got = self.board.arrange(have.width(), have.height(), keep)
        if self.board.height() > have.height():
            got = self.board.arrange(have.width() - self.scroll.verticalScrollBar().sizeHint().width(), have.height(), keep)
        return got

    def adapt_soon(self):
        """After the events of now: the content of a block changed its height."""
        if not self.adapting:
            self.adapting = True
            QTimer.singleShot(0, self, self._adapt_now)

    def _adapt_now(self):
        if self.adapting:
            self.adapt(keep=self.scroll.contentsRect().size() == getattr(self, "room", None))      # package 90: the menu grew

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.big.check()
        self.adapt()
        self.rescaling.start()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape and (self.big.escape() or self.creatures.leave()):       # package 79: Esc folds an expanded tab; 101: and leaves a creature
            return
        super().keyPressEvent(event)

    def expand_block(self, bid):
        """bid = a block id: it takes the whole body under the header (UI_WISHES 9, package 35); None = back to the
        layout. Never written to the profile (D31)."""
        self.expanded = bid if bid in self.blocks else None
        if not self.asleep:                # package 96: in Lite the window with the tabs grows
            self.board.expand(self.expanded)
            self.adapt()
        for b in self.blocks.values():     # package 79: the pages see whether they have the whole window
            for page in getattr(b, "pages", {}).values():
                sync = getattr(page, "sync_expand", None)
                if sync is not None:
                    sync()
        if self.asleep and self.lite_mode is not None:
            self.lite_mode.lite.place()
        return self.expanded

    def retranslate(self):
        qt_words.install(self.lang())
        tr = self.tr
        self.update_title()
        menus.retranslate(self, tr)
        if getattr(self, "roll20", None) is not None:
            self.roll20.show_marks()
        self.hint.retranslate(tr)
        for b in self.blocks.values():
            b.retranslate(tr)
        for pw in getattr(self, "page_windows", {}).values():
            pw.retranslate(tr)
            pw.refresh(self.session)

    def session_settings(self, command, **params):
        r = self.session.settings(command, **params)
        if not r.ok:
            self.refusal(r)
        return r

    def set_setting(self, key, value):
        return self.session_settings("settings_set", key=key, value=value)

    def choose_theme(self, tid):
        if self.session.setting("theme_follow_system"):
            self.set_setting("theme_follow_system", False)
        return self.set_setting("theme", tid)

    # ------------------------------------------------------------ the Session subscription (D25)
    def update_title(self):
        """The character name (package 42, decision 3) and, when it differs, the file name."""
        from wp.app.forms import character_name
        name, file_ = character_name(self.session), self.session.name
        if name and file_ and name != file_:
            self.setWindowTitle(self.tr("shell.title_file", app=app_name(), name=name, file=file_))
        else:
            self.setWindowTitle(self.tr("shell.title", app=app_name(), name=name or "-"))

    def on_topics(self, topics):
        if self.gone:                      # closed: a dialog that closes after it still saves its size
            return
        if tuple(topics) == SETTINGS_TOPICS:
            was, self.seen = self.seen, ui_data.seen_settings(self.session)
            if was == self.seen:       # package 90: a remembered place, the last hero: nothing on the screen changes
                return
        if self.asleep:
            self._own_windows(tuple(topics) == SETTINGS_TOPICS)
            return
        if names.mid() != self.named:      # package 86 N: another rule set calls things by other words
            self.named = names.mid()
            self.refresh_all()
            self.retranslate()
        self.big.check()                   # package 79: a combat that starts, or the setting, folds a self-expanded tab
        if tuple(topics) == SETTINGS_TOPICS:
            if sp.signature(self) != self.built:     # the layout editor / a profile reset (package 35 P5)
                self.rebuild()
            else:
                self.apply_settings()
                note_marks.apply(self)                     # the notes may have changed (package 38)
            return
        if tuple(topics) == EDITOR_TOPICS:     # the editor mode switched (package 34)
            self.refresh_all()
            self.retranslate()
            self.adapt()
            return
        for b in self.blocks.values():
            if ALL in topics or set(b.reads) & set(topics):
                b.refresh(self.session)
        if ALL in topics:
            self.update_title()
        self.adapt(keep=True)
        if topics and getattr(self, "sources", None) is not None:     # ANY_TOPIC_VIEWS (package 34)
            self.sources.reload()
        for pw in self.page_windows.values():
            pw.refresh(self.session)
        if topics:
            menus.update_enabled(self)             # package 51: e.g. the class card after a class is taken

    # ------------------------------------------------------------ the Lite mode is on (package 75): only the own windows live
    def sleep(self):
        self.asleep = True
        self.hide()

    def wake(self):
        """Back to the full window: the blocks catch up with everything that happened."""
        self.asleep = False
        if sp.signature(self) != self.built:
            self.rebuild()
        else:
            self.apply_settings()
            self.refresh_all()
            self.adapt()
        if names.mid() != self.named:
            self.character_changed()

    def _own_windows(self, settings):
        if settings:
            self._style()
        if getattr(self, "sources", None) is not None:
            self.sources.reload()
        for pw in self.page_windows.values():
            if settings:
                pw.retranslate(self.tr)
            pw.refresh(self.session)

    def refresh_all(self):
        editing = bool(self.session.editor_mode)
        for b in self.blocks.values():
            if b.property("editing") != editing:      # editor mode: block borders (token block_border_edit)
                b.setProperty("editing", editing)
                b.style().unpolish(b)
                b.style().polish(b)
            b.refresh(self.session)

    def character_changed(self):
        self.named = names.mid()
        self.refresh_all()
        self.retranslate()
        self.adapt()

    # ------------------------------------------------------------ messages (never a traceback)
    def message(self, text):
        self.messages.append(text)
        if not self.quiet:
            ok_box.told(self, QMessageBox.Warning, self.tr("shell.error"), text)

    def refusal(self, err):
        self.message(i18n.text_for(err, self.lang()))

    def ask(self, text):
        self.messages.append(text)
        if self.quiet:
            return self.answer
        return QMessageBox.question(self, self.tr("shell.question"), text) == QMessageBox.Yes

    def ask_copy(self, text):
        """Package 80 (a file of a newer version): the buttons "open a copy" / "cancel"."""
        self.messages.append(text)
        if self.quiet:
            return self.answer
        box = QMessageBox(QMessageBox.Question, self.tr("shell.question"), text, QMessageBox.NoButton, self)
        yes = box.addButton(self.tr("shell.open_copy"), QMessageBox.AcceptRole)
        box.addButton(self.tr("dialog.cancel"), QMessageBox.RejectRole)
        box.exec()
        return box.clickedButton() is yes

    def ask_path(self, title, save=False, kinds="JSON (*.json)"):
        """A file chooser (package 41 P3: catalog files); tests set answer_path."""
        if self.quiet:
            return getattr(self, "answer_path", "")
        from PySide6.QtWidgets import QFileDialog
        pick = QFileDialog.getSaveFileName if save else QFileDialog.getOpenFileName
        return pick(self, title, os.path.dirname(self.session.user_dir), kinds)[0]     # package 80: the data folder

    def ask_text(self, title, label, default=None):
        """default (package 87B) stands there already; then None = closed. A one-line text prompt (package 40 P5: the label of a new catalog file); tests set answer_text."""
        self.messages.append(label)
        if self.quiet:
            return getattr(self, "answer_text", default or "")
        text = ok_box.text(self, title, label, default or "")
        return text if text is not None else "" if default is None else None

    def ask_int(self, title, label, default=0, lo=0, hi=None):
        """Package 55: a number prompt (an enemy-side number: the vulnerabilities of the target); None when closed;
        tests set answer_int."""
        self.messages.append(label)
        if self.quiet:
            return getattr(self, "answer_int", default)
        return ok_box.number(self, title, label, int(default), int(lo), ASK_INT_MAX if hi is None else int(hi))   # pkg 58: lo < 0

    def ask_pick(self, name, found):
        """Which one of the statuses of a spell starts (the kind of energy): the index of its row, None = closed."""
        key = self.ask_choice(self.tr("cast.pick", name=name), [(str(i), word) for i, word in found])
        return int(key) if key else None

    def ask_typed(self, note):
        """Package 73: the number the player rolled for a one-time part; None when closed; tests set answer_typed."""
        text = change_text.question(self.tr, self.session.character, note)
        if self.quiet:
            self.messages.append(text)
            return getattr(self, "answer_typed", None)
        return self.ask_int(self.tr("shell.question"), text)

    def choice_box(self, text, choices, default=""):
        """The box of ask_choice: one button per (key, label), `default` the default button (package 64)."""
        box = QMessageBox(QMessageBox.NoIcon, self.tr("shell.question"), text, QMessageBox.NoButton, self)
        box.keys = {box.addButton(label, QMessageBox.ActionRole): key for key, label in choices}
        for b in [b for b, k in box.keys.items() if k == default]:
            box.setDefaultButton(b)
        out = next((b for b, k in box.keys.items() if k in ("cancel", "back")), None)      # package 90: Esc and the cross
        box.setEscapeButton(out or box.addButton(self.tr("dialog.cancel"), QMessageBox.RejectRole))
        return box

    def ask_choice(self, text, choices, default=""):
        """Package 51 (Q379): a question with buttons; choices = ((key, label), ...); returns the key ("" when closed);
        tests set answer_choice."""
        self.messages.append(text)
        if self.quiet:
            return getattr(self, "answer_choice", "")
        box = self.choice_box(text, choices, default)
        box.exec()
        return box.keys.get(box.clickedButton(), "")

    def negative_choices(self):
        tr = self.tr
        return tr("negative_ask.text"), (("dying", tr("negative_ask.dying")), ("resting", tr("negative_ask.resting")))

    def ask_negative_state(self):
        """Package 64 (owner 2026-12-15, Q453): HP dropped below 0 with no state: "Pri smerti" (default) or "Bez
        soznaniya"; closed / quiet without an answer -> "" (dying stays with the warning)."""
        text, choices = self.negative_choices()
        return self.ask_choice(text, choices, "dying")

    def unsaved_answer(self):
        """Package 51 (owner Q379): autosave off and changes not saved: "Sohranit' / Ne sohranyat' / Otmena".
        Returns True (save), False (do not save), None (cancel); True without a question when nothing would be lost."""
        if not self.session.close_question():
            return True
        tr = self.tr
        key = self.ask_choice(tr("shell.unsaved", name=self.session.name),
                              (("save", tr("shell.unsaved_save")), ("discard", tr("shell.unsaved_discard")),
                               ("cancel", tr("shell.unsaved_cancel"))))
        return {"save": True, "discard": False}.get(key)

    def info(self, title, text):
        """A message box (level-up reminders); tests record the text."""
        self.messages.append(text)
        if not self.quiet:
            ok_box.told(self, QMessageBox.Information, title, text)

    def status(self, text):
        self.statusBar().showMessage(text, STATUS_MS)

    def event(self, event):
        if event.type() == QEvent.ApplicationPaletteChange and hasattr(self, "contrast_shown"):
            look.palette_changed(self)         # package 67: a Windows contrast theme switched on / off
        return super().event(event)

    # ------------------------------------------------------------ geometry
    def restore_geometry(self):
        x, y, w, h = [int(v) for v in self.session.setting("window_classic")]
        self.setGeometry(x, y, w, h)

    def closeEvent(self, event):
        answer = self.unsaved_answer()     # package 51 (Q379): autosave off -> Save / Do not save / Cancel
        if answer is None:
            event.ignore()
            return
        g = self.geometry()
        self.set_setting("window_classic", [g.x(), g.y(), g.width(), g.height()])
        try:
            self.session.close(save=answer if self.session.close_question() else None)   # autosave on: saves
        except Exception as e:             # noqa: BLE001 - a failed save is shown, the window still closes
            self.refusal(e)
        self.gone = self.session.character is None
        super().closeEvent(event)
