"""Deliberate break check (CLAUDE.md "Standard package procedure").

Each registry entry (Wp_claude/tests/breaks/*.py, list ENTRIES) breaks ONE rule in the code and names the
test suites that must fail:
    dict(id="...", file="wp/...", old="exact text", new="broken text", suites=("core/test_x.py", ...), rule="...")
`old` / `new` are written with "\\n"; they are matched with the file's own line endings.
The runner copies wp/, Wp_claude/tests/, Wp_claude/RULES/, Wp_claude/UI/ and Wp_claude/tools/ to a TEMP directory, checks that
each named suite passes there WITHOUT a break (else the entry proves nothing: "not applied"), applies one break at a time
THERE (the working tree is never touched), runs only the named suites, and reports caught / missed per entry.
Exit code 1 if any entry is missed or does not apply.
Package 70 C: as many workers as the machine has processors, each with a copy of its own, so two breaks never meet; first
every named suite runs once on a clean copy, then the entries are shared out. The lines keep the registry order. A suite
of a broken copy stops at its first FAIL (WP_FAIL_FAST) and the first suite that fails is enough: the answer is the same.
A missed entry is tried once more, alone, before it counts.
Usage: python Wp_claude/tests/break_check.py [--serial] [--jobs N] [id-prefix ...]
"""
import argparse
import glob
import importlib.util
import os
import queue
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "core"))
import wp_tmp  # noqa: E402,F401  the copies of the tree
COPY = ("wp", os.path.join("Wp_claude", "tests"), os.path.join("Wp_claude", "RULES"), os.path.join("Wp_claude", "tools"),
        os.path.join("Wp_claude", "TRANSLATION_TODO.md"), os.path.join("Wp_claude", "REVIEW_PACK"),
        os.path.join("Wp_claude", "ARCH"),                # view_contract.md (review 5 F30)
        os.path.join("Wp_claude", "UI"),
        "README.md")                                       # package 81: the name of the release                  # package 65: the interface inventory


def registry():
    out = []
    for f in sorted(glob.glob(os.path.join(HERE, "breaks", "*.py"))):
        if os.path.basename(f).startswith("_"):
            continue
        spec = importlib.util.spec_from_file_location("breaks_" + os.path.basename(f)[:-3], f)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        out += list(mod.ENTRIES)
    return out


def _copy(tmp):
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc")
    for rel in COPY:
        src = os.path.join(ROOT, rel)
        if os.path.isfile(src):
            os.makedirs(os.path.dirname(os.path.join(tmp, rel)), exist_ok=True)
            shutil.copy2(src, os.path.join(tmp, rel))
        elif os.path.isdir(src):
            shutil.copytree(src, os.path.join(tmp, rel), ignore=ignore)


def _passes(suite, tmp, broken=False):
    env = dict(os.environ, WP_FAIL_FAST="1", PYTHONDONTWRITEBYTECODE="1") if broken else None
    r = subprocess.run([sys.executable, os.path.join(tmp, "Wp_claude", "tests", suite)], capture_output=True, cwd=tmp,
                       env=env)
    return r.returncode == 0


def check(entry, tmp, clean):
    """'caught', 'missed' or 'not applied (...)' for one entry, run inside the temp copy.
    clean: {suite: passes without any break}; a suite that already fails proves nothing (package 18)."""
    bad = [s for s in entry["suites"] if not clean[s]]
    if bad:
        return "not applied (suite fails without a break: %s)" % ", ".join(bad)
    path = os.path.join(tmp, entry["file"])
    raw = open(path, "rb").read()
    nl = b"\r\n" if b"\r\n" in raw else b"\n"
    old = entry["old"].encode("utf-8").replace(b"\n", nl)
    new = entry["new"].encode("utf-8").replace(b"\n", nl)
    if raw.count(old) != 1:
        return "not applied (pattern found %d times)" % raw.count(old)
    stamp = os.stat(path)
    try:
        open(path, "wb").write(raw.replace(old, new))
        return "missed" if all(_passes(s, tmp, broken=True) for s in entry["suites"]) else "caught"
    finally:
        open(path, "wb").write(raw)
        os.utime(path, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))      # the compiled clean module is valid again


def _parallel(entries, jobs, base):
    """[result per entry]: every worker takes a copy of the tree out of a queue, breaks it, mends it, gives it back."""
    jobs = min(jobs, max(1, len(entries)))
    copies = queue.Queue()

    def ready(i):
        tmp = os.path.join(base, str(i))
        _copy(tmp)
        copies.put(tmp)

    def inside(fn, *args):
        tmp = copies.get()
        try:
            return fn(*args, tmp)
        finally:
            copies.put(tmp)

    with ThreadPoolExecutor(jobs) as pool:
        list(pool.map(ready, range(jobs)))
        suites = sorted({s for e in entries for s in e["suites"]})
        clean = dict(zip(suites, pool.map(lambda s: inside(_passes, s), suites)))
        tmp = copies.get()
        for s in [s for s in suites if not clean[s]]:      # a busy machine is not a failure: once more, alone
            clean[s] = _passes(s, tmp)
            print("%-8s %-40s %s" % ("rerun", s, "passes on the second run" if clean[s] else "fails twice on the clean copy"))
        copies.put(tmp)
        out = list(pool.map(lambda e: inside(lambda t: check(e, t, clean)), entries))
    tmp = copies.get()
    return [check(e, tmp, clean) if res == "missed" else res for e, res in zip(entries, out)]


def main(argv=()):
    ap = argparse.ArgumentParser()
    ap.add_argument("--serial", action="store_true")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    ap.add_argument("prefixes", nargs="*")
    args = ap.parse_args(list(argv))
    entries = [e for e in registry() if not args.prefixes or any(e["id"].startswith(p) for p in args.prefixes)]
    base = tempfile.mkdtemp(prefix="wp_breaks_")
    try:
        results = _parallel(entries, 1 if args.serial else max(1, args.jobs), base)
    finally:
        shutil.rmtree(base, ignore_errors=True)
    bad = len([r for r in results if r != "caught"])
    for e, res in zip(entries, results):
        print("%-8s %-40s %s" % ("ok" if res == "caught" else "MISSED", e["id"], "" if res == "caught" else res))
    print("entries %d, caught %d, missed %d" % (len(entries), len(entries) - bad, bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
