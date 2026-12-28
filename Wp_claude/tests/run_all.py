"""Run every test suite of the new code and print ONE summary line.

Suites: Wp_claude/tests/core/test_*.py, model/test_*.py, storage/test_*.py, app/, perf/, ui/ (package 32: the
window shell without a screen; skipped when PySide6 is missing), test_module_size.py,
test_ascii_code.py. The legacy baseline (test_rules_baseline.py) is NOT run here: it has known failures
(BASELINE_REPORT.md) and is run separately.
Prints only failing suites (with their last output lines), then: "suites N, passed P, failed F".
Exit code 1 on any failure.
Package 70 C: the suites run in parallel, one process each, as many at once as the machine has processors; the report
keeps the order and the form of the serial run. The time budgets (perf/) are measured alone, after the others. A suite
that fails among the others is run once more among few others and the second result counts (a timer may be late on a busy
machine); such a suite is named in a line "rerun".
Usage: python Wp_claude/tests/run_all.py [--serial] [--jobs N] [--times]
  --serial = one after another, for debugging; --times = also the seconds of every suite, the slowest first.
"""
import argparse
import glob
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "core"))
import wp_tmp  # noqa: E402,F401  the temporary folders of every suite
TAIL = 15
QUIET = 3                              # the failed ones again: so few at once that the computer is not busy
SLOW = ("test_fuzz.py", "test_topics.py", "test_cache_equal.py")   # minutes long: the pool starts with them


def suites(base=HERE):
    out = []
    for sub in ("core", "model", "storage", "app", "perf", "ui"):
        out += sorted(glob.glob(os.path.join(base, sub, "test_*.py")))
    out += [os.path.join(base, "test_module_size.py"), os.path.join(base, "test_ascii_code.py"),
            os.path.join(base, "test_known_names.py"), os.path.join(base, "test_rule_literals.py"),
            os.path.join(base, "test_review_pack.py"),
            os.path.join(base, "test_break_fresh.py")]   # package 93 (6.1)
    return out


def run(path, cwd=ROOT):
    """(exit code, output lines, seconds); an empty or silent suite proves nothing: a failure (package 18)."""
    start = time.time()
    r = subprocess.run([sys.executable, path], capture_output=True, text=True, errors="replace", cwd=cwd)
    lines = (r.stdout + r.stderr).strip().splitlines()
    took = time.time() - start
    return (r.returncode, lines, took) if lines else (1, ["suite printed nothing (empty file?)"], took)


def alone(path):
    """The suites with time budgets: not beside others."""
    return os.path.basename(os.path.dirname(path)) == "perf"


def slow_first(files):
    """The long suites start first, so that nobody waits for one at the end (a guess by the size of the file)."""
    return sorted(files, key=lambda f: (os.path.basename(f) not in SLOW, -os.path.getsize(f)))


def run_many(files, jobs, runner=run):
    """{path: result} of these suites: `jobs` at once, then the alone ones, then the failed ones again, QUIET at once."""
    if jobs <= 1:
        return {f: runner(f) for f in files}, []
    out = {}
    with ThreadPoolExecutor(jobs) as pool:
        waiting = {f: pool.submit(runner, f) for f in slow_first(f for f in files if not alone(f))}
        for f, w in waiting.items():
            out[f] = w.result()
    again = [f for f in files if f in out and out[f][0] != 0]
    for f in [f for f in files if alone(f)]:
        out[f] = runner(f)
    with ThreadPoolExecutor(min(jobs, QUIET)) as pool:
        out.update(zip(again, pool.map(runner, again)))
    return out, again


def main(argv=()):
    ap = argparse.ArgumentParser()
    ap.add_argument("--serial", action="store_true")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--times", action="store_true")
    args = ap.parse_args(list(argv))
    if args.serial:
        os.environ["WP_SERIAL"] = "1"      # the long suites too (core/_pool.py)
    files = suites()
    results, again = run_many(files, 1 if args.serial else args.jobs)
    for f in again:
        print("rerun %s: %s" % (os.path.relpath(f, ROOT), "passes alone" if results[f][0] == 0 else "fails alone too"))
    failed = [f for f in files if results[f][0] != 0]
    for f in failed:
        print("FAILED %s" % os.path.relpath(f, ROOT))
        for ln in results[f][1][-TAIL:]:
            print("    " + ln)
    if args.times:
        for f in sorted(files, key=lambda f: -results[f][2]):
            print("%7.1f s %s" % (results[f][2], os.path.relpath(f, ROOT)))
    print("suites %d, passed %d, failed %d" % (len(files), len(files) - len(failed), len(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
