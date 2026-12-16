"""Package 70 C: the long suites (app/test_topics, app/test_fuzz) share their independent parts out to processes.
spread(fn, parts) = [fn(part) for part in parts] in the same order; fn is a module-level function of the suite (Windows starts
the processes anew and imports the suite). WP_SERIAL=1 (run_all --serial) = one after another in this process."""
import os
from concurrent.futures import ProcessPoolExecutor


def spread(fn, parts):
    parts = list(parts)
    jobs = min(os.cpu_count() or 1, len(parts))
    if jobs <= 1 or os.environ.get("WP_SERIAL"):
        return [fn(p) for p in parts]
    with ProcessPoolExecutor(jobs) as pool:
        return list(pool.map(fn, parts))
