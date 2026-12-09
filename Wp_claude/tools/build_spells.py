"""Package 53 Part 1: build the classic spell catalog from the open (OGL) Pathfinder 1e spell data.

Source: the community "Spells DB" table (Open Game Content, OGL 1.0a), as the tab-separated file spell_full.tsv in a
public GitHub repository (URL below, wp/catalog/data/spells/SOURCE.md). The script downloads it; when the network is
not reachable it reads a local copy:

    python Wp_claude/tools/build_spells.py                 (download)
    python Wp_claude/tools/build_spells.py --file PATH     (a local spell_full.tsv)

Output: wp/catalog/data/spells/classic.json (catalog kind spells, module "classic", English texts). The circle is the
sorcerer / wizard level when the spell has one, else the lowest class level (assumption, OPEN_QUESTIONS Q390). A row
without any class level is skipped (counted). Nothing is rolled or computed: the texts are copied as they are.
"""
import argparse
import csv
import io
import json
import os
import re
import sys
import urllib.request

URL = "https://raw.githubusercontent.com/SoongJr/spellcards-latex/main/spell_card_generator/spell_full.tsv"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "wp", "catalog", "data", "spells", "classic.json")
MODULE = "classic"
# class level columns of the table, the first one is the circle when present
WIZARD = "wiz"
CLASS_COLUMNS = ("wiz", "sor", "cleric", "druid", "ranger", "bard", "paladin", "alchemist", "summoner", "witch",
                 "inquisitor", "oracle", "antipaladin", "magus", "adept", "bloodrager", "shaman", "psychic", "medium",
                 "mesmerist", "occultist", "spiritualist", "skald", "investigator", "hunter", "summoner_unchained")
MAX_CIRCLE = 9
TEXT_FIELDS = (("casting_time", "casting_time"), ("components", "components"), ("range", "range"),
               ("target", "targets"), ("duration", "duration"), ("save", "saving_throw"),
               ("sr", "spell_resistance"), ("book", "source"))


def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read().decode("utf-8")


def level(value):
    v = (value or "").strip()
    return int(v) if v.isdigit() else None


def circle_of(row):
    wiz = level(row.get(WIZARD))
    if wiz is not None:
        return wiz
    levels = [x for x in (level(row.get(c)) for c in CLASS_COLUMNS) if x is not None]
    return min(levels) if levels else None


def slug(name, taken):
    base = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "spell"
    sid, n = base, 2
    while sid in taken:
        sid, n = "%s_%d" % (base, n), n + 1
    taken.add(sid)
    return sid


def clean(text):
    return re.sub(r"\s+", " ", (text or "").replace("NULL", "")).strip()


def classes_of(levels):
    """"sorcerer/wizard 2, cleric/oracle 3" -> ["sorcerer", "wizard", "cleric", "oracle"] (the filter values; the
    per-class levels stay as text in the field levels)."""
    out = []
    for part in levels.split(","):
        name = re.sub(r"\s*\d+\s*$", "", part.strip())
        for c in name.split("/"):
            c = c.strip()
            if c and c not in out:
                out.append(c)
    return out


def school_of(row):
    s = clean(row.get("school"))
    sub = clean(row.get("subschool"))
    return "%s (%s)" % (s, sub) if sub else s


# package 54 (owner decision 6): the damage of a few classic spells as data (dice per caster levels, cap, type); the
# other spells keep their damage in the text (set it with Edit)
DAMAGE = {
    "Fireball": [{"dice_count": "0", "die_size": 6, "dice_per": 1, "per_levels": 1, "dice_cap": 10,
                  "damage_type": "fire", "area": "burst", "save": "ref"}],
    "Lightning Bolt": [{"dice_count": "0", "die_size": 6, "dice_per": 1, "per_levels": 1, "dice_cap": 10,
                        "damage_type": "lightning", "area": "line", "save": "ref"}],
    "Cone of Cold": [{"dice_count": "0", "die_size": 6, "dice_per": 1, "per_levels": 1, "dice_cap": 15,
                      "damage_type": "cold", "area": "cone", "save": "ref"}],
    "Burning Hands": [{"dice_count": "0", "die_size": 4, "dice_per": 1, "per_levels": 1, "dice_cap": 5,
                       "damage_type": "fire", "area": "cone", "save": "ref"}],
    "Shocking Grasp": [{"dice_count": "0", "die_size": 6, "dice_per": 1, "per_levels": 1, "dice_cap": 5,
                        "damage_type": "lightning", "area": "single", "save": "none"}],
    "Magic Missile": [{"dice_count": "min(1 + (level - 1) / 2, 5)", "die_size": 4,
                       "flat": "min(1 + (level - 1) / 2, 5)", "damage_type": "force", "area": "single",
                       "save": "none"}],
}


def entry(row, taken):
    circle = circle_of(row)
    if circle is None or circle > MAX_CIRCLE:
        return None
    name = clean(row.get("name"))
    e = {"id": slug(name, taken), "name": name, "module": MODULE, "circle": circle, "school": school_of(row),
         "mana_cost": None, "description": clean(row.get("description")),
         "classes": classes_of(clean(row.get("spell_level"))), "levels": clean(row.get("spell_level"))}
    for key, col in TEXT_FIELDS:
        e[key] = clean(row.get(col))
    area = clean(row.get("area")) or clean(row.get("effect"))
    e["area"] = area
    if name in DAMAGE:
        e["damage"] = DAMAGE[name]
    return e


def other_ids():
    """The ids of the other shipped spell files (core samples): an imported spell never takes one of them."""
    folder, out = os.path.dirname(OUT), set()
    for name in os.listdir(folder) if os.path.isdir(folder) else ():
        if name.endswith(".json") and os.path.join(folder, name) != OUT:
            with io.open(os.path.join(folder, name), encoding="utf-8") as f:
                out |= {e["id"] for e in json.load(f).get("entries", [])}
    return out


def kept_blocks():
    """{spell id: status_block} of the current catalog file (package 57: build_spell_statuses.py writes them)."""
    if not os.path.exists(OUT):
        return {}
    with io.open(OUT, encoding="utf-8") as f:
        return {e["id"]: e["status_block"] for e in json.load(f).get("entries", []) if e.get("status_block")}


def build(text):
    rows = list(csv.DictReader(io.StringIO(text), delimiter="\t"))
    taken, out, skipped = other_ids(), [], 0
    blocks = kept_blocks()
    for row in rows:
        e = entry(row, taken)
        if e is None:
            skipped += 1
        else:
            if e["id"] in blocks:       # package 57: the status blocks (hand-made and the tool's) survive a rebuild
                e["status_block"] = blocks[e["id"]]
            out.append(e)
    return rows, out, skipped


def write(entries):
    data = {"kind": "spells", "format": 1, "title": "Spells (Pathfinder 1e, OGL)", "counter": 0, "retired": [],
            "meta": {"source_url": URL, "licence": "Open Game License 1.0a (Open Game Content)"},
            "source": {"id": MODULE, "name": "Pathfinder 1e (OGL)", "name_i18n": {"en": "Pathfinder 1e (OGL)"}},
            "entries": entries}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="", help="a local spell_full.tsv instead of the download")
    a = ap.parse_args(argv)
    if a.file:
        with io.open(a.file, encoding="utf-8") as f:
            text = f.read()
    else:
        try:
            text = fetch(URL)
        except OSError as e:
            print("download failed (%s): put spell_full.tsv into the repo and run with --file PATH" % e)
            return 1
    rows, entries, skipped = build(text)
    write(entries)
    print("rows %d, spells %d, skipped (no class level 0-9) %d -> %s" % (len(rows), len(entries), skipped, OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
