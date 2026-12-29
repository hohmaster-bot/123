"""Package 46 P2-P4: the catalog search by name, the filters of each type tab (data), the module field.
Owner: P2 "a search box ... filters by name: case-insensitive substring, Russian and English names, live as you type.
It works TOGETHER with every other filter"; P3 "each catalog type is a TAB ... Each tab shows only ITS filters: races:
race, module; class abilities: class, level range from-to (from class_level / min_level); classes: module; feats ...:
module; spells: keep circle and class. Filters per tab are data"; P4 "an optional MODULE field on every catalog entry
and pack, with the values Classic, Godbound, Ranniag ... an entry WITHOUT a module is NOT found by the module filter
('All modules' still shows it)"; "Fill the module of the shipped race entries and packs from their pack files. Leave
the classes and class abilities without a module".
Hand counts from the shipped data (package 46 P1 cut: 134 class abilities): the level of a class ability for the
range = the larger of its class level and its minimum level: Koldun 3 base (1) + Prjamoj kontakt (2) + Vostochnyj
koldun 4 lines (1) + 1 line (4) + 18 approach abilities (1); Volshebnik 2 (1) + 20 bond items + 12 bond creatures +
26 school entries (1) + the professionalism 4 (0); Otstupnik 2 (1) + 37 secrets (1) + 4 secrets with minimum level 6.
Levels 1-3: (3 + 1 + 4 + 18) + (2 + 20 + 12 + 26) + (2 + 37) = 26 + 60 + 39 = 125; 4-6: 1 + 4 = 5; from 6: 4;
Koldun level 1-1: 3 + 4 + 18 = 25. Race abilities: Godbound 27, Ranniag 109; All + Ranniag: 109 abilities + 9 race
packs + 1 training = 119.
Run: python Wp_claude/tests/model/test_pkg46b.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import forms  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import catalog_filters as cf  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_pkg46b")
TMP = tempfile.mkdtemp(prefix="wp_p46b_")
TAUMA = "\u0442\u0430\u0443\u043c\u0430\u0442\u0443\u0440\u0433"       # a part of the Russian name, lower case
TAUMA_UP = TAUMA.upper()


def session(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Hero", Character(training=2000))
    return s


SES = session("main")


def n(kind="", text="", **fields):
    return len(ui_data.catalog_index(SES, "", kind, text=text, fields=fields)["rows"])


def _search():
    return (n("class_abilities", TAUMA), n("class_abilities", TAUMA_UP), n("packs", "thaum"), n("packs", TAUMA),
            n("", "THAUMATURGY"))


# owner P2: case-insensitive part of the Russian or the English name: 'Shchit' / 'Bar'er taumaturgii' (2); upper case
# the same; the pack 'Taumaturgija' (name_en Thaumaturgy) by its English and its Russian name (1); All tab 2 (the pack
# + the classic spell Collaborative Thaumaturgy, package 53)
S.case("search", "search 'taumaturg' 2 class abilities (upper case too), the pack by 'thaum' and by its Russian name, "
       "All + 'THAUMATURGY' 2 (package 53: + a classic spell)", (2, 2, 1, 1, 2))(_search)


def _together():
    return (n("class_abilities", TAUMA, **{"class": "koldun"}), n("class_abilities", TAUMA, **{"class": "volshebnik"}),
            n("class_abilities", TAUMA, level=("2", "6")), n("class_abilities", TAUMA, level=("1", "1")))


# owner P2: "It works TOGETHER with every other filter": + class Koldun 2; + Volshebnik 0; + level 2-6 0; + level 1-1 2
S.case("together", "search + class Koldun 2, + Volshebnik 0, + level 2-6 0, + level 1-1 2", (2, 0, 0, 2))(_together)


def _decl():
    return {k: [(f["field"], f["type"]) for f in cf.of(k)]
            for k in ("race_abilities", "class_abilities", "classes", "feats", "weapons", "weapon_groups", "spells")}


# owner P3: races: race, module; class abilities: class, level range; classes / feats / weapons / weapon groups (and
# any other kind): module; spells: circle and class
S.case("tab-filters", "the filters of each tab from the data file",
       {"race_abilities": [("race", "choice"), ("module", "choice")],
        "class_abilities": [("class", "choice"), ("level", "range")], "classes": [("module", "choice")],
        "feats": [("module", "choice")], "weapons": [("shop", "choice"), ("organisation", "choice"), ("module", "choice")],
        "weapon_groups": [("module", "choice")],
        "spells": [("circle", "choice"), ("classes", "choice"), ("module", "choice")]})(_decl)


def _range():
    vals = ui_data.catalog_index(SES, "", "class_abilities")["field_values"]["level"]
    return (vals, n("class_abilities", level=("1", "3")), n("class_abilities", level=("4", "6")),
            n("class_abilities", level=("6", None)), n("class_abilities", level=("1", "1"), **{"class": "koldun"}),
            n("class_abilities"))


# owner P3: "level range from-to (e.g. 1-3, from class_level / min_level)": the values found 0 1 2 4 6; 1-3 -> 125,
# 4-6 -> 5, from 6 -> 4, Koldun 1-1 -> 25; no range -> all 134
S.case("level-range", "class abilities level range: values 0 1 2 4 6; 1-3 125; 4-6 5; from 6 4; Koldun 1-1 25; all 134; package 89B: the Mekhanik + 111 (99 of level 1-3)",
       (("0", "1", "2", "3", "4", "5", "6"), 244, 8, 4, 25, 275))(_range)


def _modules():
    return (cf.MODULES, n("race_abilities", module="godbound"), n("race_abilities", module="ranniag"),
            n("", module="ranniag"), n("classes"), n("classes", module="godbound"), n("class_abilities", module="classic"))


# owner P4: the module list Classic, Godbound, Ranniag (data); the race entries filled from their files (27, 109);
# All + Ranniag 119; the 6 classes have no module: All modules 6, Godbound 0 (an entry without a module is not found)
S.case("modules", "module list; race abilities Godbound 27, Ranniag 109; All + Ranniag 289 (package 85: + 103; package 93: + 62); no class carries a module (package 93)",
       (("classic", "psionics", "godbound", "ranniag"), 27, 109, 289, 9, 0, 0))(_modules)


def _packs():
    vals = ui_data.catalog_index(SES, "", "packs")["field_values"]
    return vals, n("packs"), n("packs", module="ranniag"), n("packs", module="godbound"), n("packs", module="classic")


# owner P4: packs have the module field: the 12 race packs carry theirs (9 Ranniag, 3 Godbound); the 42 class packs
# have none (hidden by a module choice); all 54 (package 49: 12 professionalism packs, the old option pack gone)
S.case("packs-module", "the Ready packs tab: module filter; 54 packs + 7 of the Mekhanik (package 89B); Ranniag 9, Godbound 3 (package 93: the 20 packs of the three classes carry no module), Classic 0",
       ({"module": ("classic", "psionics", "godbound", "ranniag")}, 74, 9, 3, 0))(_packs)


def _user():
    s = session("user")
    r = s.catalog_command("feats", "catalog_add_entry", fields={"name": "Classic feat", "module": "classic"})
    k = len(ui_data.catalog_index(s, "", "feats", fields={"module": "classic"})["rows"])
    every = len(ui_data.catalog_index(s, "", "feats")["rows"])
    every_classic = len(ui_data.catalog_index(s, "", "", fields={"module": "classic"})["rows"])
    return r.ok, k, every, every_classic


# a user feat with the module Classic: found by Classic (1); All modules: the 5 shipped feats + 1 = 6; All tab + Classic
# 1 + the 2905 classic spells (package 53) = 2906; package 54: + the 9 classic metamagic feats: Classic feats 10,
# all feats 6 + 9 = 15, All + Classic 2915
S.case("user-classic", "a user feat of the module Classic: Classic 1 + 9 metamagic = 10; all feats 18 + the 150 of queue task 60 = 168 (it said 15) (package 83 A11: Gramotnost' is offered in Ranniag only); All tab + Classic 2915 (+ spells); package 56: + 9 classic statuses = 2924; package 57: + 5 OGL conditions + 2 hand-made spell statuses + 33 tool statuses = 2964; package 74: + 18 PF1e conditions = 2982; package 81: + Vulnerability = 2983; package 95R: + 7 statuses = 2990; queue task 40: + 319 statuses of spells - 13 of the tool that went into them = 3296 (the psionic powers are the module psionics)",
       (True, 10, 168, 3296))(_user)


def _form():
    f = {x.key: x for x in forms.fields(SES, "catalog:feats", "endurance")}
    t = [x.key for x in forms.fields(SES, "catalog:trainings", "")]
    return f["module"].choices, t.count("module")


# owner P4: "The edit forms get the module field": a chooser of "" (no module) + the module list; trainings keep their
# own (required) module line once
S.case("form", "the entry form has the module chooser ('', classic, godbound, ranniag); trainings: one module field",
       (("", "classic", "psionics", "godbound", "ranniag"), 1))(_form)

if __name__ == "__main__":
    sys.exit(S.run())
