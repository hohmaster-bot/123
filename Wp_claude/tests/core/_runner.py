"""Tiny test runner for core tests (no pytest needed).

Each case is a function returning the actual value; it is compared with the
expected value. Any mismatch or exception -> FAIL, exit code 1.
With WP_FAIL_FAST=1 in the environment the first FAIL ends the suite (the break check needs one, package 70).
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import wp_tmp  # noqa: E402,F401  one place for the temporary folders
if hasattr(sys.stdout, "reconfigure"):     # package 67: the minus sign U+2212 is not in the code page of a Russian console
    sys.stdout.reconfigure(errors="backslashreplace")


def _really_close():
    """Between two cases the closed windows are deleted, as the loop of the program does it; processEvents alone never
    does, and the windows of a long suite filled the memory until the process fell (package 89A)."""
    qt = sys.modules.get("PySide6.QtCore")
    if qt is not None and qt.QCoreApplication.instance() is not None:
        qt.QCoreApplication.sendPostedEvents(None, qt.QEvent.DeferredDelete)


class Suite(object):
    def __init__(self, name):
        self.name = name
        self.cases = []

    def case(self, cid, src, expected):
        def deco(fn):
            self.cases.append((cid, src, expected, fn))
            return fn
        return deco

    def run(self):
        failed = 0
        print("| id | source | expected | got | status |")
        print("|---|---|---|---|---|")
        share = os.environ.get("WP_SHARE")      # "1/4": only every 4th case, from the 1st (a long suite in parts, package 87A)
        if share:
            i, n = (int(x) for x in share.split("/"))
            self.cases = self.cases[i - 1::n]
        for cid, src, expected, fn in self.cases:
            try:
                got = fn()
                ok = got == expected
                got_s = repr(got)
            except Exception as e:  # a crash is a failure too
                ok = False
                got_s = "%s: %s" % (type(e).__name__, e)
            _really_close()
            if not ok:
                failed += 1
            print("| %s | %s | %r | %s | %s |" % (
                cid, src, expected, got_s, "PASS" if ok else "FAIL"))
            if failed and os.environ.get("WP_FAIL_FAST"):
                break
        print()
        print("%s: TOTAL %d, PASS %d, FAIL %d" % (
            self.name, len(self.cases), len(self.cases) - failed, failed))
        return 1 if failed else 0
