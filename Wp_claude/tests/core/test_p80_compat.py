"""Package 80 part 0b (ARCH/compat.md): every file a released version writes opens in every later one.
- ONLY ADD: nothing of compat/schema_1.json is gone, renamed or of another type; a new field has a default;
- the sample files of the release open with the code of now and give the same key numbers;
- a file of a newer version is never written over; upgrades.py is the one place that changes a format;
- another version copies the data aside before it starts; a removed catalog entry breaks no sheet.
Run: python Wp_claude/tests/core/test_p80_compat.py"""
import glob
import json
import os
import shutil
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "Wp_claude", "tools"))
from _runner import Suite  # noqa: E402

import compat_samples  # noqa: E402
import make_compat  # noqa: E402

from wp import version  # noqa: E402
from wp.app import characters, files, history, upkeep, views  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import CommandError  # noqa: E402
from wp.model.character import Character, Item, LogEntry  # noqa: E402
from wp.settings import store as st  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402
from wp.storage import upgrades  # noqa: E402

S = Suite("test_p80_compat")
TMP = tempfile.mkdtemp(prefix="wp_p80c_")
WAY_OUT = ("only add: keep it, or change the format with a step in wp/storage/upgrades.py; the list is made anew only "
           "at a release: python Wp_claude/tools/make_compat.py --release (ARCH/compat.md)")
LATER = "2099.01.01"


def frozen():
    with open(make_compat.SCHEMA, encoding="utf-8") as f:
        return json.load(f)


def missing(old, new, where=""):
    """What of the frozen list is not in the list of now, as texts."""
    if isinstance(old, dict):
        if not isinstance(new, dict):
            return ["%s: changed" % where]
        out = []
        for k, v in old.items():
            out += missing(v, new[k], where + "/" + k) if k in new else ["%s/%s: gone" % (where, k)]
        return out
    if isinstance(old, list):
        return ["%s: %s gone" % (where, x) for x in old if x not in new]
    return [] if old == new else ["%s: %r is now %r" % (where, old, new)]


def work(tag):
    """A copy of the release samples that may be changed."""
    out = os.path.join(TMP, tag)
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(make_compat.SAMPLES, out)
    return out


def opened(folder, name):
    s = Session(os.path.join(folder, "characters"), os.path.join(folder, "settings"))
    s.open(name)
    return s


def expected():
    with open(os.path.join(make_compat.SAMPLES, "expected.json"), encoding="utf-8") as f:
        return json.load(f)


def raw(path):
    with open(path, "rb") as f:
        return f.read()


def newer_text(change=None, app=LATER, base=None):
    data = json.loads(cio.dumps(base or Character(level=3, items=(Item("sw", "Sword"),))))
    data["app"] = app
    if change:
        change(data)
    return json.dumps(data)


def verdict(text):
    """("loaded", ch) / ("newer", the readable character or None) / ("broken", None)."""
    try:
        return "loaded", cio.loads(text)
    except cio.NewerFile as e:
        return "newer", e.character
    except cio.StorageError:
        return "broken", None


def reason(fn):
    try:
        fn()
    except CommandError as e:
        return e.reason
    return "done"


# ---------------------------------------------------------------- 1 only add
@S.case("schema-only-add", "package 80 0b.1: nothing of the frozen list is gone, renamed or of another type", ("", []))
def _():
    now = make_compat.schema()
    old = frozen()
    old_records, new_records = old.pop("records"), now.pop("records")
    bad = missing(old, now)
    for name, fields in old_records.items():
        have = new_records.get(name)
        if have is None:
            bad.append("records/%s: gone" % name)
            continue
        for field, spec in fields.items():
            if field not in have:
                bad.append("records/%s.%s: gone" % (name, field))
            elif have[field]["type"] != spec["type"]:
                bad.append("records/%s.%s: %s is now %s" % (name, field, spec["type"], have[field]["type"]))
    gone_ids = []
    for line in [b for b in bad if b.startswith("/catalog_ids/")]:
        kind, eid = line.split(":")[0].split("/")[2], line.split(": ")[1].rsplit(" ", 1)[0]
        cat = cs.load_shipped(kind)
        if cat is not None and (eid in cat.retired or eid in cat.meta.get("moved", {})):
            gone_ids.append(line)          # removed the right way: to "retired" (with an optional new id)
    bad = [b for b in bad if b not in gone_ids]
    return (WAY_OUT if bad else "", bad[:10])


@S.case("schema-new-default", "package 80 0b.1: a field added after the release has a default", [])
def _():
    old, now = frozen()["records"], make_compat.schema()["records"]
    return ["%s.%s" % (name, f) for name, fields in now.items() if name in old
            for f, spec in fields.items() if f not in old[name] and not spec["default"]]


# ---------------------------------------------------------------- 2 samples
def _types(v, out):
    if isinstance(v, dict):
        if "_t" in v:
            out.add(v["_t"])
        for x in v.values():
            _types(x, out)
    elif isinstance(v, list):
        for x in v:
            _types(x, out)
    return out


@S.case("samples-every-type", "package 80 0b.2: the rich sample holds every record type of the release at least once", [])
def _():
    with open(os.path.join(make_compat.SAMPLES, "characters", "rich.json"), encoding="utf-8") as f:
        have = _types(json.load(f), set())
    return sorted(set(frozen()["records"]) - have)


@S.case("samples-numbers", "package 80 0b.2: the samples open with the code of now: HP, AC, attacks, mana, load as they "
        "were", (True, True, True))
def _():
    folder = work("numbers")
    want = expected()["characters"]
    out = []
    for name in ("rich", "klementin"):
        s = opened(folder, name)
        got = json.loads(json.dumps(compat_samples.numbers(s)))
        out.append(got == want[name])
    app = st.load(os.path.join(make_compat.SAMPLES, "settings"))     # read only; a character picks its own design
    out.append([d["name"] for d in app.designs if d["id"] in ("fight", "talk")] == ["Fight", "Talk"]
               and st.get(app, "font_size") == 14)
    return tuple(out)


@S.case("samples-codes", "package 80 0b.2: the three item codes of the release are still read", True)
def _():
    with open(os.path.join(make_compat.SAMPLES, "codes.txt"), encoding="ascii") as f:
        codes = f.read().split()
    got = [[kind, entry["name"]] for kind, entry in (cs.import_code(c) for c in codes)]
    return len(codes) == 3 and got == expected()["codes"]


@S.case("samples-own-catalogs", "package 80 0b.2: the own catalogs of the release are read with their entries",
        (True, True, True))
def _():
    s = opened(work("catalogs"), "rich")
    return tuple(any(e["name"] == name for e in s.catalog(kind).user.entries) for kind, name in (
        ("items", "Own rope"), ("statuses", "Own blessing"), ("weapon_groups", "Own blades")))


# ---------------------------------------------------------------- 3 a newer version
@S.case("app-written", "package 80 0b.3: every file the program writes says its version", [True] * 5)
def _():
    s = opened(work("app"), "rich")
    assert s.dispatch("set_character_name", name="Rich").ok
    s.save()
    s.settings("settings_set", key="font_size", value=15)
    s.catalog_command("items", "catalog_add_entry", fields={"name": "Lamp"})
    history.append(s.characters_dir, "rich", (LogEntry(999999, "x", "info", {}, {}),))
    code = cs.export_entry("items", {"id": "x", "name": "X"})
    import base64
    import zlib
    bundle = json.loads(zlib.decompress(base64.urlsafe_b64decode(code[len(cs.CODE_PREFIX):])))
    paths = [os.path.join(s.characters_dir, "rich.json"), os.path.join(s.user_dir, st.FILE),
             os.path.join(s.user_dir, "catalogs", "items.json")]
    out = []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            out.append(json.load(f).get("app") == version.VERSION)
    with open(history.path_of(s.characters_dir, "rich"), encoding="ascii") as f:
        out.append([json.loads(line).get("app") for line in f if line.strip()][-1] == version.VERSION)
    out.append(bundle["app"] == version.VERSION)
    return out


@S.case("newer-verdicts", "package 80 0b.3: a newer app, an unknown field or record = a newer version; a file without "
        "\"app\" loses an unknown field silently; a later format that cannot be read = only the message",
        ("newer", "newer", "newer", "loaded", "newer", True, "loaded"))
def _():
    newer_app = verdict(newer_text())[0]
    field = verdict(newer_text(lambda d: d["character"].update(wings=2), app=version.VERSION))[0]
    record = newer_text(lambda d: d["character"].update(items=d["character"]["items"] + [{"_t": "Wing", "a": 1}]),
                        app=version.VERSION)
    kind, ch = verdict(record)
    old = verdict(newer_text(lambda d: (d.pop("app"), d["character"].update(wings=2))))[0]
    hopeless = verdict(newer_text(lambda d: (d.update(version=2), d["character"].update(level="high"))))
    return (newer_app, field, kind, old, hopeless[0], len(ch.items) == 1 and hopeless[1] is None,
            verdict(newer_text(app="2020.01.01"))[0])


def later_file(tag, name="hero"):
    folder = os.path.join(TMP, tag, "characters")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name + ".json")
    base = Character(name=name, level=3)
    with open(path, "w", encoding="utf-8") as f:
        f.write(newer_text(lambda d: d["character"].update(wings=2), base=base))
    return Session(folder, os.path.join(TMP, tag, "settings")), folder, path


@S.case("newer-copy", "package 80 0b.3: opening a newer file is refused; the copy <name> (old) is opened and saved; the "
        "newer file keeps every byte", ("newer_file", True, "hero (old)", "hero (old)", 3, True, "hero (old) 2"))
def _():
    s, folder, path = later_file("copy")
    before = raw(path)
    refused = reason(lambda: s.open("hero"))
    try:
        s.open("hero")
    except CommandError as e:
        readable = e.params["readable"]
    new = characters.open_copy(s, path, " (old)")
    s.dispatch("set_character_name", name=new)
    s.save()
    again = characters.open_copy(s, path, " (old)")
    return (refused, readable, new, cio.load(files.path_of(folder, new)).name, s.character.level, raw(path) == before,
            again)


@S.case("newer-never-written", "package 80 0b.3: saving over a newer file, renaming, copying and restoring it are "
        "refused; its row is listed", ("StorageError", "newer_file", "newer_file", ("hero", False), True))
def _():
    s, folder, path = later_file("never")
    before = raw(path)
    try:
        cio.save(Character(), path)
        saved = "saved"
    except cio.StorageError:
        saved = "StorageError"
    renamed = reason(lambda: s.rename("hero", "other"))
    copied = reason(lambda: s.duplicate("hero", "twin"))
    row = characters.rows(s)[0]
    return saved, renamed, copied, (row.title, row.broken), raw(path) == before


@S.case("newer-settings", "package 80 0b.3: newer settings are read, then copied to <file>.newer-<date> before the first "
        "write; a broken file gives the defaults and is kept too", (16, 1, True, 13, 1, True, ("app_settings.json",)))
def _():
    out = []
    for tag, text in (("set-new", json.dumps({"kind": "app_settings", "format": 1, "app": LATER, "wings": 1,
                                              "values": {"font_size": 16, "language": "klingon"}})),
                      ("set-broken", "{ not json")):
        folder = os.path.join(TMP, tag)
        os.makedirs(os.path.join(folder, "settings"))
        path = os.path.join(folder, "settings", st.FILE)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        notes = upkeep.newer_files(os.path.join(folder, "settings"))
        broken = upkeep.broken_files(os.path.join(folder, "settings"))      # package 90: told at the start
        s = Session(os.path.join(folder, "characters"), os.path.join(folder, "settings"))
        size = s.setting("font_size")
        assert s.settings("settings_set", key="font_size", value=14).ok
        assert s.settings("settings_set", key="font_size", value=15).ok
        kept = glob.glob(path + ".newer-*")
        out += [size, len(kept), raw(kept[0]).decode("utf-8") == text]
    return tuple(out) + (notes or broken,)


@S.case("newer-catalog", "package 80 0b.3: a newer own catalog is read, copied aside before a write; a broken one gives "
        "an empty layer and is kept", (["Rope"], ["Lamp", "Rope"], 1, [], 1))
def _():
    folder = os.path.join(TMP, "cat")
    os.makedirs(os.path.join(folder, "catalogs"))
    path = os.path.join(folder, "catalogs", "items.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"kind": "items", "format": 2, "app": LATER, "wings": 1,
                   "entries": [{"id": "rope", "name": "Rope", "glow": "blue"}]}, f)
    s = Session(os.path.join(folder, "characters"), folder)
    first = [e["name"] for e in s.catalog("items").user.entries]
    assert s.catalog_command("items", "catalog_add_entry", fields={"name": "Lamp"}).ok
    then = sorted(e["name"] for e in s.catalog("items").user.entries)
    kept = len(glob.glob(path + ".newer-*"))
    bad = os.path.join(folder, "catalogs", "statuses.json")
    with open(bad, "w", encoding="utf-8") as f:
        f.write("[")
    empty = [e["name"] for e in s.catalog("statuses").user.entries]
    assert s.catalog_command("statuses", "catalog_add_entry", fields={"name": "Glow", "effects": []}).ok
    return first, then, kept, empty, len(glob.glob(bad + ".newer-*"))


@S.case("newer-code", "package 80 0b.3: a code of a later format says to update the program", True)
def _():
    try:
        cs.import_code("WFC2:AAAA")
    except cs.CatalogError as e:
        return "newer" in str(e)
    return False


# ---------------------------------------------------------------- 4 the one place of the steps
@S.case("upgrade-steps", "package 80 0b.4: a made-up step of upgrades.STEPS opens a file of an older format (character, "
        "settings, catalog, code); the file on the disk changes only with a save", (7, True, 14, "Rope", 2))
def _():
    def character(data):
        data["character"]["level"] = data["character"].pop("lvl")
        return data

    def settings(data):
        data["values"] = {"font_size": data.pop("size")}
        return data

    def catalog(data):
        data["entries"] = data.pop("rows")
        return data

    def code(data):
        data["entry"] = data.pop("thing")
        return data

    steps = {"character": character, "settings": settings, "catalog": catalog, "code": code}
    for kind, fn in steps.items():
        upgrades.STEPS[kind][0] = fn
    try:
        path = os.path.join(TMP, "old.json")
        data = json.loads(cio.dumps(Character()))
        data["version"], data["character"]["lvl"] = 0, 7
        data["character"].pop("level")
        data.pop("app")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f)
        before = raw(path)
        level = cio.load(path).level
        same = raw(path) == before
        size = st.get(st.loads(json.dumps({"kind": "app_settings", "format": 0, "size": 14})), "font_size")
        rope = cs.loads(json.dumps({"kind": "items", "format": 0, "rows": [{"id": "rope", "name": "Rope"}]}))
        upgraded = upgrades.run("code", {"format": 0, "kind": "items", "thing": {}})
        return level, same, size, rope.entries[0]["name"], 2 if upgraded == {"format": 1, "kind": "items", "entry": {}} else 0
    finally:
        for kind in steps:
            del upgrades.STEPS[kind][0]


# ---------------------------------------------------------------- 5 before the first start of another version
def data_folder(tag):
    base = os.path.join(TMP, tag)
    os.makedirs(os.path.join(base, "characters"))
    os.makedirs(os.path.join(base, "settings", "catalogs"))
    return base


def backups(base):
    return sorted(os.path.basename(p) for p in glob.glob(os.path.join(base, "backup-before-*")))


@S.case("backup-before", "package 80 0b.5: an empty folder = no copy; data of another version = a copy of characters, "
        "catalogs and settings; the same version = nothing; the last 3 stay", (
        [], ["backup-before-2030.01.02"], (True, True, False), [],
        ["backup-before-2030.01.03", "backup-before-2030.01.04", "backup-before-2030.01.05"]))
def _():
    parts = ("characters", "settings")
    base = data_folder("backup")
    upkeep.before_start(base, parts, "2030.01.01")
    empty = backups(base)
    for rel in (("characters", "hero.json"), ("settings", "app_settings.json"), ("settings", "catalogs", "items.json"),
                ("settings", "wipefinder.lock")):
        with open(os.path.join(base, *rel), "w") as f:
            f.write("x")
    upkeep.before_start(base, parts, "2030.01.02")
    first = backups(base)
    copy = os.path.join(base, first[0])
    held = tuple(os.path.exists(os.path.join(copy, *rel)) for rel in (
        ("characters", "hero.json"), ("settings", "catalogs", "items.json"), ("settings", "wipefinder.lock")))
    again = upkeep.before_start(base, parts, "2030.01.02")
    for n, day in enumerate((3, 4, 5)):
        made = upkeep.before_start(base, parts, "2030.01.%02d" % day)
        os.utime(made, (2000000000 + n, 2000000000 + n))
    return empty, first, held, [] if not again else [again], backups(base)


# ---------------------------------------------------------------- 6 catalog ids
@S.case("moved-id", "package 80 0b.6: a renamed id in meta \"moved\" finds the new entry; a ring of names ends", (
        "New", None))
def _():
    cat = cs.loads(json.dumps({"kind": "items", "format": 1, "retired": ["old"],
                               "meta": {"moved": {"old": "new", "a": "b", "b": "a"}},
                               "entries": [{"id": "new", "name": "New"}]}))
    return cat.find("old")["name"], cat.find("a")


@S.case("entry-removed", "package 80 0b.6: every entry a character has is gone from the shipped catalogs: the sheet "
        "opens, every view is computed and the numbers stay", (True, True, True))
def _():
    folder = work("removed")
    real = cs.load_shipped

    def empty(kind):
        cat = real(kind)
        return None if cat is None else replace(cat, entries=(), retired=tuple(cat.ids()) + cat.retired)

    out = []
    cs.load_shipped = empty
    try:
        for name in ("rich", "klementin"):
            s = opened(folder, name)
            for view in views.VIEWS:
                s.view(view)
            got = json.loads(json.dumps(compat_samples.numbers(s)))
            out.append(got == expected()["characters"][name])
    finally:
        cs.load_shipped = real
    return tuple(out) + (True,)


if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
