"""Package 80 part A: where the data is kept, the copy of the data of an earlier version and the log file.
Run: python Wp_claude/tests/core/test_p80_data.py"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _runner import Suite  # noqa: E402

from wp import version  # noqa: E402
from wp.app import about, paths, report_log  # noqa: E402

S = Suite("test_p80_data")
TMP = tempfile.mkdtemp(prefix="wp_p80d_")


def put(*parts, text="x"):
    path = os.path.join(TMP, *parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def as_built(fn):
    """fn() as the built program sees it: installed in <TMP>/game."""
    was = paths.installed, paths.program_dir
    paths.installed, paths.program_dir = lambda: True, lambda: os.path.join(TMP, "game")
    try:
        return fn()
    finally:
        paths.installed, paths.program_dir = was


def rel(path):
    return os.path.relpath(path, TMP).replace(os.sep, "/")


@S.case("where", "package 80 A: the built program keeps data/ beside the exe; from the source --data DIR, else the folder "
        "under the home folder", ("game/data", "home/WipeFinder", "own", "own"))
def _():
    home = os.path.join(TMP, "home")
    own = os.path.join(TMP, "own")
    built = as_built(lambda: rel(paths.data_base(["x"], "WipeFinder", home)))
    source = rel(paths.data_base(["x"], "WipeFinder", home))
    given = rel(paths.data_base(["x", "--data", own], "WipeFinder", home))
    return built, source, given, as_built(lambda: rel(paths.data_base(["x", "--data", own], "WipeFinder", home)))


@S.case("writable", "a folder the program cannot write is told apart, nothing is left in one it can",
        (True, [], False))
def _():
    ok = os.path.join(TMP, "writable")
    first = paths.writable(ok)
    blocked = put("blocked")                       # a file where the folder should be
    return first, os.listdir(ok), paths.writable(os.path.join(blocked, "data"))


@S.case("old-data", "the question about the earlier data: only while this folder has no characters and the old one has; "
        "yes = a plain copy, the old one stays; asked once", (
        "", True, ["hero.json"], True, "", "", "", ["copied"]))
def _():
    old, new, none = (os.path.join(TMP, "od", n) for n in ("old", "new", "none"))
    nothing = paths.old_data(new, none, "characters")
    put("od", "old", "characters", "hero.json", text="{}")
    put("od", "old", "settings", "app_settings.json", text="{}")
    put("od", "old", "settings", "wipefinder.lock")
    due = paths.old_data(new, old, "characters") == old
    paths.answer_old(new, old, ("characters", "settings"), True)
    copied = sorted(os.listdir(os.path.join(new, "characters")))
    kept = (os.path.exists(os.path.join(old, "characters", "hero.json"))
            and not os.path.exists(os.path.join(new, "settings", "wipefinder.lock")))
    os.remove(os.path.join(new, "characters", "hero.json"))
    again = paths.old_data(new, old, "characters")
    refused = os.path.join(TMP, "od", "refused")
    paths.answer_old(refused, old, ("characters", "settings"), False)
    with open(os.path.join(new, paths.ANSWER)) as f:
        answer = f.read().split()
    return (nothing, due, copied, kept, again, paths.old_data(refused, old, "characters"),
            paths.old_data(old, old, "characters"), answer)


@S.case("long", "a data folder near the 260 signs of Windows is used in the long form; files deep inside can be written",
        (True, True, True, "x"))
def _():
    short = os.path.join(TMP, "short")
    deep = os.path.join(TMP, "a" * 90, "b" * 90)
    base = paths.long_form(deep)
    target = os.path.join(base, "characters", "backups", "c" * 40 + ".json")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w") as f:
        f.write("x")
    with open(target) as f:
        read = f.read()
    return paths.long_form(short) == short, base.startswith(paths.PREFIX), len(target) > 260, read


def report(tag):
    home = os.path.join(TMP, "Users", "Somebody")
    return report_log.Report(((home, "<home>"),), clock=lambda: 1766000000.0), home, os.path.join(TMP, tag)


@S.case("log-content", "the log: the version, Windows, refusals and errors with their place in wp/; no folder names",
        (True, True, True, True, True, False, False))
def _():
    r, home, folder = report("log1")
    r.add("refused", "cast_spell over_mana_level {'path': '%s'}" % os.path.join(home, "WipeFinder", "a.json"))
    try:
        from wp.commands import dispatch
        dispatch(None, "no_such_command")
    except Exception as e:                        # noqa: BLE001 - any error of the program
        r.error(type(e), e, e.__traceback__)
    r.add("warning", "D:\\Secret Folder\\more\\file.json is odd")
    path = r.write(folder, (("screen", "1366 x 768"),))
    with open(path, encoding="utf-8") as f:
        text = f.read()
    return (os.path.basename(path).startswith("WipeFinder-2025-12-"), "%s (%s)" % (about.app_name(), version.VERSION) in text,
            "Windows " in text and "screen: 1366 x 768" in text, "wp/commands/" in text, "<home>" in text,
            "Somebody" in text, "Secret Folder" in text)


@S.case("log-keep", "the newest 10 log files stay; a second write of the day is added to its file without repeating the "
        "events", (10, False, 2, 1))
def _():
    r, _home, folder = report("log2")
    for day in range(1, 13):
        put("log2", "WipeFinder-2020-01-%02d.log" % day)
    r.add("refused", "one thing")
    path = r.write(folder)
    r.write(folder)
    names = sorted(os.listdir(folder))
    with open(path, encoding="utf-8") as f:
        text = f.read()
    return len(names), "WipeFinder-2020-01-03.log" in names, text.count("=" * 60), text.count("one thing")


if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(paths.long_form(TMP) if len(TMP) > paths.LONG else TMP, ignore_errors=True)
    shutil.rmtree(paths.PREFIX + TMP, ignore_errors=True)        # the deep folders of the case "long"
    sys.exit(code)
