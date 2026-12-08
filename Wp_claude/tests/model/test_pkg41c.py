"""Package 41 P3 (owner decision 1): catalog entries edited in the catalog window through the generic form (D40):
Edit (every field but effects), New entry into a chosen user file, Duplicate, Delete (user entries only), Reset
(drops the override of a shipped entry), Export / Import of a whole user file (an id already present is renamed and
listed). Every change goes to the user layer files (D21, package 40 P5); the shipped files never change.
Run: python Wp_claude/tests/model/test_pkg41c.py"""
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import catalog_files as cf  # noqa: E402
from wp.app import forms  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_pkg41c")
TMP = tempfile.mkdtemp(prefix="wp_p41c_")
FEATS_DIR = os.path.join(cs.SHIPPED_DIR, "feats")     # package 54: the feats catalog is a folder of module files


def shipped_bytes():
    return b"".join(open(os.path.join(FEATS_DIR, n), "rb").read() for n in sorted(os.listdir(FEATS_DIR)))


SHIPPED = shipped_bytes()


def session(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Hero", Character())
    return s


def rows(s, label):
    return sorted(r.id for r in ui_data.catalog_index(s, label, "feats")["rows"])


def with_file_a(tag):
    s = session(tag)
    s.new_catalog_file("feats", "A")
    path = cf.file_of(s, "feats", "a")
    r = forms.apply(s, "catalog:feats", {"name": "Brave", "cost": "100"}, path=path)
    return s, path, r


def _new_in_a():
    s, path, r = with_file_a("new")
    with io.open(path, encoding="utf-8") as f:
        data = json.load(f)
    return r[0].ok, rows(s, "a"), [e["id"] for e in data["entries"]], data["source"]["name"]


S.case("new-in-file", "decision 1: a new feat in the user file A -> listed under the source A, written into that file",
       (True, ["brave"], ["brave"], "A"))(_new_in_a)


def _override():
    s = session("override")
    old = next(e["name"] for e, _l in cs.merged(s.catalog("feats")) if e["id"] == "toughness")
    forms.apply(s, "catalog:feats", {"name": "Tough skin", "cost": "250"}, "toughness")
    e, layer = next((e, l) for e, l in cs.merged(s.catalog("feats")) if e["id"] == "toughness")
    edited = (e["name"], e["cost"], layer)
    s.catalog_command("feats", "catalog_reset_entry", eid="toughness")
    e2, layer2 = next((e, l) for e, l in cs.merged(s.catalog("feats")) if e["id"] == "toughness")
    return edited, (e2["name"] == old, e2["cost"], layer2), shipped_bytes() == SHIPPED


S.case("override-reset", "decision 1: editing a shipped entry makes an override (Tough skin, 250); Reset -> the "
       "shipped entry back (cost 200); the shipped file never changes",
       (("Tough skin", 250, "override"), (True, 200, "shipped"), True))(_override)


def _dup_delete():
    s, path, _ = with_file_a("dup")
    d = s.catalog_command("feats", "catalog_duplicate_entry", eid="brave")
    new = d.info["id"]
    in_a = rows(s, "a")
    gone = s.catalog_command("feats", "catalog_remove_entry", eid=new, user_only=True)
    shipped = s.catalog_command("feats", "catalog_remove_entry", eid="toughness", user_only=True)
    return new, in_a, gone.ok, rows(s, "a"), shipped.reason


S.case("duplicate-delete", "decision 1: Duplicate stays in the file of its source (A: brave, brave_1); Delete removes "
       "the user copy; a shipped entry is not deleted (shipped_entry)",
       ("brave_1", ["brave", "brave_1"], True, ["brave"], "shipped_entry"))(_dup_delete)


def _round_trip():
    s, path, _ = with_file_a("trip")
    dest = os.path.join(TMP, "exported_a.json")
    ex = cf.export_file(s, "feats", "a", dest)
    t = session("trip_fresh")
    im = cf.import_file(t, dest)
    a = {e["id"]: dict(e) for e in cs.load(path).entries}
    b = {e["id"]: dict(e) for e in cs.load(im.info["file"]).entries}
    again = cf.import_file(s, dest)
    return ex.ok, im.ok, a == b, im.info["renamed"], again.info["renamed"], rows(s, "a")


S.case("export-import", "decision 1: export file A, import it into a fresh catalog -> the same entries; imported "
       "again where the ids exist -> renamed (brave -> brave_2: the program's id rule base_2, base_3 ...) and listed, "
       "nothing asked", (True, True, True, (), (("brave", "brave_2"),), ["brave", "brave_2"]))(_round_trip)


def _bad_field():
    s = session("bad")
    try:
        forms.apply(s, "catalog:feats", {"name": "X", "cost": "abc"})
        return "saved"
    except forms.FormError as e:
        return e.key, rows(s, "")[:0]


S.case("bad-field", "decision 2: a bad field of a catalog entry -> its message, nothing saved", ("form.bad_int", []))(
    _bad_field)


def _fields():
    s = session("fields")
    return sorted(f.key for f in forms.fields(s, "catalog:feats", "toughness") if f.key == "effects")


S.case("no-effects", "the effects of an entry stay in the effect editor (not a form field)", [])(_fields)

if __name__ == "__main__":
    sys.exit(S.run())
