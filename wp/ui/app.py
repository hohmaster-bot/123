"""Start of the Classic window shell (package 32, D32): python run_wp.py [--data DIR].

The data folder (default: <home>/WipeFinder) holds characters/ (the character files, backups, trash) and settings/
(app settings, own themes, catalogs). On start the last character (app setting last_character) is opened; without
one (or when it cannot be opened) the demo character is opened or built (wp/ui/demo.py). An unexpected error is
shown as a short i18n text and printed to the console, never as a traceback in the window."""
import os
import sys
import traceback

from wp.app import upkeep
from wp.app.session import Session
from wp.ui import demo
from wp.ui.shell_data import SHELL

DATA_ARG = "--data"
LOCK = "wipefinder.lock"


def data_dirs(argv, home=None):
    base = os.path.join(home or os.path.expanduser("~"), SHELL["data_folder"])
    if DATA_ARG in argv[:-1]:
        base = argv[argv.index(DATA_ARG) + 1]
    return os.path.join(base, SHELL["characters_folder"]), os.path.join(base, SHELL["settings_folder"])


def start_character(win):
    """Open the last character, else the demo (built when it does not exist yet). Returns the opened name."""
    s = win.session
    names = s.list_characters()
    last = s.setting("last_character")
    if last and last in names and win.files.open_name(last):
        return s.name
    base = demo.load()["name"]
    if base in names and win.files.open_name(base):
        return s.name
    win.files.new_demo()
    return s.name


def _hook(win):
    def hook(kind, value, tb):
        traceback.print_exception(kind, value, tb)
        try:
            win.message(win.tr("shell.unexpected"))
        except Exception:              # noqa: BLE001 - the hook itself must never raise
            pass
    return hook


def second_copy(folder):
    """Package 77: (the lock of this copy, True when another copy works with the same data folder). Two copies would save the same
    character over each other. The lock of a program that was killed is taken over (Windows knows the process is gone)."""
    from PySide6.QtCore import QLockFile
    lock = QLockFile(os.path.join(folder, LOCK))
    lock.setStaleLockTime(0)
    free = lock.tryLock(0)
    return lock, not free and lock.error() == QLockFile.LockFailedError


def main(argv=None):
    argv = list(sys.argv if argv is None else argv)
    from PySide6.QtWidgets import QApplication
    from wp.ui.window import MainWindow
    app = QApplication(argv)
    chars, user = data_dirs(argv)
    for d in (chars, user):
        os.makedirs(d, exist_ok=True)
    upkeep.before_start(os.path.dirname(chars), (SHELL["characters_folder"], SHELL["settings_folder"]))
    session = Session(chars, user)
    win = MainWindow(session)
    sys.excepthook = _hook(win)
    lock, other = second_copy(user)        # kept until the end of main
    if other and not win.ask(win.tr("shell.second_copy")):
        return 0
    start_character(win)
    later = upkeep.newer_files(user)       # package 80: settings / catalogs of a newer version
    if later:
        win.status(win.tr("shell.newer_settings", name=", ".join(later)))
    from wp.ui import lite_mode
    if not lite_mode.of(win).start():      # package 75: the tray icon, the global keys; the mode of the start
        win.show()
    code = app.exec()
    lock.unlock()
    return code
