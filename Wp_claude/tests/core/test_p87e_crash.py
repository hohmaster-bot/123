"""Package 87A2 E2: a program closed by a crash of Qt or Windows. A real crash in a process of its own (an access violation),
then what the next start finds and writes; a normal end and a shutdown of Windows leave nothing.
Run: python Wp_claude/tests/core/test_p87e_crash.py"""
import glob
import io
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _runner import ROOT, Suite  # noqa: E402

from wp.app import crash_trace, report_log  # noqa: E402

S = Suite("test_p87e_crash")
RUN = """
import faulthandler, os, sys
sys.path.insert(0, %r)
from wp.app import crash_trace
t = crash_trace.Trace(%r)
for i in range(100):
    t.line("12:00:00 use_attack {'n': %%d}" %% i)
t.line(r"opened C:\\Users\\Somebody\\Secret\\hero.json")
if %r == "crash":
    faulthandler._read_null()
if %r == "windows":
    t.closing()
    os._exit(1)
t.end()
"""


def run(how):
    folder = os.path.join(tempfile.mkdtemp(prefix="wp_p87e"), "data", "log")
    subprocess.run([sys.executable, "-c", RUN % (ROOT, folder, how, how)], capture_output=True)
    return folder


@S.case("crash", "an access violation: the last 60 journal lines and the place of the crash are found",
        (61, "Windows fatal exception: access violation", True))
def _():
    lines = crash_trace.left(run("crash"))
    at = next(i for i, x in enumerate(lines) if x.startswith(crash_trace.FATAL))
    return at + 1, lines[at], any("File" in x for x in lines[at:])


@S.case("log", "the next start writes them into the usual log without a folder name and names the log", (True, True, False, True))
def _():
    from wp.ui import app
    folder = run("crash")
    said = app.after_crash(report_log.Report(), folder)
    with io.open(glob.glob(os.path.join(folder, "WipeFinder-*.log"))[0], encoding="utf-8") as f:
        text = f.read()
    return (said.startswith(os.path.join("data", "log", "WipeFinder-")), "access violation" in text, "Somebody" in text,
            "<path>/hero.json" in text)


@S.case("ends", "a normal end leaves no file; a shutdown of Windows is no crash; nothing found = nothing is said",
        (False, (), (), ""))
def _():
    from wp.ui import app
    calm, off = run("end"), run("windows")
    return (os.path.exists(crash_trace.path_of(calm)), crash_trace.left(calm), crash_trace.left(off),
            app.after_crash(report_log.Report(), calm))


@S.case("journal", "every journal line of the run is in its file at once; a new run starts it anew", (True, 1))
def _():
    folder = tempfile.mkdtemp(prefix="wp_p87e")
    t = crash_trace.Trace(folder)
    t.line("one")
    there = "one" in crash_trace.left(folder)
    t.end()
    t = crash_trace.Trace(folder)
    t.line("two")
    got = len(crash_trace.left(folder))
    t.end()
    return there, got


if __name__ == "__main__":
    sys.exit(S.run())
