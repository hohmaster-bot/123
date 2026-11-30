"""One-time data move of package 40 P2 (owner decisions 1, 2), kept as the record of how the files were made.

Decision 1: the catalog holds single abilities only, so the BASE of every shipped race (the race-level fields: the
stat effects, the HP effect, any other race effect, the speed, the languages with the race text, the type tags) is
split into ability entries of the kind race_abilities, one per base part, named "<race>: <part>" (name_en
"<race en>: <part en>"), field race = the race id, in the race_abilities file of the same module (same source
label), placed before the race's other abilities. Part ids: <race>_stats, <race>_hp, <race>_<effect part>,
<race>_speed, <race>_languages, <race>_type.
Decision 2: every race status / pool / quirk moves onto the ability that owns it: the ability named by the status's
source_ref (feat:<id>), else the ability whose trigger turns the status on (add_status), else the owner's race text
(OWNERS below: Azana "confused" is in the Unkillable monster text, the static pool in Dynamo, the White maiden
principle quirk in Principledness, the Ankalian status Adrenaline in the ability Adrenaline
whose trigger spends the BP and turns it on). Anything with no owner would go to a base part "<race>: <other>" (none here).
Before it writes, the script checks for every race that the parts of the old race (race fields + every ability that
was taken with the race) equal exactly the parts of the new abilities (effects, statuses, pools, quirks, languages,
speed, type tags, the race text): nothing lost, nothing added, no number changed. It writes nothing when they differ.
Run once: python Wp_claude/tools/split_race_bases.py
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
DATA = os.path.join(ROOT, "wp", "catalog", "data")

# part id -> (Russian name, English name); \u escapes keep the code ASCII
PARTS = {
    "stats": ("\u0445\u0430\u0440\u0430\u043a\u0442\u0435\u0440\u0438\u0441\u0442\u0438\u043a\u0438", "stats"),
    "hp": ("\u0445\u0438\u0442\u044b", "HP"),
    "mana": ("\u043c\u0430\u043d\u0430", "mana"),
    "speed": ("\u0441\u043a\u043e\u0440\u043e\u0441\u0442\u044c", "speed"),
    "languages": ("\u044f\u0437\u044b\u043a\u0438", "languages"),
    "type": ("\u0442\u0438\u043f", "type"),
    "other": ("\u043f\u0440\u043e\u0447\u0435\u0435", "other"),
}
EFFECT_PART = {"hp_max": "hp", "mana_max": "mana"}
# (race, collection, record id) -> owning ability id, from the owner's race texts (RACES_SOURCE.md)
OWNERS = {
    ("azana", "statuses", "confused"): "unkillable_monster",
    ("azana", "pools", "static"): "dynamo",
    ("white_maiden", "quirks", "maiden_principle"): "principledness",
    ("ankalian_survivor", "statuses", "adrenaline"): "adrenaline",
}
MOVED = ("statuses", "pools", "quirks")


def dump(path, data):
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def load(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


def effect_part(e):
    t = e["target"]
    return "stats" if t.startswith("stat:") else EFFECT_PART.get(t, "other")


def owner(race, coll, rec, abilities):
    key = (race["id"], coll, rec["id"])
    if key in OWNERS:
        return OWNERS[key]
    ref = rec.get("source_ref", "")
    if ref.startswith("feat:"):
        aid = ref[len("feat:"):]
        cid = next((a["id"] for a in abilities if a.get("ability_id", a["id"]) == aid or a["id"] == aid), None)
        if cid:
            return cid
    for a in abilities:
        for t in a.get("triggers", ()):
            if t.get("action") == "add_status" and t.get("target") == rec["id"]:
                return a["id"]
    return None


def part_entry(race, part, module):
    ru, en = PARTS[part]
    return {"id": "%s_%s" % (race["id"], part), "race": race["id"],
            "name": "%s: %s" % (race.get("name", race["id"]), ru),
            "name_en": "%s: %s" % (race.get("name_en", race["id"]), en), "module": module}


def bases(race, module):
    """The base part entries of one race (decision 1), in a fixed order."""
    out = {}
    for e in race.get("effects", ()):
        p = effect_part(e)
        out.setdefault(p, part_entry(race, p, module)).setdefault("effects", []).append(e)
    if race.get("speed") is not None:
        out["speed"] = dict(part_entry(race, "speed", module), speed=race["speed"])
    if race.get("languages") or race.get("text"):
        d = dict(part_entry(race, "languages", module), languages=list(race.get("languages", ())))
        if race.get("text"):
            d["text"] = race["text"]
        out["languages"] = d
    if race.get("type_tags"):
        out["type"] = dict(part_entry(race, "type", module), type_tags=list(race["type_tags"]))
    return [out[p] for p in ("stats", "hp", "mana", "other", "speed", "languages", "type") if p in out]


def taken_with_race(a):
    return bool(a.get("auto", not int(a.get("price", 0))))


def parts_of(entries):
    """A canonical multiset of everything the entries carry (the totals compared before writing)."""
    out = []
    for d in entries:
        for e in d.get("effects", ()):
            out.append(("effect", json.dumps(e, sort_keys=True)))
        for coll in MOVED:
            for r in d.get(coll, ()):
                out.append((coll, json.dumps(r, sort_keys=True)))
        for lg in d.get("languages", ()):
            out.append(("language", lg))
        for tg in d.get("type_tags", ()):
            out.append(("type_tag", tg))
        if d.get("speed") is not None:
            out.append(("speed", d["speed"]))
        for k in ("triggers", "usage", "rerolls", "grants_feats", "price", "needs"):
            if k in d:
                out.append((k, d["id"] if "race" in d else "", json.dumps(d[k], sort_keys=True)))
    return sorted(out, key=repr)


def race_old_parts(race, abilities):
    top = {k: race[k] for k in ("effects", "statuses", "pools", "quirks", "languages", "type_tags", "speed")
           if k in race}
    top["id"] = race["id"]
    return parts_of([top] + [a for a in abilities if taken_with_race(a)])


def main():
    plans = []
    for name in sorted(os.listdir(os.path.join(DATA, "races"))):
        races_path = os.path.join(DATA, "races", name)
        ab_path = os.path.join(DATA, "race_abilities", name)
        races, ab = load(races_path), load(ab_path)
        by_id = {e["id"]: e for e in ab["entries"]}
        new_entries, done = [], set()
        for race in races["entries"]:
            module = race.get("module", "")
            mine = [by_id[r] for r in race["abilities"]]
            old = race_old_parts(race, mine)
            texts = [race.get("text", "")]
            base = bases(race, module)
            for coll in MOVED:
                for rec in race.get(coll, ()):
                    cid = owner(race, coll, rec, mine)
                    if cid is None:
                        other = next((b for b in base if b["id"].endswith("_other")), None)
                        if other is None:
                            other = part_entry(race, "other", module)
                            base.append(other)
                        other.setdefault(coll, []).append(rec)
                    else:
                        by_id[cid].setdefault(coll, []).append(rec)
            new = parts_of([b for b in base] + [by_id[r] for r in race["abilities"] if taken_with_race(by_id[r])])
            # the speed / languages / type of the base parts and every moved record: same multiset as before
            if [p for p in new if p[0] != "triggers"] != [p for p in old if p[0] != "triggers"]:
                raise SystemExit("%s: the abilities do not carry exactly the old race parts: nothing written"
                                 % race["id"])
            if [b.get("text") for b in base if b.get("text")] != [t for t in texts if t]:
                raise SystemExit("%s: the race text is not kept: nothing written" % race["id"])
            new_entries += base
            race["abilities"] = [b["id"] for b in base] + list(race["abilities"])
            for k in ("effects", "statuses", "pools", "quirks", "languages", "type_tags", "speed", "text"):
                race.pop(k, None)
            done.add(race["id"])
        order = []
        for race in races["entries"]:
            order += race["abilities"]
        all_new = {e["id"]: e for e in new_entries}
        all_new.update(by_id)
        ab["entries"] = [all_new[i] for i in order] + [e for e in ab["entries"] if e["id"] not in set(order)]
        ab["meta"]["note"] += (" Package 40 P2 (owner decisions 1, 2): the base of every race split into the "
                               "abilities '<race>: <part>'; the race statuses, pools and quirks moved onto the "
                               "abilities that own them (tools/split_race_bases.py).")
        races["meta"]["note"] += (" Package 40 P2: a race is only its name and the list of its abilities (the base "
                                  "parts first).")
        plans.append((races_path, races, ab_path, ab))
    for races_path, races, ab_path, ab in plans:
        dump(races_path, races)
        dump(ab_path, ab)
        print("%s: %d entries" % (os.path.basename(ab_path), len(ab["entries"])))


if __name__ == "__main__":
    main()
