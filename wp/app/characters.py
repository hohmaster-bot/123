"""Package 78 part D (window "Characters"): the list of character files and what can be done with one: open,
rename, copy, delete (into the trash folder), a backup by hand, back from a backup of a chosen date. Qt-free, the file
rules are wp/app/files.py (never a hard delete; the present file is kept as a backup before it is replaced).
Refusals are CommandError with a reason id (name_taken, bad_name, not_found, file_corrupt, save_failed)."""
import calendar
import os
import re
import time
from collections import namedtuple

from wp.app import files
from wp.app import history
from wp.commands.base import CommandError
from wp.settings import designs
from wp.storage import character_io as cio

Row = namedtuple("Row", "name title klass level changed open broken")
Copy = namedtuple("Copy", "path when")
STAMP = re.compile(r"\.([0-9]{8}-[0-9]{6})-[0-9]{3}\.json$")     # the time stamp of a backup file name (UTC)
SHOWN = "%d.%m.%Y %H:%M"                  # the date of a row, in the local time of the computer


def when_of(seconds):
    return time.strftime(SHOWN, time.localtime(seconds))


def row(session, name):
    """One line of the list; a damaged file still has its name and date."""
    path = files.path_of(session.characters_dir, name)
    try:
        changed = when_of(os.path.getmtime(path))
    except OSError:
        changed = ""
    opened = session.character is not None and session.name == name
    try:
        ch = session.character if opened else cio.load(path)
    except cio.NewerFile as e:              # package 80: listed with what can be read; opening it asks
        ch = e.character
        if ch is None:
            return Row(name, "", "", 0, changed, opened, True)
    except (cio.StorageError, OSError):
        return Row(name, "", "", 0, changed, opened, True)
    klass = (ch.class_info.name or ch.class_info.cid) if ch.class_info is not None else ""
    return Row(name, ch.name or name, klass, int(ch.level), changed, opened, False)


def rows(session):
    out = []
    for name in session.list_characters():
        if files.name_problem(name) is None:        # a file the program could never have made is not listed
            out.append(row(session, name))
    return tuple(out)


def _is_open(session, name):
    return session.character is not None and session.name == name


def _follow_name(session, old, new):
    """The character name inside the file follows the file name when the two were the same."""
    path = files.path_of(session.characters_dir, new)
    if _is_open(session, new):
        if session.character.name in ("", old):
            session.dispatch("set_character_name", name=new)
            session.save()
        return
    try:
        ch = cio.load(path)
    except (cio.StorageError, OSError):
        return
    if ch.name == old:
        from dataclasses import replace
        cio.save(replace(ch, name=new), path)


def open_copy(session, src, suffix):
    """Package 80: a copy of what can be read of a file of a newer version (its name ends in `suffix`), then opened;
    returns the new name. The newer file is only read."""
    old, new = files.copy_newer(session.characters_dir, src, suffix)
    if os.path.normcase(os.path.dirname(os.path.abspath(src))) == os.path.normcase(os.path.abspath(session.characters_dir)):
        history.copy(session.characters_dir, old, new)
        session._designs(designs.copied(session.app, old, new))
    session.open(new)
    return new


def rename(session, name, new_name):
    """The open character stays open under its new name."""
    new_name = str(new_name or "").strip()
    if _is_open(session, name) and session.dirty_since is not None:
        session.save()
    session.rename(name, new_name)
    _follow_name(session, name, new_name)
    return new_name


def copy(session, name, new_name):
    new_name = str(new_name or "").strip()
    if _is_open(session, name) and session.dirty_since is not None:
        session.save()
    session.duplicate(name, new_name)
    _follow_name(session, name, new_name)
    return new_name


def delete(session, name):
    """Into the trash folder. The open one is saved and closed first; the window then opens another one."""
    if _is_open(session, name):
        if session.dirty_since is not None:
            session.save()                     # the file in the trash holds the last state
        session.close(save=False)
    return session.delete(name)


def _backup(session, name):
    """A copy of the present state (the open character: with its unsaved changes) into the backup folder."""
    folder, sub = session.characters_dir, session._sub()
    keep = max(1, int(session.setting("backups_count")))
    now = session.clock()
    if not _is_open(session, name):
        return files.make_backup(folder, name, sub, keep, now)
    directory = files.backup_dir(folder, sub)
    dst = os.path.join(directory, "%s.%s%s" % (name, files.stamp(now), files.EXT))
    try:
        cio.save(session.character, dst)
        for old in (dst + cio.BAK_SUFFIX,):
            if os.path.exists(old):
                os.remove(old)
        for old in files.backups_of(folder, name, sub)[keep:]:
            os.remove(old)
    except (OSError, cio.StorageError) as e:
        raise CommandError("the backup of %r failed: %s" % (name, e), "save_failed", values=(name,))
    return dst


def backup_now(session, name):
    """The path of the new backup."""
    out = _backup(session, name)
    if out is None:
        raise CommandError("no character %r" % (name,), "not_found", values=("characters", name))
    return out


def backups(session, name):
    """The backups of a character, the newest first."""
    out = []
    for path in files.backups_of(session.characters_dir, name, session._sub()):
        m = STAMP.search(os.path.basename(path))
        t = calendar.timegm(time.strptime(m.group(1), "%Y%m%d-%H%M%S")) if m else os.path.getmtime(path)
        out.append(Copy(path, when_of(t)))
    return tuple(out)


def restore(session, name, path):
    """The file becomes the chosen backup; the present state is backed up first. The open one is opened again."""
    try:
        ch = cio.load(path)                    # read before the rotation can drop it
    except cio.NewerFile as e:
        raise CommandError("the backup is of a newer version: %s" % e, "newer_file", values=(name,), path=path,
                           readable=False)
    except (cio.StorageError, OSError) as e:
        raise CommandError("the backup is damaged: %s" % e, "file_corrupt", values=(name,), path=path, backup=None)
    opened = _is_open(session, name)
    _backup(session, name)
    try:
        cio.save(ch, files.path_of(session.characters_dir, name))
    except (OSError, cio.StorageError) as e:
        raise CommandError("saving %r failed: %s" % (name, e), "save_failed", values=(name,))
    if opened:
        session.open(name)
    return ch
