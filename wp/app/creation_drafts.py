"""Drafts of new characters (package 82 D, ARCH/compat.md): <characters>/drafts/<file>.json, field "app", atomic
save. Inside the characters folder, so a backup and the uninstaller treat a draft as a character; it never shows in
the list of characters (that list reads only the files directly in the folder). A draft of a newer version is never
written over."""
import io
import json
import os
import time

from wp import version
from wp.app import creation as cr
from wp.app import files
from wp.storage import file_replace

FOLDER = "drafts"
FORMAT = "wipefinder.draft"
VERSION = 1
EXT = ".json"
# the fields of a draft file beyond creation.new_draft, and of one of its choices (compat: only add)
ADDED = ("app", "assigned", "file", "format", "version")
STEP_FIELDS = ("cmd", "gm", "key", "of", "params", "section")
OWN_KEYS = ("app", "counter", "file", "format", "version", "money", "training", "rules")


def folder_of(session):
    return os.path.join(session.characters_dir, FOLDER)


def path_of(session, file_name):
    return os.path.join(folder_of(session), file_name + EXT)


def is_empty(draft):
    """Nothing was chosen: there is nothing to keep."""
    fresh = cr.new_draft(draft["rules"])
    per = cr.rule_data(draft["rules"])
    same = all(draft.get(k) == v for k, v in fresh.items() if k not in OWN_KEYS)
    return same and draft["training"] == per["training"] and draft["money"] == per["money"]


def read(path):
    """A draft file as a draft, or None. A missing field gets its default (only-add)."""
    try:
        with io.open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError, RecursionError):
        return None
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        return None
    return dict(cr.new_draft(str(data.get("rules", ""))), **data)


def _free_name(session, wanted):
    base = "".join(c for c in wanted if c not in files.BAD_CHARS and ord(c) >= 32).strip(" .") or "draft"
    if files.name_problem(base):
        base = "draft"
    name, n = base, 1
    while os.path.exists(path_of(session, name)):
        n += 1
        name = "%s %d" % (base, n)
    return name


def keep(session, draft):
    """Write the draft (the same file as before). Returns its path, or "" when there is nothing to keep."""
    if is_empty(draft):
        return ""
    name = draft.get("file") or ""
    if not name or version.newer(draft.get("app")):      # a newer one stays; this version writes beside it
        name = _free_name(session, draft.get("name", ""))
    draft["file"] = name
    data = dict(draft, format=FORMAT, version=VERSION, app=version.VERSION)
    path = path_of(session, name)
    os.makedirs(folder_of(session), exist_ok=True)
    tmp = path + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    file_replace.replace(tmp, path)
    return path


def drafts(session):
    """((file name, draft, "YYYY-MM-DD HH:MM"), ...), the newest first."""
    folder, out = folder_of(session), []
    if not os.path.isdir(folder):
        return ()
    for f in os.listdir(folder):
        path = os.path.join(folder, f)
        if not f.endswith(EXT) or not os.path.isfile(path):
            continue
        draft = read(path)
        if draft is None:
            continue
        draft["file"] = f[:-len(EXT)]
        at = os.path.getmtime(path)
        out.append((at, draft["file"], draft, time.strftime("%Y-%m-%d %H:%M", time.localtime(at))))
    return tuple((name, d, when) for _at, name, d, when in sorted(out, key=lambda x: -x[0]))


def delete(session, file_name):
    try:
        os.remove(path_of(session, file_name))
    except OSError:
        return False
    return True


def copy(session, file_name, suffix):
    """A second draft of the same choices (to compare). Returns its file name, "" when it cannot be read."""
    draft = read(path_of(session, file_name))
    if draft is None:
        return ""
    draft["name"] = (draft.get("name", "") + " " + suffix).strip()
    draft["file"] = ""
    keep(session, draft)
    return draft["file"]
