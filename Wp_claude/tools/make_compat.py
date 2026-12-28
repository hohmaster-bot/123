"""Package 80 (ARCH/compat.md): the two things that keep the files of a released version readable.

  python Wp_claude/tools/make_compat.py --release              both, anew
  python Wp_claude/tools/make_compat.py --release --schema     only Wp_claude/tests/compat/schema_1.json
  python Wp_claude/tools/make_compat.py --release --samples    only Wp_claude/tests/compat/release_1/

--release is the explicit switch: the list and the samples are made anew ONLY on the day of a release (the test
core/test_p80_compat.py holds the code of later days to them). Without it an existing file is not replaced."""
import argparse
import inspect
import json
import os
import re
import shutil
import sys
import tempfile
import typing
from dataclasses import MISSING, fields, replace

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tests", "core"))
import wp_tmp  # noqa: E402,F401  one place for the temporary folders

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TESTS = os.path.join(ROOT, "Wp_claude", "tests")
FOLDER = os.path.join(TESTS, "compat")
SCHEMA = os.path.join(FOLDER, "schema_1.json")
SAMPLES = os.path.join(FOLDER, "release_1")
sys.path.insert(0, ROOT)


def type_name(t):
    """"Tuple[Item, ...]" whatever module a class lives in."""
    text = t.__name__ if isinstance(t, type) and not typing.get_args(t) else str(t)
    return re.sub(r"\b(?:\w+\.)+", "", text)


def _records():
    from wp.storage import character_io as cio
    out = {}
    for name, cls in cio._TYPES.items():
        hints = typing.get_type_hints(cls)
        out[name] = {f.name: {"type": type_name(hints[f.name]),
                              "default": f.default is not MISSING or f.default_factory is not MISSING}
                     for f in fields(cls)}
    return out


def _catalogs():
    from wp.catalog import schema as cat_schema
    from wp.catalog import store as cs
    ids, types = {}, {}
    for kind in cat_schema.KINDS:
        shipped = cs.load_shipped(kind)
        if shipped is not None:
            ids[kind] = sorted(shipped.ids())
    for kind in cat_schema.KINDS:
        types[kind] = {x["name"]: x["type"] for x in cat_schema.SCHEMAS[kind]}
    return ids, types


def _commands():
    from wp.commands import REGISTRY
    return {name: sorted(p for p in list(inspect.signature(fn).parameters)[1:]) for name, fn in sorted(REGISTRY.items())}


def schema():
    """Everything a file of the program can hold, read from the code."""
    from wp.app import creation as cr
    from wp.app import creation_drafts as dr
    from wp.app import quick_cells
    from wp.catalog import store as cs
    from wp.settings import keys, lite, radial_menus
    from wp.settings import schema as sch
    from wp.settings import store as st
    from wp.storage import character_io as cio
    ids, types = _catalogs()
    with open(os.path.join(ROOT, "wp", "app", "data", "quick_commands.json"), encoding="utf-8") as f:
        quick = [c["id"] for c in json.load(f)["commands"]]
    return {
        "records": _records(),
        "catalog_ids": ids,
        "catalog_fields": types,
        "settings_keys": {k: v["type"] for k, v in sorted(sch.KEYS.items())},
        "settings_file": sorted(st.TOP),
        "catalog_file": sorted(cs.TOP),
        "formats": {"character": cio.VERSION, "catalog": cs.FORMAT, "settings": st.FORMAT, "code": cs.CODE_PREFIX,
                    "draft": dr.VERSION},
        # package 82: a new file kind, the draft of a new character (<characters>/drafts/)
        "draft_fields": sorted(set(cr.new_draft(cr.data()["default_rules"])) | set(dr.ADDED)),
        "draft_step_fields": sorted(dr.STEP_FIELDS),
        "commands": _commands(),
        "quick_commands": sorted(quick),
        "quick_kinds": sorted(quick_cells.KINDS),
        "lite_panels": sorted(lite.KINDS),
        "radial_sources": sorted(radial_menus.SOURCES),
        "key_actions": sorted(keys.PLAIN + (keys.PAGE, keys.CELL, keys.MENU)),
    }


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--release", action="store_true", help="replace what is there (the day of a release only)")
    ap.add_argument("--schema", action="store_true")
    ap.add_argument("--samples", action="store_true")
    args = ap.parse_args(argv)
    both = not (args.schema or args.samples)
    if not args.release and (os.path.exists(SCHEMA) or os.path.exists(SAMPLES)):
        print("the frozen list is made anew only at a release: add --release")
        return 2
    if both or args.schema:
        write_json(SCHEMA, schema())
        print("written", os.path.relpath(SCHEMA, ROOT))
    if both or args.samples:
        import compat_samples
        compat_samples.make(SAMPLES)
        print("written", os.path.relpath(SAMPLES, ROOT))
    return 0


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    sys.exit(main())
