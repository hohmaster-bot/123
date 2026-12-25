"""Character files of the window shell (package 32): new demo, open, save, save as; through the Session only
(wp/app/files.py rules: backups before every save, atomic writes, a damaged file offers the newest valid backup).
The file dialogs (QFileDialog) are not covered by the tests; open_path / save_as_path are.
Every refusal is shown as its i18n text (window.message), never as a Python traceback."""
import os

from PySide6.QtWidgets import QFileDialog

from wp.app import characters
from wp.app.session import CommandError
from wp.ui import demo, new_character

EXT = ".json"


class Files(object):
    def __init__(self, win):
        self.win = win
        self.session = win.session

    def _folder(self):
        return os.path.normcase(os.path.abspath(self.session.characters_dir))

    def _keep_changes(self):
        """Before another character opens: autosave on saves the changes; off asks (package 51, Q379); False =
        cancelled."""
        answer = self.win.unsaved_answer()
        if answer is None:
            return False
        if answer and self.session.character is not None and self.session.dirty_since is not None:
            self.session.save()
        return True

    def _done(self, name):
        self.win.set_setting("last_character", name)
        self.win.character_changed()

    def _refused(self, err):
        self.win.refusal(err)
        return False

    # ------------------------------------------------------------ actions
    def new_character(self, name=None):
        """Package 51 (owner Q376): Character > New character: asks the name and the look (package 76), starts from
        factory.new_character() (Vospriyatie, Poisk, Bezoruzhnyj boj); the name is the file name and the character name."""
        look = None
        if name is None:
            name, look = new_character.ask(self.win)
        name = (name or "").strip()
        if not name or not self._keep_changes():
            return False
        try:
            self.session.new_player(name, look)
            r = self.session.dispatch("set_character_name", name=name)
            if not r.ok:
                return self._refused(r)
            self.session.save()
        except CommandError as e:
            return self._refused(e)
        self._done(name)
        return True

    def new_demo(self):
        try:
            if not self._keep_changes():
                return False
            slept, self.win.asleep = self.win.asleep, True     # package 90: drawn once at the end, not after each of 19 steps
            try:
                name = demo.build(self.session)
            finally:
                self.win.asleep = slept
        except CommandError as e:
            return self._refused(e)
        self._done(name)
        return True

    def open_name(self, name):
        try:
            if not self._keep_changes():
                return False
            self.session.open(name)
        except CommandError as e:
            if e.reason == "newer_file":
                return self._newer(e)
            backup = e.params.get("backup") if e.reason == "file_corrupt" else None
            if e.reason == "file_corrupt" and backup and self.win.ask(
                    self.win.tr("reason.file_corrupt", values=e.params.get("values", (name,))) + "\n\n" +
                    self.win.tr("shell.restore_backup", backup=backup)):
                try:
                    self.session.restore_backup(name)
                except CommandError as e2:
                    return self._refused(e2)
            else:
                return self._refused(e)
        self._done(name)
        return True

    def open_path(self, path):
        name, ext = os.path.splitext(os.path.basename(path))
        if os.path.normcase(os.path.dirname(os.path.abspath(path))) != self._folder():
            try:
                self.session.import_file(path, name)
            except CommandError as e:
                if e.reason == "newer_file":
                    return self._keep_changes() and self._newer(e)
                return self._refused(e)
        return self.open_name(name)

    def _newer(self, err):
        """Package 80: a file of a newer version is never written over: the message and, when something of it can be
        read, a copy under another name."""
        text = self.win.tr("reason.newer_file", values=err.params.get("values"))
        if not err.params.get("readable"):
            self.win.message(text)
            return False
        if not self.win.ask_copy(text):
            return False
        try:
            name = characters.open_copy(self.session, err.params["path"], self.win.tr("shell.old_version_suffix"))
        except CommandError as e:
            return self._refused(e)
        self._done(name)
        return True

    def save(self):
        try:
            self.session.save()
        except CommandError as e:
            return self._refused(e)
        self.win.status(self.win.tr("shell.saved", name=self.session.name))
        return True

    def save_as_path(self, path):
        """Into the characters folder: a new character file (opened); elsewhere: an exported copy."""
        name = os.path.splitext(os.path.basename(path))[0]
        try:
            if os.path.normcase(os.path.dirname(os.path.abspath(path))) == self._folder():
                self.session.new(name, character=self.session.character)
            else:
                self.session.save()
                self.session.export(self.session.name, path)
                self.win.status(self.win.tr("shell.saved", name=path))
                return True
        except CommandError as e:
            return self._refused(e)
        self._done(name)
        return True

    # ------------------------------------------------------------ dialogs (by hand)
    def open_dialog(self):
        path, _ = QFileDialog.getOpenFileName(self.win, self.win.tr("menu.open"), self.session.characters_dir,
                                              self.win.tr("shell.file_filter"))
        return self.open_path(path) if path else False

    def save_as_dialog(self):
        if self.session.character is None:
            return False
        start = os.path.join(self.session.characters_dir, self.session.name + EXT)
        path, _ = QFileDialog.getSaveFileName(self.win, self.win.tr("menu.save_as"), start,
                                              self.win.tr("shell.file_filter"))
        return self.save_as_path(path) if path else False
