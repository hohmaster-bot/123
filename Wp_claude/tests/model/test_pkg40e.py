"""Package 40 P5 (owner decision 6; closes Q301): player catalog files. The user layer loads SEVERAL files per kind
(catalogs/<kind>.json and catalogs/<kind>__<name>.json), each with its own source label; every label appears in the
source filter; a new file is created with its label; an edited entry keeps its file; a file without a label is
"user" ("Svoi"). Counts by hand from the test files below (shipped feats: 5, label core).
Run: python Wp_claude/tests/model/test_pkg40e.py"""
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import session as sm  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_pkg40e")
TMP = tempfile.mkdtemp(prefix="wp_p40e_")


def feat(fid, name):
    return {"id": fid, "name": name, "sample": False, "cost": 100}


def write(folder, name, entries, source=None):
    data = {"kind": "feats", "format": 1, "title": name, "counter": 0, "retired": [], "meta": {}, "entries": entries}
    if source:
        data["source"] = source
    with io.open(os.path.join(folder, name), "w", encoding="utf-8") as f:
        json.dump(data, f)


def session(tag):
    user = os.path.join(TMP, tag, "settings")
    folder = os.path.join(user, "catalogs")
    os.makedirs(folder, exist_ok=True)
    write(folder, "feats__a.json", [feat("a_one", "A one"), feat("a_two", "A two")], {"id": "a", "name": "A"})
    write(folder, "feats__b.json", [feat("b_one", "B one")], {"id": "b", "name": "B"})
    write(folder, "feats__c.json", [feat("c_one", "C one")])
    s = sm.Session(os.path.join(TMP, tag, "characters"), user)
    s.new("Hero", Character())
    return s, folder


def count(s, label):
    return len(ui_data.catalog_index(s, label, "feats")["rows"])


def _labels():
    s, _ = session("labels")
    ids = [lb.id for lb in ui_data.catalog_index(s)["sources"]]
    return ("a" in ids, "b" in ids, "user" in ids), count(s, "a"), count(s, "b"), count(s, "user"), count(s, "")


# a: 2 entries, b: 1, the file without a label: 1 (label user); All feats: 5 shipped + 4 = 9
S.case("two-files", "decision 6: files A and B (and one without a label) are all loaded: labels in the filter; "
       "A 2 entries, B 1, user 1; All feats 21 + the 150 of queue task 60 = 171 (package 93: + 2; package 87B: + Eschew Materials; package 54: 5 core + 9 classic metamagic feats; package 83 A11: Gramotnost' is offered in Ranniag only, not to this classic hero)", ((True, True, True), 2, 1, 1, 171))(_labels)
S.case("no-label", "decision 6: a file without a label is 'user' = Svoi (ru)", "\u0421\u0432\u043e\u0438")(
    lambda: i18n.t("catalog_source.user", "ru"))


def _edit():
    s, folder = session("edit")
    r = s.catalog_command("feats", "catalog_edit_entry", eid="b_one", name="B one edited")
    with io.open(os.path.join(folder, "feats__b.json"), encoding="utf-8") as f:
        b = json.load(f)
    with io.open(os.path.join(folder, "feats__a.json"), encoding="utf-8") as f:
        a = json.load(f)
    s2 = sm.Session(os.path.join(TMP, "edit", "characters"), os.path.join(TMP, "edit", "settings"))
    return (r.ok, [e["name"] for e in b["entries"]], b["source"]["id"], len(a["entries"]),
            os.path.exists(os.path.join(folder, "feats.json")), count(s2, "b"))


S.case("edit-keeps-file", "decision 6: an entry edited stays in its file (B), with its label; the other files and "
       "the main file untouched", (True, ["B one edited"], "b", 2, False, 1))(_edit)


def _new_file():
    s, folder = session("new")
    r = s.new_catalog_file("items", "Vasya")
    again = s.new_catalog_file("items", "Vasya")
    ids = [lb.id for lb in ui_data.catalog_index(s)["sources"]]
    added = s.catalog_command("feats", "catalog_add_entry", fields={"name": "Main one", "cost": 50})
    main = os.path.exists(os.path.join(folder, "feats.json"))
    return r.ok, os.path.exists(os.path.join(folder, "items__vasya.json")), again.reason, "vasya" in ids, \
        added.ok, main, count(s, "a")


S.case("new-file", "decision 6: a new file asks its label (Vasya -> items__vasya.json, label in the filter); the same "
       "file again refused; a new entry goes to the main user file; A keeps its 2",
       (True, True, "catalog_exists", True, True, True, 2))(_new_file)

if __name__ == "__main__":
    sys.exit(S.run())
