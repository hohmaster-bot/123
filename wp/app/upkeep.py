"""Care of the data folder at the start (package 80, ARCH/compat.md), Qt-free.

before_start: the first start of ANOTHER version copies the characters, own catalogs and settings to
<data>/backup-before-<version>/ before anything is read or written; the last KEEP such folders stay.
newer_files: the settings / catalog files that a newer version wrote (one note in the message line)."""
import glob
import io
import os
import shutil

from wp import version as app_version
from wp.catalog import store as cs
from wp.settings import store as st
from wp.storage import newer

VERSION_FILE = "version.txt"
PREFIX = "backup-before-"
KEEP = 3
SKIP = ("*.lock", "*.tmp")


def _read(path):
    try:
        with io.open(path, encoding="utf-8") as f:
            return f.read().strip()
    except (OSError, UnicodeDecodeError):
        return ""


def _has_files(folder):
    return any(files for _root, _dirs, files in os.walk(folder))


def _free(path):
    out, n = path, 1
    while os.path.exists(out):
        n += 1
        out = "%s-%d" % (path, n)
    return out


def _copy(base, parts, dst):
    tmp = dst + ".tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    for part in parts:
        src = os.path.join(base, part)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(tmp, part), ignore=shutil.ignore_patterns(*SKIP))
    os.replace(tmp, dst)
    os.utime(dst)                      # the order of the backups = the time they were made


def _prune(base):
    old = sorted((p for p in glob.glob(os.path.join(glob.escape(base), PREFIX + "*")) if os.path.isdir(p)),
                 key=os.path.getmtime, reverse=True)
    for p in old[KEEP:]:
        shutil.rmtree(p, ignore_errors=True)


def before_start(base, parts, version=app_version.VERSION):
    """base = the data folder, parts = the folders in it that are kept. Returns the backup folder that was made, or "".
    A copy that fails (a full disk) does not stop the start; it is tried again the next time."""
    mark = os.path.join(base, VERSION_FILE)
    if _read(mark) == version:
        return ""
    made = ""
    try:
        if any(_has_files(os.path.join(base, p)) for p in parts):
            made = _free(os.path.join(base, PREFIX + version))
            _copy(base, parts, made)
            _prune(base)
        with io.open(mark, "w", encoding="utf-8", newline="\n") as f:
            f.write(version + "\n")
    except (OSError, shutil.Error):
        return ""
    return made


def _checks(user_dir):
    folder = glob.escape(user_dir)
    catalogs = glob.glob(os.path.join(folder, "catalogs", "*.json")) + glob.glob(os.path.join(folder, "themes.json"))
    return [(os.path.join(user_dir, st.FILE), st.FORMAT, st.TOP)] + [(p, cs.FORMAT, cs.TOP) for p in sorted(catalogs)]


def broken_files(user_dir):
    """The names of the settings / own catalog files that cannot be read (package 90: asked BEFORE they are written anew, and told)."""
    return tuple(os.path.basename(p) for p, _format, _top in _checks(user_dir) if os.path.isfile(p) and newer.plain(p) is None)


def newer_files(user_dir):
    """The names of the settings / own catalog files of a newer version."""
    return tuple(os.path.basename(p) for p, current, top in _checks(user_dir)
                 if os.path.isfile(p) and newer.to_keep(p, current, top) and newer.plain(p) is not None)
