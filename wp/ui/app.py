"""Start of the Classic window shell (package 32, D32): python run_wp.py [--data DIR]; the built program:
WipeFinder.exe.

The data folder (package 80, wp/app/paths.py: the built program <its folder>/data, from the source <home>/WipeFinder)
holds log/, characters/ (the character files, backups, trash) and settings/
(app settings, own themes, catalogs). On start the last character (app setting last_character) is opened; without
one (or when it cannot be opened) the demo character is opened or built (wp/ui/demo.py). An unexpected error is
shown as a short i18n text and printed to the console, never as a traceback in the window."""
import os
import sys
import tempfile
import traceback

from wp.app import crash_trace, paths, report_log, upkeep
from wp.app.session import Session
from wp.i18n import i18n
from wp.ui import auto_scale as asc
from wp.ui import demo, roll20_ui
from wp.ui.shell_data import SHELL

SELFTEST_ARG = "--selftest"            # package 80: hidden, for the check of a built program (wp/ui/selftest.py)
LOCK = "wipefinder.lock"
MUTEX = "WipeFinderAppMutex"           # the installer asks to close the program while this exists
LOG = "log"
BUTTON_AIR = 40                        # px: round the word of a button of a question (UI)
LANG = "ru"                            # before the settings are read
ICON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "wipefinder.ico")
APP_ID = "WipeFinder.CharacterSheet"      # the id of the taskbar; the shortcuts of the installer carry the same (wipefinder.iss)
EXAMPLE = "E:\\Games\\WipeFinder"       # a place a program can always write to


def data_dirs(argv, home=None):
    base = paths.data_base(argv, SHELL["data_folder"], home)
    return os.path.join(base, SHELL["characters_folder"]), os.path.join(base, SHELL["settings_folder"])


def _opened(win, name):
    """Package 90: a hero that cannot be opened for a reason nobody foresaw does not stop the start of the program: the
    error is told and logged like every other one, the next hero is tried; the file stays as it is."""
    try:
        return win.files.open_name(name)
    except Exception:
        sys.excepthook(*sys.exc_info())
        return False


def start_character(win):
    """Open the last character, else the demo (built when it does not exist yet). Returns the opened name."""
    s = win.session
    names = s.list_characters()
    last = s.setting("last_character")
    if last and last in names and _opened(win, last):
        return s.name
    base = demo.load()["name"]
    if base != last and base in names and _opened(win, base):      # package 80: never the same question twice
        return s.name
    win.files.new_demo()
    return s.name


def _roots(base):
    """The folders whose names never go into the log."""
    return ((base, "<data>"), (paths.program_dir(), "<program>"), (tempfile.gettempdir(), "<temp>"),
            (os.path.expanduser("~"), "<home>"))


def facts(app, win):
    """What the head of the log says."""
    out = [("installed", "yes" if paths.installed() else "no")]
    screen = app.primaryScreen()
    if screen is not None:
        g = screen.geometry()
        out.append(("screen", "%d x %d, Windows scale %d %%" % (g.width(), g.height(),
                                                                round(screen.devicePixelRatio() * 100))))
    out.append(("program scale", str(asc.number(win.session))))
    ch = win.session.character
    if ch is not None:
        out.append(("rule set", " ".join(x for x in (ch.mechanics.mid, ch.mechanics.name) if x) or "standard"))
    return tuple(out)


def write_log(app, win, report, base):
    """The log of this moment (at closing, and at once at an unexpected error)."""
    for text in win.messages[getattr(win, "logged", 0):]:
        report.add("message", text)
    win.logged = len(win.messages)
    return report.write(os.path.join(base, LOG), facts(app, win))


def _hook(win, report=None, base="", app=None):
    def hook(kind, value, tb):
        traceback.print_exception(kind, value, tb)
        try:
            if report is not None:
                report.error(kind, value, tb)
                write_log(app, win, report, base)
        except Exception:              # noqa: BLE001 - the hook itself must never raise
            pass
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


def after_crash(report, folder):
    """What the last run left when it was closed by a crash: into the log. Returns the log as the player finds it, or ""."""
    lines = crash_trace.left(folder)
    name = report.crashed(lines, folder) if lines else ""
    return os.path.join(os.path.basename(os.path.dirname(folder)), LOG, name) if name else ""


def set_icon(app):
    """The icon of the program (package 101, B15) on every window, "Lite" and the tray too; the same file goes into the exe and the installer."""
    from PySide6.QtGui import QIcon
    if os.path.isfile(ICON):
        app.setWindowIcon(QIcon(ICON))


def own_taskbar():
    """Windows shows the icon of the program in the taskbar, not that of Python: the program says its own id before its first window."""
    if os.name != "nt":
        return None
    import ctypes
    return ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)


def hold_mutex():
    """A named mutex for the installer: it asks to close the program instead of replacing files under it."""
    if os.name != "nt":
        return None
    import ctypes
    return ctypes.windll.kernel32.CreateMutexW(None, False, MUTEX)


def question_box(title, text):
    """Yes / No before there is a window: the buttons as wide as their words (package 87A: "Yes" was cut off)."""
    from PySide6.QtWidgets import QMessageBox
    box = QMessageBox(QMessageBox.Question, title, text, QMessageBox.Yes | QMessageBox.No)
    for b in box.buttons():
        words = b.fontMetrics().horizontalAdvance(b.text().replace("&", ""))
        b.setMinimumWidth(max(b.sizeHint().width(), words + BUTTON_AIR))
    return box


def _say(text, question=False):
    """A message before there is a window."""
    from PySide6.QtWidgets import QMessageBox

    from wp.ui import qt_words
    qt_words.install(LANG)                  # the buttons Yes / No in Russian too
    title = i18n.t("shell.question" if question else "shell.error", LANG)
    if question:
        return question_box(title, text).exec() == QMessageBox.Yes
    QMessageBox.critical(None, title, text)
    return False


def prepare(base, say=_say, home=None):
    """The data folder before anything is read: it can be written; the first start of the built program offers to copy
    the characters of an earlier version. False = the program cannot start (nothing was written anywhere else)."""
    if not paths.writable(base):
        say(i18n.t("shell.folder_readonly", LANG, folder=base, example=EXAMPLE))
        return False
    parts = (SHELL["characters_folder"], SHELL["settings_folder"])
    if paths.installed():
        old = paths.old_data(base, paths.home_data(SHELL["data_folder"], home), parts[0])
        if old:
            try:
                paths.answer_old(base, old, parts, say(i18n.t("shell.old_data", LANG), True))
            except OSError as e:
                say(i18n.t("shell.old_data_failed", LANG, error=e))
    upkeep.before_start(base, parts)
    return True


def main(argv=None):
    argv = list(sys.argv if argv is None else argv)
    if paths.installed():
        sys.dont_write_bytecode = True      # nothing is compiled into the program folder
    if SELFTEST_ARG in argv:
        from wp.ui import selftest
        return selftest.run(argv)
    from PySide6.QtWidgets import QApplication
    from wp.ui.window import MainWindow
    own_taskbar()
    app = QApplication(argv)
    set_icon(app)
    mutex = hold_mutex()                    # held until the process ends
    base = paths.data_base(argv, SHELL["data_folder"])
    report = report_log.Report(_roots(base))
    sys.excepthook = report.error
    if not prepare(base):
        return 1
    chars, user = data_dirs(argv)
    for d in (chars, user):
        os.makedirs(d, exist_ok=True)
    lock, other = second_copy(user)        # kept until the end of main
    log = os.path.join(base, LOG)
    crashed = "" if other else after_crash(report, log)
    trace = report.trace = None if other else crash_trace.Trace(log)      # the file belongs to the first copy
    if trace is not None:
        app.commitDataRequest.connect(lambda _m: trace.closing())
    broken = upkeep.broken_files(user)     # package 90: the first write replaces them (a copy is kept), so asked now
    session = Session(chars, user)
    fresh = not session.app.values and not broken and not other        # package 97 B: nobody has chosen anything here yet
    report.watch(session)
    win = MainWindow(session)
    sys.excepthook = _hook(win, report, base, app)
    if other and not win.ask(win.tr("shell.second_copy")):
        return 0
    first = not session.list_characters()      # package 82 B1: the very first start: the creation window
    if first:
        from wp.ui import creation_start
        creation_start.first_start(win, setup=fresh)
    else:
        start_character(win)
    later = upkeep.newer_files(user)       # package 80: settings / catalogs of a newer version
    if later:
        win.status(win.tr("shell.newer_settings", name=", ".join(later)))
    if broken:
        win.message(win.tr("shell.broken_settings", name=", ".join(broken)))
    if crashed:
        win.status(win.tr("shell.crashed", path=crashed))
    from wp.ui import lite_mode
    if not lite_mode.of(win).start():      # package 75: the tray icon, the global keys; the mode of the start
        win.show()
    code = app.exec()
    win.roll20.stop(roll20_ui.LEAVE_S)      # package 86 R: the connection is ended, the window of Roll20 stays
    try:
        report.note_journal(session.character)
        write_log(app, win, report, base)
    finally:
        if trace is not None:
            trace.end()
        lock.unlock()
    del mutex
    return code
