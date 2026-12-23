"""Package 80 part D: WipeFinder.exe --selftest [report] - the built program checks itself, hidden from the player.

It works in a temporary data folder inside the program's data folder (removed at the end) and writes a plain text report
(default <data>/log/selftest.txt); exit code 0 = everything passed, 1 = something failed. Every data file of wp/ is
read, every shipped catalog is counted against its files, every module of wp/ is imported, the window opens every tab,
page window and menu dialog, a character is made, changed, saved, loaded and undone, Lite and a radial menu open and
close, the code of an item is copied and pasted."""
import importlib
import io
import json
import os
import pkgutil
import shutil
import sys
import traceback

from wp import version
from wp.app import paths, selftest_data
from wp.ui.shell_data import SHELL

WP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# actions of the menus that ask for a name or a file (a modal question), end the program or switch to Lite (checked apart)
SKIP_ACTIONS = ("exit", "new_character", "open", "save_as", "lite")
TMP = "selftest-tmp"
CHECKS = []


def check(fn):
    CHECKS.append(fn)
    return fn


class Run:
    def __init__(self, folder):
        self.folder, self.app, self.win, self.session = folder, None, None, None
        self.errors = []                       # exceptions Qt swallowed in a slot
        self.seen, self.name = set(), ""

    def settle(self):
        for _ in range(3):
            self.app.processEvents()

    def close_dialogs(self):
        """Show (a quiet window opens none by itself), paint and close every new or open dialog; how many."""
        from PySide6.QtWidgets import QDialog
        n = 0
        for w in self.app.topLevelWidgets():
            if w is not self.win and isinstance(w, QDialog) and (w.isVisible() or id(w) not in self.seen):
                self.seen.add(id(w))
                w.show()
                self.settle()
                w.grab()
                w.close()
                n += 1
        self.settle()
        return n


@check
def data_files(run):
    """every data file loads"""
    from PySide6.QtSvg import QSvgRenderer
    bad, counted = [], 0
    for folder, _dirs, files in os.walk(WP):
        for name in files:
            path = os.path.join(folder, name)
            ext = os.path.splitext(name)[1].lower()
            if ext not in (".json", ".svg", ".txt", ".md", ".png", ".ico"):
                continue
            counted += 1
            try:
                if ext == ".json":
                    with io.open(path, encoding="utf-8") as f:
                        json.load(f)
                elif ext == ".svg":
                    assert QSvgRenderer(path).isValid(), "not a picture"
                elif ext in (".txt", ".md"):
                    with io.open(path, encoding="utf-8") as f:
                        assert f.read().strip(), "empty"
                else:
                    assert os.path.getsize(path), "empty"
            except Exception as e:             # noqa: BLE001 - reported
                bad.append("%s: %s" % (os.path.relpath(path, WP), e))
    assert counted > 50, "only %d data files found" % counted
    assert not bad, "; ".join(bad[:10])
    return "%d files" % counted


@check
def catalogs(run):
    """every shipped catalog holds as many entries as its files"""
    counts = selftest_data.catalog_counts()
    return " ".join("%s=%d" % x for x in sorted(counts.items()))


@check
def modules(run):
    """every module of the program can be imported"""
    import wp
    bad, n = [], 0
    for info in pkgutil.walk_packages(wp.__path__, "wp."):
        n += 1
        try:
            importlib.import_module(info.name)
        except Exception as e:                 # noqa: BLE001 - reported
            bad.append("%s: %s" % (info.name, e))
    assert n > 200, "only %d modules found" % n
    assert not bad, "; ".join(bad[:10])
    return "%d modules" % n


@check
def window(run):
    """the window opens and a character is made"""
    from wp.app.session import Session
    from wp.ui.window import MainWindow
    chars = os.path.join(run.folder, SHELL["characters_folder"])
    user = os.path.join(run.folder, SHELL["settings_folder"])
    for d in (chars, user):
        os.makedirs(d, exist_ok=True)
    run.session = Session(chars, user)
    run.win = MainWindow(run.session, quiet=True)
    run.win.set_setting("language", "ru")
    run.win.resize(1366, 768)
    run.win.show()
    run.settle()
    assert run.win.files.new_character("Selftest"), "no character: %s" % run.win.messages[-1:]
    run.settle()
    return run.session.name


def _sword(session):
    """The iid of the sword of the check ("" when it is not there)."""
    return next((i.iid for i in session.character.items if i.name == "Selftest sword"), "")


@check
def change_save_load_undo(run):
    """a character is changed, saved, loaded; undo works"""
    s = run.session
    sword = selftest_data.sword()
    r = s.dispatch("add_entry", collection="items", record=sword)
    assert r.ok, r.reason
    r = s.dispatch("set_character_name", name="Selftest hero")
    assert r.ok, r.reason
    s.undo()
    assert s.character.name == "Selftest", "undo: %s" % s.character.name
    s.redo()
    assert s.character.name == "Selftest hero", "redo: %s" % s.character.name
    s.save()
    s.open(s.name)
    assert _sword(s) and s.character.name == "Selftest hero", "not loaded"
    run.name = s.name
    run.settle()
    return "saved and loaded"


@check
def tabs(run):
    """every tab opens"""
    run.session.set_editor_mode(True)          # also the tabs that hide without data
    block = run.win.blocks["tabs"]
    for tab in block.tabs:
        assert block.select(tab), tab
        run.settle()
    run.session.set_editor_mode(False)
    run.settle()
    return " ".join(block.tabs)


@check
def page_windows(run):
    """every page window opens"""
    from wp.ui import page_window
    for pid in page_window.PAGES:
        page_window.open_page(run.win, pid)
        run.settle()
    run.close_dialogs()
    return " ".join(page_window.PAGES)


@check
def creation_window(run):
    """a character is made in the creation window"""
    from wp.app import creation_drafts as dr
    from wp.app import creation_view as cv
    from wp.ui import creation_start
    win = creation_start.new_character(run.win)
    win.show()
    win.session.change(name="Selftest new")
    win.session.set_race(cv.races(win.session)[0][0])
    win.session.set_class(cv.classes(win.session)[0][0], {})
    r = win.session.dispatch("buy_ability", name="str")
    assert r.ok, r.reason
    for step in range(len(cv.STEPS)):
        win.go(step)
        run.settle()
        win.grab()
    win.open_preview()
    run.settle()
    win.close_preview()
    win.keep()
    assert dr.drafts(run.session), "no draft was kept"
    run.win.answer_choice = win.answer_choice = "create"
    assert win.create(), win.messages[-1:]
    run.settle()
    ch = run.session.character
    assert run.session.name == "Selftest new" and ch.training == 0 and ch.class_info is not None, run.session.name
    assert not dr.drafts(run.session), "the draft stayed"
    run.session.open(run.name)
    run.win.character_changed()
    run.settle()
    return "created, saved, the draft gone"


@check
def menu_dialogs(run):
    """every dialog of the menus opens"""
    opened, names = 0, []
    for key, action in sorted(run.win.actions.items()):
        if key in SKIP_ACTIONS or key.startswith(("rule.", "lang.", "scale.", "theme.")) or not action.isEnabled():
            continue
        action.trigger()
        run.settle()
        opened += run.close_dialogs()
        names.append(key)
    run.session.set_editor_mode(False)
    run.win.set_setting("language", "ru")
    run.settle()
    assert opened >= 8, "only %d windows from %s" % (opened, names)
    return "%d actions, %d windows" % (len(names), opened)


@check
def lite(run):
    """Lite opens and closes"""
    from wp.ui import lite_mode
    mode = lite_mode.of(run.win)
    mode.enter()
    run.settle()
    assert mode.on, "not on"
    mode.leave()
    run.settle()
    assert not mode.on and run.win.isVisible(), "not back"
    return "ok"


@check
def radial_menu(run):
    """a radial menu opens"""
    from PySide6.QtCore import QPoint

    from wp.ui import radial_window
    r = run.session.settings("menu_add", name="Selftest", source="pages")
    assert r.ok, r.reason
    menu = radial_window.open_menu(run.win, r.info["id"], QPoint(600, 400))
    assert menu is not None, "not opened"
    run.settle()
    n = sum(len(x) for x in menu.circles)
    menu.cancel()
    run.settle()
    return "%d places" % n


@check
def item_code(run):
    """the code of an item is copied and pasted"""
    from wp.app import sharing
    run.session.open(run.name)                 # "new demo" of the menus opened another character
    code = sharing.item_code(run.session, _sword(run.session))
    assert code.startswith("WFC1"), "no code: %r" % code[:20]
    r = sharing.import_code(run.session, code)
    assert r.ok, r.reason
    return "%s, %d signs" % (r.info.get("kind"), len(code))


def checks(folder):
    """[(passed, name, detail)] of every check, in the temporary folder."""
    from PySide6.QtWidgets import QApplication
    run = Run(folder)
    run.app = QApplication.instance() or QApplication([])
    was = sys.excepthook

    def caught(kind, value, tb):
        frames = traceback.extract_tb(tb)[-1:]
        run.errors.append("%s: %s (%s:%s)" % (kind.__name__, value, os.path.basename(frames[0].filename),
                                             frames[0].lineno) if frames else "%s: %s" % (kind.__name__, value))

    sys.excepthook = caught
    out = []
    try:
        for fn in CHECKS:
            try:
                out.append((True, fn.__doc__, fn(run)))
            except Exception as e:             # noqa: BLE001 - every check is reported
                out.append((False, fn.__doc__, "%s: %s" % (type(e).__name__, e)))
            if run.errors:
                out.append((False, "no error inside " + fn.__name__, "; ".join(run.errors[:5])))
                run.errors.clear()
    finally:
        if run.win is not None:
            run.close_dialogs()
            run.win.close()
        sys.excepthook = was
    return out


def run(argv, home=None):
    """--selftest [report]: see the module text."""
    base = paths.data_base(argv, SHELL["data_folder"], home)
    i = argv.index("--selftest") + 1
    report = argv[i] if i < len(argv) and not argv[i].startswith("--") else os.path.join(base, "log", "selftest.txt")
    folder = os.path.join(base, TMP)
    shutil.rmtree(folder, ignore_errors=True)
    if not paths.writable(folder):
        return 1
    try:
        results = checks(folder)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    failed = sum(1 for ok, _n, _d in results if not ok)
    lines = ["WipeFinder %s selftest: %d checks, %d failed" % (version.VERSION, len(results), failed)]
    lines += ["%s | %s | %s" % ("OK  " if ok else "FAIL", name, detail) for ok, name, detail in results]
    os.makedirs(os.path.dirname(os.path.abspath(report)), exist_ok=True)
    with io.open(report, "w", encoding="utf-8", newline="\r\n") as f:
        f.write("\n".join(lines) + "\n")
    return 1 if failed else 0
