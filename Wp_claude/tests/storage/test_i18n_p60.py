"""Package 60 (the Russian interface): P3 every refusal / warning has a Russian text with its numbers; P5 enforcement:
ru.json and en.json have the same keys, Russian texts hold no stray Latin words, and wp/ui / wp/app pass no new
hard-coded English text to the window (an allowlist entry names its reason). The spell catalog is NOT translated
(owner decision 2026-12-10): no spell text is checked here.
Run: python Wp_claude/tests/storage/test_i18n_p60.py"""
import ast
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import ROOT, Suite  # noqa: E402

from wp.commands import CommandError  # noqa: E402
from wp.i18n import i18n, keys, names  # noqa: E402

S = Suite("test_i18n_p60")
PH = re.compile(r"\{[^{}]*\}")
LATIN = re.compile(r"[A-Za-z][A-Za-z0-9_.]*")
# Latin words a Russian text may hold, with the reason
ALLOWED_LATIN = {"PDF": "the name of a file format (package 95.8)",
    
    "CMB": "the default set of the abbreviations (package 94B)", "CMD": "the default set of the abbreviations (package 94B)",
   
    "opera.exe": "a browser file", "chrome.exe": "a browser file", "msedge.exe": "a browser file", "firefox.exe": "a browser file",
    "GX": "the browser Opera GX (package 87A)",
    "L": "the weight unit of RULES (gear.md)", "N": "a number in a formula text", "X": "a number in a formula text",
    "d": "dice (d{die})", "d4": "dice", "d6": "dice", "d8": "dice", "d12": "dice", "d20": "dice", "d100": "dice",
    "x": "a skill family mark", "x2": "crit multiplier", "x3": "crit multiplier",
    "I": "roman number of a skill tier", "II": "roman number", "III": "roman number",
    "A": "a package part id", "A3": "a package part id", "B1": "a package part id", "F": "a package part id",
    "Discord": "the name of a chat program (package 78)",
    "Claude": "a product name (About, package 78)", "Python": "a product name", "GPL": "a license name", "LGPL": "a license name",
    "Alt": "a key name", "Esc": "a key name", "AltGr": "a key name", "bp_full": "a condition word", "hp_full": "a condition word", "in_combat": "a condition word", "moved_ge": "a condition word (package 87A)", "wears_le": "a condition word (package 87A2)", "light": "a condition word (package 87A2)", "medium": "a condition word (package 87A2)", "heavy": "a condition word (package 87A2)", "still": "a condition word (package 87A)", "can_be_flanked": "a condition word",
    "manual": "a condition word", "pain_ge": "a condition word", "pressure_eq": "a condition word", "pressure_ge": "a condition word",
    "pressure_le": "a condition word", "rage": "a condition word", "status_tag": "a condition word",
    "Ctrl": "a key name", "Enter": "a key name", "Shift": "a key name", "W": "a key name", "Z": "a key name", "Y": "a key name", "RRGGBB": "the colour format",
    "json": "the file type", "WipeFinder": "the program name", "English": "the name of the language in itself",
    "Pathfinder": "the source game name", "SRD": "the psionics source", "OGL": "the psionics licence",
    "Me": "the feat name Me Liquescit (a Latin name)", "Liquescit": "the feat name Me Liquescit",
    "Base": "a quote of gear.md", "level": "a formula word the player types", "int_mod": "a formula word (package 89A)", "bab": "a formula word (package 89A)", "professionalism": "a formula word (package 89A)", "own": "a formula word (package 89A)", "str_mod": "a formula word (package 89A)", "lvl": "a formula word",
    "max": "a formula function", "auto": "a stored value the player types", "hand": "a stored value the player types",
    "extra": "a stored field name", "pool": "the effect target pool:<id>", "id": "the effect target pool:<id>",
    "actions_max": "an effect target", "cost_actions": "a field name", "pouch_capacity": "an effect target",
    "ac_zones.md": "a RULES file", "combat.md": "a RULES file", "defense.md": "a RULES file", "gear.md": "a RULES file",
    "spells.md": "a RULES file",
    "Roll20": "the name of the service (package 86)", "r": "the chat command /r of Roll20 (package 86)",
    "Chrome": "a browser name", "Edge": "a browser name", "Firefox": "a browser name", "Opera": "a browser name",
    "stance": "a condition word (stance:<feat>)", "feat": "a condition word (stance:<feat>)",
    "IT": "the skill name Znanie (IT): a skill is found by its name on saved characters, kept as in the catalog",
}
Q_ID = re.compile(r"^Q\d+$")


def _file(lang):
    import io
    import json
    with io.open(i18n.path_of(lang), encoding="utf-8") as f:
        return {k: v for k, v in json.load(f).items() if not k.startswith("_")}


RU, EN = _file("ru"), _file("en")


def latin_words(text):
    words = (w.rstrip(".") for w in LATIN.findall(PH.sub("", text)))     # a full stop is no part of a word
    return sorted({w for w in words if w not in ALLOWED_LATIN and not Q_ID.match(w)})


# ---------------------------------------------------------------- P3 reasons
def _reasons_without_ru():
    return sorted(r for r in keys.reason_ids() if not RU.get("reason." + r))


def _warnings_without_ru():
    return sorted(w for w in keys.warning_ids() if not RU.get("warning." + w))


def _placeholder_mismatch():
    def numbers(text):                              # a mark of a word ({~balance.gen}) is no number (package 86 N)
        return sorted({x for x in PH.findall(text) if not x.startswith("{~")})
    return sorted(k for k in set(RU) & set(EN) if numbers(RU[k]) != numbers(EN[k]))


def _reason_latin():
    return sorted("%s: %s" % (r, latin_words(RU["reason." + r])) for r in keys.reason_ids()
                  if RU.get("reason." + r) and latin_words(RU["reason." + r]))


S.case("r-all-reasons-ru", "P3: every refusal code of the code has a Russian text", [])(_reasons_without_ru)
S.case("r-all-warnings-ru", "P3: every warning code has a Russian text", [])(_warnings_without_ru)
S.case("r-placeholders", "P3: a Russian text keeps every number of the English one ({values[i]} ...)", [])(
    _placeholder_mismatch)
S.case("r-no-latin", "P3: no refusal text shows English words or raw codes", [])(_reason_latin)


def _shown(reason, values):
    return i18n.text_for(CommandError("x", reason, values=values), "ru")


# "Ne hvataet: Mana - nuzhno 5, est 3"
MANA_5_3 = ("\u041d\u0435 \u0445\u0432\u0430\u0442\u0430\u0435\u0442: \u041c\u0430\u043d\u0430 \u2014 "
            "\u043d\u0443\u0436\u043d\u043e 5, \u0435\u0441\u0442\u044c 3")
S.case("r-id-shown-by-name", "P3: an id among the values is shown by its name (mana -> Mana), the numbers stay",
       MANA_5_3)(lambda: _shown("not_enough_need_have", ("mana", 5, 3)))
# "Slot <<Golova>> zanyat: hat"
S.case("r-slot-name", "P3: a doll slot id -> the owner slot name (head -> Golova)",
       "\u0421\u043b\u043e\u0442 \u00ab\u0413\u043e\u043b\u043e\u0432\u0430\u00bb \u0437\u0430\u043d\u044f\u0442: hat")(
    lambda: _shown("slot_occupied", ("head", "hat")))
S.case("r-list-shown", "P3: a list of ids is shown as names joined by commas (str, dex -> Sila, Lovkost)",
       "\u0421\u0438\u043b\u0430, \u041b\u043e\u0432\u043a\u043e\u0441\u0442\u044c")(
    lambda: i18n.shown(("str", "dex"), "ru"))
S.case("r-plain-text-kept", "P3: a value that is not a known id stays as it is (a player name)", "Rope of Klementin")(
    lambda: i18n.shown("Rope of Klementin", "ru"))


def _every_reason_formats():
    """Every reason text formats with sample values without leaving a {values[i]} behind."""
    bad = []
    for r in sorted(keys.reason_ids()):
        text = i18n.text_for(CommandError("x", r, values=tuple(range(1, 7)), circle=1), "ru")
        if "{values" in text or text.startswith("reason."):
            bad.append(r)
    return bad


S.case("r-every-reason-formats", "P3: every refusal text takes its numbers (no {values[i]} or key left)", [])(
    _every_reason_formats)


# ---------------------------------------------------------------- P5 both languages complete
S.case("k-ru-has-en", "P5: ru.json has every key of en.json", [])(lambda: sorted(k for k in EN if not RU.get(k)))
S.case("k-en-has-ru", "P5: en.json has every key of ru.json (the RU / EN switch stays complete)", [])(
    lambda: sorted(k for k in RU if not EN.get(k)))
S.case("k-required", "P5: every key the program needs is in both files", ([], []))(
    lambda: (sorted(k for k in keys.required() if not RU.get(k)), sorted(k for k in keys.required() if not EN.get(k))))
S.case("k-ru-no-latin", "P5: Russian texts hold no English words outside the allowlist", [])(
    lambda: sorted("%s: %s" % (k, latin_words(v)) for k, v in RU.items() if latin_words(v)))


# ---------------------------------------------------------------- P5 no hard-coded English text in the window
TR_CALLS = {"tr", "t", "plural", "_tr", "text_for", "raw", "shown"}
UI_CALLS = {"setText", "setToolTip", "setWindowTitle", "QLabel", "QPushButton", "QCheckBox", "QGroupBox", "addItem",
            "addAction", "setPlaceholderText", "setStatusTip", "addTab", "setHorizontalHeaderLabels", "QAction",
            "information", "warning", "critical", "question", "addMenu", "QRadioButton", "setTabText", "addRow",
            "QToolButton", "setTitle", "QTableWidgetItem", "QListWidgetItem", "setItemText", "insertItem", "addItems",
            "setSpecialValueText", "setSuffix", "setPrefix", "getText", "getItem", "getInt", "QMessageBox",
            "setLabelText", "setVerticalHeaderLabels", "setHeaderLabels", "showMessage", "setWhatsThis", "message",
            "say"}
ID_LIKE = re.compile(r"^[a-z0-9_.:%]*$")        # a key part, a field name, an id: not text for the player
WORD = re.compile(r"[A-Za-z]{2,}")
# file -> {literal: reason}: a Latin literal passed to the window on purpose
UI_ALLOWLIST = {}


def _name(call):
    f = call.func
    return f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)


def _ui_files():
    return sorted(p for p in glob.glob(os.path.join(ROOT, "wp", "ui", "*.py")) +
                  glob.glob(os.path.join(ROOT, "wp", "app", "*.py")))


def hard_coded():
    out = []
    for path in _ui_files():
        rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        tree = ast.parse(open(path, encoding="ascii").read())
        ok = UI_ALLOWLIST.get(rel, {})

        def walk(n, call):
            if isinstance(n, ast.Call) and _name(n) in TR_CALLS:
                return
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and WORD.search(n.value) \
                    and not ID_LIKE.match(n.value) and n.value not in ok:
                out.append("%s:%d %s(%r)" % (rel, n.lineno, call, n.value))
            for c in ast.iter_child_nodes(n):
                walk(c, call)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and _name(node) in UI_CALLS:
                for a in list(node.args) + [k.value for k in node.keywords]:
                    walk(a, _name(node))
    return out


def tr_keys_missing():
    """Every literal key given to tr() / i18n.t() in wp/ has a text in both languages (else the window shows the
    key id)."""
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, "wp", "**", "*.py"), recursive=True)):
        rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        for node in ast.walk(ast.parse(open(path, encoding="ascii").read())):
            if isinstance(node, ast.Call) and _name(node) in ("tr", "t", "_tr") and node.args \
                    and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                k = node.args[0].value
                if "." in k and " " not in k and not k.endswith(".") and (not RU.get(k) or not EN.get(k)):
                    out.append("%s:%d %s" % (rel, node.lineno, k))
    return out


S.case("h-no-hard-coded", "P5: no new hard-coded English text is passed to a window widget in wp/ui / wp/app", [])(
    hard_coded)
S.case("h-tr-keys", "P5: every literal text key of the code has a Russian and an English text", [])(tr_keys_missing)


def _caught():
    """The scan works: an English label passed to setText is found."""
    tree = ast.parse("w.setText('Save the file')\nw.setText(tr('x.y'))\nw.setText('name')")
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and _name(node) in UI_CALLS:
            for a in node.args:
                if isinstance(a, ast.Constant) and WORD.search(a.value) and not ID_LIKE.match(a.value):
                    found.append(a.value)
    return found


S.case("h-scan-works", "P5: the scan finds an English label and skips a key and an id", ["Save the file"])(_caught)

# ---------------------------------------------------------------- P4 shipped entries (NOT spells)
from wp.catalog import catalog_view as cvw  # noqa: E402
from wp.catalog import store as cs  # noqa: E402

CYR = re.compile("[\u0400-\u04ff]")


def _latin_named(kind):
    return sorted(e["id"] for e in cs.load_shipped(kind).entries if not CYR.search(str(e.get("name", ""))))


S.case("p4-russian-names", "P4 (GP65): armor and shields 23, items, doll slots, damage types, sample classes, the "
       "statuses have Russian names", {"armor_shields": [], "items": [], "doll_slots": [], "damage_types": [],
                                       "classes": [], "statuses": []})(
    lambda: {k: _latin_named(k) for k in ("armor_shields", "items", "doll_slots", "damage_types", "classes",
                                          "statuses")})
S.case("p4-english-kept", "P4: the English name stays in name_en and shows in EN (leather armor, rope, the hands slot)",
       ("Leather armor", "Leather armor", "Rope", "Hands"))(
    lambda: (cs.load_shipped("armor_shields").find("leather_armor")["name_en"],
             cvw.display_name(cs.load_shipped("armor_shields").find("leather_armor"), "en"),
             cvw.display_name(cs.load_shipped("items").find("rope"), "en"),
             cvw.display_name(cs.load_shipped("doll_slots").find("hands"), "en")))
# the 22 doll slots exactly as in the owner document (RULES/owner_docs/crafting_doll_items.txt)
OWNER_SLOTS = ("\u0414\u0432\u0435 \u0440\u0443\u043a\u0438", "\u0411\u0440\u043e\u043d\u044f", "\u041f\u043e\u044f\u0441",
               "\u0422\u0435\u043b\u043e", "\u0413\u0440\u0443\u0434\u044c", "\u0413\u043b\u0430\u0437\u0430",
               "\u0420\u0443\u043a\u0438 (\u043f\u0435\u0440\u0447\u0430\u0442\u043a\u0438)", "\u0413\u043e\u043b\u043e\u0432\u0430",
               "\u0428\u0435\u044f", "\u041f\u0430\u043b\u044c\u0446\u044b", "\u0421\u043f\u0438\u043d\u0430",
               "\u041f\u043b\u0435\u0447\u0438", "\u041d\u043e\u0433\u0438", "\u0421\u0442\u0443\u043f\u043d\u0438",
               "\u0420\u0430\u0437\u0433\u0440\u0443\u0437\u043a\u0430",
               "\u0411\u043e\u0435\u0432\u043e\u0439 \u0441\u043f\u0443\u0442\u043d\u0438\u043a",
               "\u041f\u0438\u0442\u043e\u043c\u0435\u0446", "\u041c\u043e\u0434\u0438\u0444\u0438\u043a\u0430\u0442\u043e\u0440",
               "\u0418\u043d\u0441\u0442\u0440\u0443\u043c\u0435\u043d\u0442\u044b \u0440\u0435\u043c\u0435\u0441\u043b\u0435\u043d\u043d\u044b\u0435",
               "\u0418\u043d\u0441\u0442\u0440\u0443\u043c\u0435\u043d\u0442\u044b \u043f\u043e\u0445\u043e\u0434\u043d\u044b\u0435",
               "\u041c\u0430\u0433\u0438\u0447\u0435\u0441\u043a\u0438\u0435 \u043a\u043e\u043c\u043f\u043e\u043d\u0435\u043d\u0442\u044b",
               "\u041f\u0440\u0435\u0434\u043c\u0435\u0442 \u043f\u043e\u043a\u043b\u043e\u043d\u0435\u043d\u0438\u044f")
S.case("p4-doll-slots-owner", "P4: the 22 doll slot names (catalog and slot.<id> texts) are the owner document words",
       (OWNER_SLOTS, OWNER_SLOTS))(
    lambda: (tuple(e["name"] for e in cs.load_shipped("doll_slots").entries),
             tuple(RU["slot." + e["id"]] for e in cs.load_shipped("doll_slots").entries)))
S.case("p4-spells-english", "owner 2026-12-10: the spell catalog stays English (a sample spell name has no Russian)",
       True)(lambda: any(not CYR.search(str(e.get("name", ""))) for e in cs.load_shipped("spells").entries))

# P1 glossary (package 60 text): one term = one word everywhere; the old words are gone from ru.json
GLOSSARY = {"param.cmb": "CMB", "param.cmd": "CMD", "number.cmb": "CMB", "resource.hp": "\u0425\u041f", "resource.bp": "\u0411\u041f", "resource.ot": "\u041e\u0422", "resource.pain": "\u0411\u043e\u043b\u044c", "resource.balance": "\u0411\u0430\u043b\u0430\u043d\u0441", "resource.comfort": "\u041a\u043e\u043c\u0444\u043e\u0440\u0442", "param.fort": "\u0421\u0442\u043e\u0439\u043a\u043e\u0441\u0442\u044c", "param.ref": "\u0420\u0435\u0444\u043b\u0435\u043a\u0441", "param.will": "\u0412\u043e\u043b\u044f", "gear.place.bag": "\u0412\u0435\u0449\u043c\u0435\u0448\u043e\u043a"}
OLD_WORDS = ("\u0411\u041c\u041d", "\u041a\u041c\u0411", "\u0417\u041c\u041d", "\u0417\u0411\u041c", "\u0411\u041c\u0410", "\u0421\u0443\u043c\u043a\u0430", "\u041a\u043b\u0430\u0441\u0441 \u0431\u0440\u043e\u043d\u0438", "\u043a\u043e\u0441\u0442\u044c \u0445\u0438\u0442\u043e\u0432")
S.case("g-glossary", "P1: the glossary words of the package text (BBM, BZM, KhP, BP, OT, Bol, Balans, Komfort, saves, Veshmeshok)", GLOSSARY)(lambda: {k: names.fill(RU.get(k), "ru") for k in GLOSSARY})
S.case("g-old-words", "P1: no ru text keeps an old word (BMN, KMB, ZMN, ZBM, BMA, Sumka, Klass broni, kost hitov)", [])(
    lambda: sorted(k for k, v in RU.items() for w in OLD_WORDS if w in v and k not in ("ns.things.tab.inventory", "ns.things.section.inventory")))   # package 95.3: "Sumka 23/109" is the word of the drawing

if __name__ == "__main__":
    sys.exit(S.run())
