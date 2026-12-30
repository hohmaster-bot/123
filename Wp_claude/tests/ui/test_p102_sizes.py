"""Package 102 (queue task 84, A1): EVERY window of the program at 1366x768 and 1920x1080 and at the scales 1.0, 1.15 and 1.4: nothing scrolls sideways, no
word is cut, nothing stands outside, no window takes more than 95 % of the screen, and all of them use the one base of the sizes
(wp/ui/dialog_size.py). A new window class comes into the walk through tools/ui_sweep.py (test_p65a fails when it is never opened).
Three walks at once, each about two minutes. ASCII only. Run: python Wp_claude/tests/ui/test_p102_sizes.py"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

S = Suite("test_p102_sizes")
SCALES = ("1.0", "1.15", "1.4")
BARE = []                              # not one window with a size of its own
FOUND = {}


def walks():
    if not FOUND:
        code = "import sys, json; sys.path.insert(0, %r); import _p102_windows as w; print('@@' + json.dumps(w.faults(float(sys.argv[1]))))" % HERE
        runs = [(s, subprocess.Popen([sys.executable, "-c", code, s], stdout=subprocess.PIPE, stderr=subprocess.PIPE)) for s in SCALES]
        for s, run in runs:
            out, err = run.communicate()
            line = [x for x in out.decode("ascii", "replace").splitlines() if x.startswith("@@")]
            FOUND[s] = json.loads(line[0][2:]) if line else [{"crash": err.decode("ascii", "replace")[-600:]}, [], 0, []]
    return FOUND


for scale in SCALES:
    @S.case("windows-" + scale, "every window at the scale %s: no sideways bar, no cut word, nothing outside, at most 95 %% of the screen" % scale, ({}, []))
    def _(scale=scale):
        faults, _bare, _n, errors = walks()[scale]
        return faults, errors


@S.case("one-base", "every window uses the one base of the sizes; the walk really met them (at least 80)", (BARE, True))
def _():
    _faults, bare, n, _errors = walks()["1.0"]
    return bare, n >= 80


if __name__ == "__main__":
    sys.exit(S.run())
