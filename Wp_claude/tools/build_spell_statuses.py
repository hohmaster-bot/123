"""Package 57 Part 3 (owner: "write a program that does it, or find a ready solution"): the status blocks of the
catalog spells of circle 0-3, made from the OGL English text by keyword / pattern rules (no hand filling of 2900).

    python Wp_claude/tools/build_spell_statuses.py            (writes the catalog files and the review list)
    python Wp_claude/tools/build_spell_statuses.py --check    (counts only, writes nothing)

Reads  wp/catalog/data/spells/classic.json (the spell catalog built by build_spells.py) and
       Wp_claude/tools/spell_status_ru.json (the Russian words and names: this code is ASCII only).
Writes the field status_block of the spells (classic.json), the status catalog file
       wp/catalog/data/statuses/spells_auto.json (the effects of the generated blocks) and the review list
       Wp_claude/tools/spell_status_review.md (spell, circle, what was generated, what is uncertain).
Rules (RULES/catalog.md "Spell statuses by the tool"):
- kind: the save line says "harmless" (and the spell lasts) -> buff; else a named condition (dazed, blinded,
  entangled ...) or a penalty -> debuff; else a lasting "+N ... bonus" -> buff; else no block.
- rounds: the duration line -> a formula in rounds ("1 round/level" -> "level", "1 min./level" -> "10 * level",
  "1 hour/level" -> "600 * level"); dice, "see text", concentration, "until discharged" -> uncertain.
- escape DC: the saving throw line ("Will negates" -> "Volya, KS zaklinaniya" in Russian); harmless / none -> "".
- effects ONLY for "+N <type> bonus on|to <targets>" (or "-N penalty") whose every target is AC / a save / attack
  rolls / an ability score and whose sentence has no condition ("against", "per", "for every", "caster level" ...);
  a fixed "N temporary hit points" -> the one-time part. Anything else: the text only, NO effects.
- every generated row: made "auto", the text starts with the mark "[avto, proverit']"; a block with any row not
  made "auto" (the package 56 seeds, the hand-made Mage Armor / Shield / Color Spray) is never touched.
Re-running gives the same files (idempotent).
"""
import argparse
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPELLS = os.path.join(ROOT, "wp", "catalog", "data", "spells", "classic.json")
STATUSES = os.path.join(ROOT, "wp", "catalog", "data", "statuses", "spells_auto.json")
WORDS = os.path.join(ROOT, "Wp_claude", "tools", "spell_status_ru.json")
REVIEW = os.path.join(ROOT, "Wp_claude", "tools", "spell_status_review.md")
MAX_CIRCLE = 3
AUTO, HAND = "auto", "hand"
ENTRY_PREFIX = "spellauto_"

CONDITIONS = ("blinded", "confused", "cowering", "dazed", "dazzled", "deafened", "entangled", "exhausted", "fascinated",
              "fatigued", "frightened", "nauseated", "panicked", "paralyzed", "petrified", "shaken", "sickened",
              "staggered", "stunned", "unconscious", "asleep", "helpless", "prone", "slowed", "grappled")
COND_RE = re.compile(r"\b(%s)\b" % "|".join(CONDITIONS))
REMOVES = re.compile(r"\b(remov\w*|cure\w*|suppress\w*|immun\w*|ends?|dispel\w*|negat\w* the)\b")
BONUS_RE = re.compile(r"([+-]\d+)\s+(?:(\w+)\s+)?(bonus|penalty)\s+(?:on|to)\s+(.+?)(?=,?\s+and\s+(?:a|an)\s+[+-]\d|[.;:]|$)")
TEMP_RE = re.compile(r"\b(\d+) temporary hit points\b")
UNSURE = re.compile(r"\b(against|versus|vs\.?|per|for every|caster level|levels?|maximum|max|up to|additional|"
                    r"instead|when|while|if|unless|until|except|equal|half|double|increase|so long as|weapon|"
                    r"next|single|first time|choose|choice|its saving throw)\b")
# a text where the numbers depend on something said elsewhere: every number of it is uncertain
TEXT_UNSURE = re.compile(r"\b(these bonuses|both bonuses|this bonus appl\w*|bonuses apply|augment\w*|"
                         r"one of the following|choose one|you choose|choice of)\b")
MAX_NUMBERS = 3                         # more "+N bonus" phrases than this: a menu of options (Ceremony), not one effect
TYPES = {"armor", "shield", "deflection", "dodge", "enhancement", "insight", "luck", "morale", "natural", "profane",
         "resistance", "sacred", "competence", "circumstance", "alchemical", "inherent", "size"}
ABILITIES = {"strength": "str", "dexterity": "dex", "constitution": "con", "intelligence": "int", "wisdom": "wis",
             "charisma": "cha"}
SAVES = {"fortitude": "save:fort", "reflex": "save:ref", "will": "save:will"}
UNITS = (("round", 1), ("min", 10), ("hour", 600), ("day", 14400))   # rounds per unit (1 round = 6 seconds)


def load(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


def dump(path, data):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


# ------------------------------------------------------------------ pieces
def target_of(phrase):
    """A sheet target of one target phrase, or None (not a number the sheet has, or not sure)."""
    p = re.sub(r"^(?:your|its|his or her|the subject's|the target's|all|on|to)\s+", "", phrase.strip().lower())
    p = re.sub(r"\s+", " ", p).strip(" ,")
    if p in ("ac", "armor class"):
        return "ac"
    if p in ("attack rolls", "attack roll", "attacks"):
        return "attack"
    if p in ("saving throws", "saves"):
        return "save"
    if p in ("skill checks", "skills"):
        return "skill"
    m = re.match(r"^(fortitude|reflex|will) (?:saves|saving throws|save)$", p)
    if m:
        return SAVES[m.group(1)]
    m = re.match(r"^(strength|dexterity|constitution|intelligence|wisdom|charisma)(?: score)?$", p)
    if m:
        return "stat:" + ABILITIES[m.group(1)]
    return None


def split_targets(phrase):
    phrase = re.split(r",\s*(?:adding|which|granting|giving|as)\b", phrase)[0]     # the explanation after the targets
    parts = re.split(r",\s*(?:and\s+)?|\s+and\s+(?:on\s+|to\s+)?", phrase)
    return [x for x in (s.strip() for s in parts) if x]


def sentence_of(text, pos):
    start = max(text.rfind(". ", 0, pos), text.rfind("; ", 0, pos)) + 1
    end = min([i for i in (text.find(". ", pos), text.find("; ", pos)) if i >= 0] or [len(text)])
    return text[start:end]


def effects_of(text):
    """(effects, one_shot, unsure notes, found any number): only unambiguous numbers to the sheet targets."""
    effects, unsure, found = [], [], False
    matches = list(BONUS_RE.finditer(text))
    whole = len(matches) > MAX_NUMBERS or TEXT_UNSURE.search(text.lower())
    for m in matches:
        found = True
        value, btype, word, phrase = int(m.group(1)), (m.group(2) or "").lower(), m.group(3), m.group(4)
        if word == "penalty" and value > 0:
            value = -value
        if btype in ("a", "an", "the"):
            btype = ""
        sent = sentence_of(text, m.start())
        names = split_targets(phrase)
        targets = [target_of(t) for t in names]
        if whole or (btype and btype not in TYPES) or UNSURE.search(sent.lower()) or not any(targets):
            unsure.append(m.group(0).strip())
            continue
        left = [n for n, t in zip(names, targets) if t is None]
        if left:                        # the targets the sheet has get the number; the rest stays text (review list)
            unsure.append("not set: %s %s" % (m.group(1), ", ".join(left)))
        for t in (x for x in targets if x):
            e = {"target": t, "value": value}
            if btype:
                e["btype"] = btype
            if e not in effects:
                effects.append(e)
    one_shot = []
    for m in TEMP_RE.finditer(text):
        found = True
        sent = sentence_of(text, m.start()).lower()
        if UNSURE.search(sent) or re.search(r"\d+d\d+", sent):
            unsure.append(m.group(0))
        elif not one_shot:
            one_shot.append({"resource": "temp_hp", "amount": int(m.group(1))})
    return effects, one_shot, unsure, found


def rounds_of(duration):
    """(formula or "", unsure note or ""): the duration line in rounds; level = the caster level (Q403)."""
    d = re.sub(r"\s*\((?:d|see text|see below)\)", "", (duration or "").lower()).strip()
    if not d or d.startswith(("instantaneous", "permanent")):
        return "", ("" if d.startswith("instantaneous") or not d else "permanent")
    note = ""
    if ";" in d or "see text" in d or "until discharged" in d or "concentration" in d or "+" in d:
        note = d
    d = re.sub(r"^concentration,\s*up to\s*", "", d).split(";")[0].split(" or ")[0].strip()
    if re.search(r"\d+d\d+", d):
        return "", d
    m = re.match(r"^(\d+)\s*(round|min|minute|hour|day)s?\.?(?:\s*/\s*(?:(\d+)\s*)?levels?)?$", d)
    if not m:
        return "", d
    n, unit, per = int(m.group(1)), m.group(2), m.group(3)
    factor = n * dict(UNITS)["min" if unit.startswith("min") else unit]
    if "/" not in d:
        return str(factor), note
    if per:
        return "", d                    # "1 round / 3 levels": a division (not sure of the rounding)
    return ("level" if factor == 1 else "%d * level" % factor), note


def escape_of(save, words):
    s = (save or "").lower()
    if not s or "harmless" in s or s.startswith("none"):
        return ""
    for key, ru in words["saves"].items():
        if s.startswith(key):
            return "%s, %s" % (ru, words["spell_dc"])
    return ""


def kind_of(e, text, effects, found):
    save = (e.get("save") or "").lower()
    duration = (e.get("duration") or "").lower()
    lasting = not duration.startswith("instantaneous")
    conds = sorted(set(COND_RE.findall(text)))
    penalty = any(x.get("value", 0) < 0 for x in effects) or " penalty " in text
    if "harmless" in save and lasting:
        return "buff", conds
    if conds and not REMOVES.search(text):
        return "debuff", conds
    if penalty and lasting and save and not save.startswith("none"):
        return "debuff", conds
    if found and lasting and any(x.get("value", 0) > 0 for x in effects):
        return "buff", conds
    return "", conds


# ------------------------------------------------------------------ one spell
# the conditions a generated block may start: the seed of packages 56 and 57. Those of package 74 are not linked by the tool (Q512)
LINKED = ("flanked", "haste", "entangled", "fatigued", "frightened", "dazed", "invisible", "slowed", "nauseated", "shaken",
          "sickened", "dazzled", "blinded", "stunned", "mage_armor", "shield_spell")


def conditions():
    """{english condition name: status catalog id} of the shipped OGL condition seed (statuses/classic.json, LINKED)."""
    path = os.path.join(os.path.dirname(STATUSES), "classic.json")
    return {str(x.get("name_en", "")).lower(): x["id"] for x in load(path)["entries"]
            if x.get("name_en") and x["id"] in LINKED}


def generated(e, words, conds_map=None):
    """(status block row, status catalog entry or None, review line) of one spell, or None (no status)."""
    text = e.get("description") or ""
    low = text.lower()
    effects, one_shot, unsure, found = effects_of(text)
    kind, conds = kind_of(e, low, effects, found)
    if not kind:
        return None
    rounds, rnote = rounds_of(e.get("duration"))
    if kind == "debuff":
        one_shot = []                   # temp HP of a debuff text are not the target's
    name = words["names"].get(e["id"]) or words["names"].get(e["name"]) or "%s: %s" % (words["prefix_" + kind], e["name"])
    entry = None
    if effects or one_shot:
        entry = {"id": ENTRY_PREFIX + e["id"], "name": name, "name_en": e["name"], "module": "classic", "made": AUTO,
                 "kind": kind, "source_kind": "spell", "duration": "ticks", "effects": effects,
                 "text": words["entry_text"].format(spell=e["name"])}
        if one_shot:
            entry["one_shot"] = one_shot
    row = {"name": name, "kind": kind, "rounds": rounds, "escape_dc": escape_of(e.get("save"), words),
           "status": entry["id"] if entry else _condition(kind, conds, conds_map or {}), "made": AUTO, "text": "%s %s" % (words["mark"], text)}
    if not row["status"]:
        del row["status"]                # an empty reference is not stored (the form drops it)
    doubts = list(unsure)
    if rnote:
        doubts.append("duration: " + rnote)
    if kind == "debuff" and conds:
        doubts.append("conditions in the text: " + ", ".join(conds))
    if not entry and row.get("status"):
        doubts.append("effects of the condition status %s" % row["status"])
    elif not entry:
        doubts.append("text only (no unambiguous number)")
    line = (e["name"], e["circle"], kind, rounds or "-", row["escape_dc"] or "-",
            "; ".join("%s %+d%s" % (x["target"], x["value"], " " + x["btype"] if x.get("btype") else "")
                      for x in effects) + ("; temp HP %d" % one_shot[0]["amount"] if one_shot else ""), doubts)
    return row, entry, line


def _condition(kind, conds, conds_map):
    """A debuff that names exactly ONE condition of the OGL seed gets that condition status (its numbers)."""
    known = [c for c in conds if c in conds_map]
    return conds_map[known[0]] if kind == "debuff" and len(known) == 1 else ""


def is_hand(block):
    return bool(block) and any(r.get("made") != AUTO for r in block)


def build(spells, words, conds_map=None):
    """(new spell entries, status catalog entries, review lines, counts)."""
    out, statuses, lines = [], [], []
    counts = {"buff": 0, "debuff": 0, "kept": 0, "none": 0, "effects": 0}
    for e in spells:
        e = dict(e)
        if e.get("circle") is None or e["circle"] > MAX_CIRCLE:
            out.append(e)
            continue
        if is_hand(e.get("status_block")):
            counts["kept"] += 1
            out.append(e)
            continue
        g = generated(e, words, conds_map)
        e.pop("status_block", None)
        if g is None:
            counts["none"] += 1
        else:
            row, entry, line = g
            e["status_block"] = [row]
            counts[row["kind"]] += 1
            if entry:
                statuses.append(entry)
                counts["effects"] += 1
            lines.append(line)
        out.append(e)
    return out, statuses, lines, counts


def review_text(lines, counts):
    out = ["# Spell statuses made by the tool: review list (package 57)", "",
           "Made by `python Wp_claude/tools/build_spell_statuses.py` from the OGL English text (circles 0-%d). Every "
           "row is marked \"\u0430\u0432\u0442\u043e, \u043f\u0440\u043e\u0432\u0435\u0440\u0438\u0442\u044c\" in the catalog. Check the kind, the rounds and the effects; a row you "
           "fix by hand: set its field made to \"hand\" (the tool then never overwrites it)." % MAX_CIRCLE, "",
           "Counts: buff %(buff)d, debuff %(debuff)d, with effects %(effects)d, hand-made kept %(kept)d, "
           "no status %(none)d." % counts, "",
           "| spell | circle | kind | rounds | escape DC | effects | uncertain |", "|---|---|---|---|---|---|---|"]
    for name, circle, kind, rounds, esc, eff, doubts in sorted(lines, key=lambda x: (x[1], x[0])):
        out.append("| %s | %d | %s | %s | %s | %s | %s |" % (name, circle, kind, rounds, esc, eff or "-",
                                                              ("; ".join(doubts) or "-").replace("|", "/")))
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="counts only, nothing written")
    a = ap.parse_args(argv)
    data, words = load(SPELLS), load(WORDS)
    entries, statuses, lines, counts = build(data["entries"], words, conditions())
    print("circles 0-%d: buff %d, debuff %d, with effects %d, hand-made kept %d, no status %d" % (
        MAX_CIRCLE, counts["buff"], counts["debuff"], counts["effects"], counts["kept"], counts["none"]))
    if a.check:
        return 0
    dump(SPELLS, dict(data, entries=entries))
    dump(STATUSES, {"kind": "statuses", "format": 1, "counter": 0, "retired": [], "meta": {
        "made_by": "Wp_claude/tools/build_spell_statuses.py", "licence": "Open Game License 1.0a (Open Game Content)"},
        "title": "Statuses of spells, circles 0-%d (made by the tool, auto: check)" % MAX_CIRCLE,
        "source": {"id": "classic", "name": "Pathfinder 1e (OGL)", "name_i18n": {"en": "Pathfinder 1e (OGL)"}},
        "entries": statuses})
    with io.open(REVIEW, "w", encoding="utf-8", newline="\n") as f:
        f.write(review_text(lines, counts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
