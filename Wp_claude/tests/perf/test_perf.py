"""Package 23 B: performance budgets of the heavy character (wp/app/data/perf_budgets.json; they depend on the
hardware, with a margin). run_all measures this suite alone, so only what is timed stands here: the read cache is
compared in app/test_cache_equal.py (package 75 C). Run: python Wp_claude/tests/perf/test_perf.py"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import ROOT, Suite  # noqa: E402

sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "Wp_claude", "tools"))
import bench  # noqa: E402
import heavy  # noqa: E402

from wp.app.session import Session  # noqa: E402

S = Suite("test_perf")
B = bench.budgets()
BEST_OF = 3                            # package 29 C: a budget never fails from one slow run
M = bench.measure(repeat=BEST_OF)


def slow_views():
    return sorted(name for name, v in M["views_ms"].items() if v > B["view_ms"])


S.case("b-views", "pkg 23: every panel view of the heavy character under the view budget", [])(slow_views)
S.case("b-dispatch", "pkg 23: one command + all views under the budget", True)(lambda: M["dispatch_all_views_ms"] < B["dispatch_all_views_ms"])
S.case("b-load", "pkg 23: opening the heavy character under the budget", True)(lambda: M["load_ms"] < B["load_ms"])

def _journal_save():
    """Package 27 E (review 5 F29): the heavy character with a 50 000-line journal, opened by the Session (journal_mode
    full: the old lines go into the archive at once), then one command and a save: under the save budget."""
    import time
    from dataclasses import replace
    from wp.model.character import LogEntry
    d = tempfile.mkdtemp(prefix="wp_perf_j_")
    try:
        ch = heavy.heavy()
        log = tuple(LogEntry(seq=i + 1, command="take_damage", kind="damage", params={"amount": 3},
                             at="20260101-000000-000") for i in range(JOURNAL_LINES))
        ch = replace(ch, log=log, log_seq=JOURNAL_LINES)
        s = Session(os.path.join(d, "ch"), os.path.join(d, "user"))
        s.new("heavy", ch)
        s.dispatch("add_experience", amount=1)
        best = None
        for _ in range(BEST_OF):
            t = time.perf_counter()
            s.save()
            ms = (time.perf_counter() - t) * 1000.0
            best = ms if best is None else min(best, ms)
        return best < B["save_journal_ms"], len(s.full_log())
    finally:
        shutil.rmtree(d, ignore_errors=True)


JOURNAL_LINES = 50000
S.case("b-save-journal", "pkg 27 E: save of the heavy character with a 50 000-line journal (archived) under the budget; "
       "the full log keeps 50 001 lines", (True, 50001))(_journal_save)

if __name__ == "__main__":
    print("load %.1f ms, dispatch + views %.1f ms, slowest view %.1f ms" % (
        M["load_ms"], M["dispatch_all_views_ms"], max(M["views_ms"].values())))
    sys.exit(S.run())
