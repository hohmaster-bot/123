"""Settings and own catalogs of a newer version (package 80, ARCH/compat.md): such a file is read as far as this
version can, and before the FIRST write over it the file is copied to <file>.newer-<date>. The same copy is kept of a
file that cannot be read at all, so that nothing is lost by writing a fresh one over it."""
import io
import json
import os
import shutil
import time

from wp import version

MARK = ".newer-"


def is_newer(data, current, known):
    """data = the plain JSON of a settings / catalog file; current = the format of this version; known = its top keys.
    A file without "app" (made before the release) is never newer by its keys."""
    if not isinstance(data, dict):
        return False
    got = data.get("format")
    if isinstance(got, int) and got > current:
        return True
    app = data.get("app")
    return version.newer(app) or bool(app) and any(k not in known for k in data)


def plain(path):
    """The plain JSON of a file, or None when it cannot be read."""
    try:
        with io.open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError, RecursionError):
        return None
    return data if isinstance(data, dict) else None


def to_keep(path, current, known):
    """Must the file be copied aside before it is written over? (it is newer, or it cannot be read)"""
    if not os.path.isfile(path):
        return False
    data = plain(path)
    return data is None or is_newer(data, current, known)


def keep_aside(path, current, known, now=None):
    """The copy, when one is needed; returns its path or "". An earlier copy is never written over."""
    if not to_keep(path, current, known):
        return ""
    base = path + MARK + time.strftime("%Y%m%d", time.localtime(now))
    out, n = base, 1
    while os.path.exists(out):
        n += 1
        out = "%s-%d" % (base, n)
    shutil.copy2(path, out)
    return out
