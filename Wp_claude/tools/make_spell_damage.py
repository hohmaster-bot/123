"""Package 91: the damage of the shipped spells, read by hand from the descriptions (tools/spell_damage/part*.txt).

Run: python Wp_claude/tools/make_spell_damage.py [--check]      writes the field `damage` of wp/catalog/data/spells/*.json,
                                                                the old form into entry_changes.json and
                                                                Wp_claude/tests/data/spell_damage.json (id -> sentence)
A line: id = part ; part      or      id = !reason (there is no button because ...).
A part: [dice][+flat] [type] [what] [@case] [xTIMES]
  dice: 4d6 | 1d6/1^10 = 1d6 per level, at most 10d6 | 3d6+1d6/2 = 3d6 and 1d6 per 2 levels | {formula}d6
  flat: a formula; L = the level, L5 = min(level, 5), L/2^10 = min(level / 2, 10)
  what: heal, temp_hp, nonlethal, bleed, levels, a score (str ...); nothing = damage
  @too = thrown together with the part before."""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, ROOT)
DATA = os.path.join(ROOT, "wp", "catalog", "data", "spells")
SOURCES = os.path.join(ROOT, "Wp_claude", "tests", "data", "spell_damage.json")
CHANGES = os.path.join(ROOT, "wp", "rules_data", "entry_changes.json")
SINCE = "2026.12.26.1"
OLD = ("burning_hands", "cone_of_cold", "fireball", "lightning_bolt", "magic_missile", "shocking_grasp")
TYPES = ("piercing", "slashing", "bludgeoning", "fire", "cold", "lightning", "acid", "sound", "force", "positive",
         "negative", "pure")
DICE = re.compile(r"^(?:(\d+)|\{(.+?)\})d(\d+)(?:/(\d+))?(?:\^(\d+))?")
ANY_DICE = re.compile(r"\d*d\d+")
LEVEL = re.compile(r"L(?:/(\d+)\^(\d+)|/(\d+)|(\d+))?")


def flat(text):
    def one(m):
        if m.group(1):
            return "min(level/%s,%s)" % (m.group(1), m.group(2))
        if m.group(3):
            return "level/" + m.group(3)
        return "min(level,%s)" % m.group(4) if m.group(4) else "level"
    return LEVEL.sub(one, text)


def _dice(text, out):
    """Takes the dice from the head of the text; returns the rest."""
    m = DICE.match(text)
    if m is None:
        return text
    n, formula, die, per, cap = m.groups()
    assert out.get("die_size", int(die)) == int(die), text
    out["die_size"] = int(die)
    if per:
        out.update(dice_per=int(n), per_levels=int(per))
    else:
        out["dice_count"] = formula or n
    if cap:
        out["dice_cap"] = int(cap)
    return text[m.end():]


def part(text, save):
    from wp.model.class_types import WHATS
    words = text.split()
    out = {"dice_count": "0"}
    rest = _dice(words[0], out)
    if rest.startswith("+") and DICE.match(rest[1:]):
        rest = _dice(rest[1:], out)
    if rest:
        assert rest[0] == "+", text
        out["flat"] = flat(rest[1:])
    if "die_size" not in out:
        out["die_size"] = 6
    for w in words[1:]:
        if w in TYPES:
            out["damage_type"] = w
        elif w in WHATS:
            out["what"] = w
        elif w[0] == "@":
            out["case"] = w[1:]
        elif w[0] == "x":
            out["times"] = w[1:].strip("{}")
        else:
            raise SystemExit("what is %r in %r" % (w, text))
    if save != "none" and out.get("what", "") in ("", "nonlethal"):
        out["save"] = save
    return out


def notes():
    out = {}
    for name in sorted(os.listdir(os.path.join(HERE, "spell_damage"))):
        with io.open(os.path.join(HERE, "spell_damage", name), encoding="ascii") as f:
            for line in f:
                line = line.strip()
                if line and line[0] != "#":
                    eid, text = line.split("=", 1)
                    assert eid not in out, eid
                    out[eid] = text
    return out


def save_of(e):
    head = str(e.get("save") or "").strip().lower()
    return next((s for s in ("ref", "fort", "will") if head.startswith(s)), "none")


def sentences(text):
    found = re.split(r"(?<=[.;:!?])\s+", re.sub(r"\s+", " ", text))
    return [x for x in found if ANY_DICE.search(x)] or [x for x in found if re.search(r"\d+ (temporary |extra )?(hit )?point|damage", x)]


def build():
    """{id: (entry, parts or the reason)} of every entry with a note."""
    said, out = notes(), {}
    for name in ("classic", "psionic"):
        with io.open(os.path.join(DATA, name + ".json"), encoding="utf-8", newline="") as f:
            raw = f.read()
        data = json.loads(raw)
        for e in data["entries"]:
            text = said.pop(e["id"], None)
            if text is not None:
                parts = text[1:] if text[0] == "!" else [part(p, save_of(e)) for p in text.split(" ; ")]
                out[e["id"]] = (e, parts)
            elif ANY_DICE.search(e.get("description", "")):
                raise SystemExit("no note for " + e["id"])
        out[name] = (raw, data)
    assert not said, said
    return out


def dump(data, raw):
    text = json.dumps(data, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else "")
    return text.replace("\n", "\r\n") if "\r\n" in raw else text


def main():
    got, table, changed = build(), {}, {}
    files = {n: got.pop(n) for n in ("classic", "psionic")}
    for raw, data in files.values():
        assert dump(data, raw) == raw, "the file would be written in another form"
    for eid, (e, parts) in got.items():
        row = {"sentences": sentences(e["description"])}
        if isinstance(parts, str):
            row["why_none"] = parts
        else:
            row["parts"] = parts
            if eid not in OLD:
                e["damage"] = parts
                changed[eid] = {"damage": []}
        table[eid] = row
    if "--check" in sys.argv:
        return print("%d spells: %d with a damage, %d with a reason" % (len(table), sum("parts" in r for r in table.values()),
                                                                     sum("why_none" in r for r in table.values())))
    for name, (raw, data) in files.items():
        with io.open(os.path.join(DATA, name + ".json"), "w", encoding="utf-8", newline="") as f:
            f.write(dump(data, raw))
    os.makedirs(os.path.dirname(SOURCES), exist_ok=True)
    with io.open(SOURCES, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(table, ensure_ascii=False, indent=1) + "\n")
    with io.open(CHANGES, encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    head = ' "spells": {' + nl
    assert raw.count(head) == 1
    lines = raw.split(nl)                              # one line of its own: the rest of the file stays as it is
    lines = [x for x in lines if not x.startswith('  "%s": {"' % SINCE)]
    at = lines.index(' "spells": {') + 1
    lines.insert(at, '  "%s": %s,' % (SINCE, json.dumps(changed)))
    raw = nl.join(lines)
    json.loads(raw)
    with io.open(CHANGES, "w", encoding="utf-8", newline="") as f:
        f.write(raw)
    print(len(changed), "spells written")


if __name__ == "__main__":
    main()
