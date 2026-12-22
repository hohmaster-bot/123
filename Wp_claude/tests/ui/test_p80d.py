"""Package 80 part D 8: the program checks itself (--selftest) from the source tree; the same switch is run on the built
and the installed program by hand. Run: python Wp_claude/tests/ui/test_p80d.py"""
import io
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

S = Suite("test_p80d")


@S.case("selftest", "--selftest: every check passes, exit code 0, a text report; the temporary data folder is gone",
        (0, True, True, []))
def _():
    base = tempfile.mkdtemp(prefix="wp_p80st_")
    report = os.path.join(base, "report.txt")
    try:
        start = "import sys; from wp.ui.app import main; sys.exit(main())"     # what run_wp.py does
        code = subprocess.run([sys.executable, "-c", start, "--data", base, "--selftest", report], cwd=ROOT,
                              timeout=600).returncode
        with io.open(report, encoding="utf-8") as f:
            lines = f.read().splitlines()
        left = sorted(n for n in os.listdir(base) if n != "report.txt")
        return (code, lines[0].endswith(" 0 failed"), len(lines) > 10 and all(x.startswith("OK") for x in lines[1:]),
                left)
    finally:
        shutil.rmtree(base, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(S.run())
