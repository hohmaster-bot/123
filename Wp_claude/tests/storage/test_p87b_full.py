"""Package 87B B-0 a: an empty sample sees nothing. The full samples (samples_full/, written by tools/make_full_samples.py)
hold every stored field with a value that is not its default: open, save, open = nothing lost; a new stored field that is not
in them makes this suite fall (run the tool, look at the change, commit).
Run: python Wp_claude/tests/storage/test_p87b_full.py"""
import dataclasses
import io
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.catalog import schema as cat  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.settings import designs  # noqa: E402
from wp.settings import schema as sch  # noqa: E402
from wp.settings import store as st  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_p87b_full")
FULL = os.path.join(HERE, "..", "samples_full")
TMP = tempfile.mkdtemp(prefix="wp_full_")
SHUT = ("id", "app")                   # an id is no value of the player; the version of the writer changes


def read(name):
    with io.open(os.path.join(FULL, name), encoding="utf-8") as f:
        return json.load(f)


def without(data):
    return {k: v for k, v in data.items() if k != "app"}


def filled_fields(v, out):
    """{(class, field)} of every record of a character file whose value is not the default."""
    if isinstance(v, list):
        for x in v:
            filled_fields(x, out)
    elif isinstance(v, dict):
        cls = cio._TYPES.get(v.get("_t"))
        if cls is not None:
            for f in dataclasses.fields(cls):
                was = f.default if f.default is not dataclasses.MISSING else \
                    f.default_factory() if f.default_factory is not dataclasses.MISSING else None
                if f.name in v and v[f.name] != cio._encode(was):
                    out.add((cls.__name__, f.name))
        for x in v.values():
            filled_fields(x, out)
    return out


@S.case("character", "a character with everything: open, save, open = the same file", (True, True))
def _():
    data = read("character.json")
    path = os.path.join(TMP, "full.json")
    ch = cio.load(os.path.join(FULL, "character.json"))
    cio.save(ch, path)
    with io.open(path, encoding="utf-8") as f:
        again = json.load(f)
    return without(again) == without(data), cio.load(path) == ch


@S.case("character-new", "every field of every stored record is in the sample with a value of its own", [])
def _():
    have = filled_fields(read("character.json")["character"], set())
    return sorted("%s.%s" % (n, f.name) for n, c in cio._TYPES.items() for f in dataclasses.fields(c) if (n, f.name) not in have)


@S.case("settings", "the settings with everything: open, save, open; another character opened and the first again", (True, True))
def _():
    data = read("settings.json")
    folder = os.path.join(TMP, "settings")
    os.makedirs(folder)
    shutil.copy(os.path.join(FULL, "settings.json"), os.path.join(folder, st.FILE))
    app = st.save(st.load(folder))
    with io.open(app.path, encoding="utf-8") as f:
        one = without(json.load(f)) == without(data)
    names = ("hero", "other")
    back = designs.enter(designs.enter(st.load(folder), "other", names), "hero", names)
    return one, without(st.to_data(back)) == without(data)


@S.case("settings-new", "every setting, every field of both layouts and of their records is in the sample", [])
def _():
    data, out = read("settings.json"), []
    out += [k for k, s in sch.KEYS.items() if s["domain"] != "rules" and data["values"].get(k, s["default"]) == s["default"]]
    out += [f.name for f in dataclasses.fields(st.AppSettings) if f.name != "path" and not data.get(f.name)]
    prof = {m: data["profiles"][m][0] for m in st.MODES}
    rows = {"classic": prof["classic"], "lite": prof["lite"], "panel": prof["classic"]["panels"][0],
            "cell": prof["classic"]["cells"][0], "element": prof["lite"]["elements"][0],
            "doll_slot": prof["classic"]["doll"]["basic"][0], "quick_button": data["quick_buttons"][0],
            "image": data["images"][0]}
    out += [t for t in sch.FIELDS if t not in rows]
    for t, rec in rows.items():
        out += ["%s.%s" % (t, n) for n in sch.FIELDS[t] if rec.get(n) in (None, [], {}, "")]
    for m in st.MODES:
        shipped = st._plain(st._shipped_profiles()[m][0])
        out += ["%s.%s" % (m, n) for n in set(sch.FIELDS[m]) | set(shipped)
                if n != "id" and prof[m].get(n) == shipped.get(n)]
    return sorted(set(out))


@S.case("catalogs", "an own catalog of every kind with every field: open, save, open; the table allows every value", [])
def _():
    bad, folder = [], os.path.join(TMP, "catalogs")
    os.makedirs(folder)
    for kind in cat.KINDS:
        data = read("catalogs/%s.json" % kind)
        path = os.path.join(folder, kind + ".json")
        shutil.copy(os.path.join(FULL, "catalogs", kind + ".json"), path)
        cs.save(cs.load(path), path)
        with io.open(path, encoding="utf-8") as f:
            if without(json.load(f)) != without(data):
                bad.append((kind, "changed"))
        e = data["entries"][0]
        if cat.check(kind, e) is not None:
            bad.append((kind, cat.check(kind, e)))
        bad += [(kind, f["name"]) for f in cat.SCHEMAS[kind] if e.get(f["name"]) in (None, "", [], {}, 0, False)]
    return bad[:8]


if __name__ == "__main__":
    try:
        code = S.run()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
