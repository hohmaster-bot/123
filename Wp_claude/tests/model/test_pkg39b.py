"""Package 39 P2 (owner decisions 2, 3; D38): the source label of every catalog file and the two filters (source and
type) of the catalog index. Counts by hand from the shipped files (wp/catalog/data):
armor_shields 23, classes 3, damage_types 12, doll_slots 22, drive_types 10, feats 5, items 3, races 12 (package 40 P3: the race packs, kind packs; ranniag 9,
godbound 3), skills 45, spells 2, statuses 4, trainings 1 (ranniag), weapon_groups 2, weapons 10 = 154; package 39 P3
adds race_abilities 77 (ranniag 6 + 5 + 6 + 18 + 5 + 7 + 6 + 6 + 6 = 65, godbound 4 + 4 + 4 = 12): 231. Package 40 P2 adds the race base parts: Ranniag 5 + 4 + 5 + 5 + 5 + 5 + 5
+ 5 + 5 = 44 (White maiden has no HP part), Godbound 5 + 5 + 5 = 15: race abilities 109 + 27 = 136; all 290.
Package 44 P2 adds the sample item Strong (a base buff, owner decision 3): items 4, all 291. Package 45 (owner Q330): Strong
is not a catalog item: items 3, all 290.
Run: python Wp_claude/tests/model/test_pkg39b.py"""
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import session as sm  # noqa: E402
from wp.catalog import catalog_index as cix  # noqa: E402
from wp.catalog import schema  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.catalog.catalog_cmds import catalog_dispatch  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_pkg39b")
TMP = tempfile.mkdtemp(prefix="wp39b_")
HOME = "\u0414\u043e\u043c\u0430\u0448\u043d\u0438\u0435"            # a label name typed by a user


def layers(folder):
    return {k: cs.load_layers(k, folder) for k in schema.KINDS}


def count(folder, source="", kind=""):
    return len(cix.index(layers(folder), source, kind)["rows"])


def user_file(tag, kind, label, entries):
    folder = os.path.join(TMP, tag)
    os.makedirs(folder, exist_ok=True)
    data = {"kind": kind, "format": 1, "title": "mine", "counter": 0, "retired": [], "meta": {}, "source": label,
            "entries": entries}
    with io.open(os.path.join(folder, kind + ".json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    return folder


EMPTY = os.path.join(TMP, "empty")

S.case("sources", "decision 3 (package 85: the statuses of the shops name Ranniag before godbound appears): the source list is built from the files: core, classic (package 53), godbound, ranniag (no user file yet)",
       ["core", "classic", "psionics", "ranniag", "godbound"])(lambda: [lb.id for lb in cix.index(layers(EMPTY))["sources"]])
S.case("labels-names", "decision 2: the shipped labels carry their names (ru) and the English name",
       [("core", "\u0411\u0430\u0437\u043e\u0432\u044b\u0435", "Core"), ("classic", "Pathfinder 1e", "Pathfinder 1e"),
        ("psionics", "Psionics (SRD 3.5)", "Psionics (SRD 3.5)"), ("ranniag", "\u0420\u0430\u043d\u043d\u0438\u0430\u0433", "Ranniag"),
        ("godbound", "Godbound", "Godbound")])(
    lambda: [(lb.id, lb.name, lb.name_i18n["en"]) for lb in cix.index(layers(EMPTY))["sources"]])
S.case("all", "queue task 60: + 150 feats of the owner's tree = 4699; queue task 40: + 349 statuses of spells - 13 of the tool that went into them = 4549; package 95: + 19 creatures of the circle 1 summoning spells = 4213; package 95R: + 7 statuses = 4194; package 93: + 2 feats + 62 of the common shop of Ranniag = 4187; package 88: + 2 classes, 30 abilities, 13 packs = 4123; package 87D: + 10 groups + 34 weapons of Godbound = 4078; package 87C: + 12 templates + 15 armor and shields of Godbound = 4034; package 89B: + the class, 111 abilities and 7 packs of the Mekhanik = 4007; decision 3: All + All = every entry (290 + 3 classes + 134 class abilities + 42 class packs + 3 mechanics + 3 summon templates + 10 tower base buffs = 485 by hand, packages 45-49; package 52: + 1 qualification sample = 486; package 53: + 2905 classic spells = 3391; package 54: + 9 classic metamagic feats = 3400; package 55: - 1 qualification sample + 23 core purchase trainings + 1 feat Gramotnost' = 3423; package 56: + 1 core rage example + 9 classic statuses = 3433; package 57: + 287 psionic powers (module psionics) + 5 OGL conditions + 2 hand-made spell statuses + 33 tool statuses = 3760; package 74: + 18 PF1e conditions = 3779; package 84: + 5 organisations = 3784; package 85: + 22 weapons + 13 armors + 58 things + 3 weapon groups + 6 statuses + 1 organisation = 3887; package 87B: + the feat of the Koldun's materials = 3888; package 87C: 4007 + 12 templates + 15 armor of Godbound = 4034; package 87D: + 44 = 4078); All + packs (12 races + "
       "4 class levels + 26 class options + 12 professionalism packs, package 49) = 54", (4699, 4699, 74))(
    lambda: (count(EMPTY), cix.index(layers(EMPTY))["total"], count(EMPTY, kind="packs")))
S.case("ranniag-races", "decision 3: Ranniag + packs (races) = 9, Godbound + packs = 3, Ranniag + trainings = 1, Ranniag + All "
       "= 9 + 1 + 109 = 124, + the 103 of package 85 = 227, + 62 of package 93 = 289, core + feats = 5 + Gramotnost' (package 55) = 6 (7 with package 87B; 159 with the 150 of queue task 60), core + packs = 4 + 26 + 12 = 42 (the class levels, options, professionalism, packages 45, 46, 49)", (9, 23, 1, 289, 159, 42))(
    lambda: (count(EMPTY, "ranniag", "packs"), count(EMPTY, "godbound", "packs"), count(EMPTY, "ranniag", "trainings"),
             count(EMPTY, "ranniag"), count(EMPTY, "core", "feats"), count(EMPTY, "core", "packs")))
S.case("inherit", "decision 2: entries inherit the label of their file (Mordon -> ranniag, Toughness -> core)",
       ("ranniag", "core"))(
    lambda: (lambda ix: (next(r.source for r in ix["rows"] if r.id == "mordon"),
                         next(r.source for r in ix["rows"] if r.id == "toughness")))(cix.index(layers(EMPTY))))
S.case("no-warning", "the shipped files agree with their module tags: no warning", ())(
    lambda: cix.index(layers(EMPTY))["warnings"])


def _new_label():
    f = user_file("home", "items", {"id": "homebrew", "name": HOME}, [{"id": "climbing_kit", "name": "Climbing kit"}])
    ix = cix.index(layers(f))
    return [lb.id for lb in ix["sources"]], count(f, "homebrew", "items"), count(f, "", "items"), count(f)


# a temp user file with a new label: the label appears last; homebrew + items = 1; All + items = 13 + 1 = 14 (package 49: + the 10 tower base buffs); 485 + 1 = 486 (package 52: + the qualification sample = 487; package 53: + 2905 classic spells = 3392)
# (package 45, Q330: the sample Strong left the items catalog)
S.case("user-label", "decision 2: a user file with a new label -> it appears; its entry has it (1); All + items 14; 3401 (package 54: + 9 metamagic feats); package 55: 3423 + 1 = 3424; package 56: + 10 statuses = 3434; package 57: + 287 psionic powers (module psionics) + 5 OGL conditions + 2 hand-made spell statuses + 33 tool statuses = 3761; package 74: + 18 PF1e conditions = 3779; package 85: items 13 + 58 + 1 = 72, all 3888 (package 87B) + 1; package 87C: 4034 + 1; package 87D: 4078 + 1",
       (["core", "classic", "psionics", "ranniag", "godbound", "homebrew"], 1, 74, 4700))(_new_label)
S.case("race-abilities", "decisions 3, 4: Ranniag + race abilities = 65 + 44 = 109, Godbound + race abilities = 12 + 15 = 27 "
       "(by hand, package 40)", (109, 27))(lambda: (count(EMPTY, "ranniag", "race_abilities"), count(EMPTY, "godbound", "race_abilities")))


def _conflict():
    f = user_file("conflict", "items", {"id": "homebrew", "name": HOME},
                  [{"id": "staff", "name": "Staff", "module": "ranniag"}, {"id": "cup", "name": "Cup"}])
    ix = cix.index(layers(f))
    return ix["warnings"], count(f, "homebrew", "items")


S.case("conflict", "decision 2: an entry module tag that disagrees with its file label is a warning, the file loads",
       ((("items", "staff", "ranniag", "homebrew"),), 2))(_conflict)


def _override():
    folder = os.path.join(TMP, "over")
    r = catalog_dispatch(cs.load_layers("feats", folder), "catalog_edit_entry", eid="toughness", desc="x")
    cs.save(r.state.user)
    ix = cix.index(layers(folder), kind="feats")
    row = next(x for x in ix["rows"] if x.id == "toughness")
    return row.source, row.layer, [lb.id for lb in ix["sources"]]


# the override lives in the user file (label "user") but keeps the label of its shipped file
S.case("override", "an edited shipped entry (override in the user file) keeps the label of its shipped file; the "
       "user file adds its label user", ("core", "override", ["core", "classic", "psionics", "ranniag", "godbound", "user"]))(_override)


def _create():
    folder = os.path.join(TMP, "created")
    path = os.path.join(folder, "items.json")
    r = catalog_dispatch(None, "catalog_create", kind="items", path=path, title="t",
                         source="\u041c\u043e\u0439 \u043c\u0438\u0440")
    r = catalog_dispatch(r.state, "catalog_add_entry", fields={"name": "Lamp"})
    cs.save(r.state.user)
    again = cs.load(path)
    return r.info.get("id"), again.source["id"], [lb.id for lb in cix.index(layers(folder))["sources"]][-1]


S.case("create", "decision 2: a user-made file gets its label when it is created (the id made from the name)",
       ("lamp", "moy_mir", "moy_mir"))(_create)
S.case("create-default", "a file created without a label name nor a title has the label user", "user")(
    lambda: catalog_dispatch(None, "catalog_create", kind="items", path=os.path.join(TMP, "d", "items.json"))
    .state.user.source["id"])


def _view():
    s = sm.Session(os.path.join(TMP, "v", "characters"), os.path.join(TMP, "v", "settings"))
    s.new("Hero", Character())
    v = s.view("catalogs", source="ranniag", kind="packs")
    return len(v["rows"]), len(s.view("catalogs")["rows"]), v["kinds"] == schema.KINDS


S.case("view", "the view catalogs takes the two filters (Ranniag + packs 9; All 3400, packages 45-49 + the package 52 qualification sample + the package 53 classic spells + the package 54 metamagic feats; package 55: 3423; package 56: + 10 statuses = 3433; package 57: + 327 = 3760; package 74: + 18 PF1e conditions = 3779; package 84: + 5 = 3784; package 85: + 103 = 3887; package 87B: + the feat of the Koldun's materials = 3888; package 87C: 4007 + 12 templates + 15 armor of Godbound = 4034; package 87D: + 44 = 4078)", (9, 4699, True))(_view)
S.case("save-label", "a user file keeps its label on save (to_data writes the source field)", "homebrew")(
    lambda: cs.loads(cs.dumps(cs.load(os.path.join(user_file("keep", "items", {"id": "homebrew"}, []),
                                                   "items.json")))).source["id"])

if __name__ == "__main__":
    sys.exit(S.run())
