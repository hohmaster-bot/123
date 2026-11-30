"""One-time data move of package 39 P3 (owner decision 4, D38), kept as the record of how the files were made.

Every race ability of the shipped race files (wp/catalog/data/races/<module>.json) becomes its own catalog entry of
the kind race_abilities in the sibling file wp/catalog/data/race_abilities/<module>.json (the same source label). An
entry is the ability as it was (no number or text changed) plus "race": <race id>; an ability id used by two races
(vanguard, universality) gets the catalog id <ability id>_<race id> for its second and later races and keeps the id
the character gets in "ability_id". The race entry lists its abilities by reference (a list of catalog ids).
The script checks that resolving every race (wp/catalog/race_catalog.py) gives back exactly the old entry and writes
nothing when it does not. Run once: python Wp_claude/tools/move_race_abilities.py
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
DATA = os.path.join(ROOT, "wp", "catalog", "data")


def dump(path, data):
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def main():
    from wp.catalog import race_catalog as rc
    races_dir, out_dir = os.path.join(DATA, "races"), os.path.join(DATA, "race_abilities")
    used, plans = set(), []
    for name in sorted(os.listdir(races_dir)):
        with io.open(os.path.join(races_dir, name), encoding="utf-8") as f:
            data = json.load(f)
        old = json.loads(json.dumps(data))
        entries = []
        for race in data["entries"]:
            refs = []
            for a in race.get("abilities", ()):
                cid = a["id"] if a["id"] not in used else "%s_%s" % (a["id"], race["id"])
                used.add(cid)
                e = {"id": cid}
                if cid != a["id"]:
                    e["ability_id"] = a["id"]
                e["race"] = race["id"]
                e.update((k, v) for k, v in a.items() if k != "id")
                entries.append(e)
                refs.append(cid)
            race["abilities"] = refs
        moved = {"kind": "race_abilities", "format": 1, "title": data["title"], "counter": 0, "retired": [],
                 "meta": {"note": "Package 39 P3 (owner decision 4): the race abilities of the game module %s as "
                                  "their own entries, moved from races/%s unchanged; race = the race of the ability."
                                  % (data["title"], name)},
                 "source": data["source"], "entries": entries}
        by_id = {e["id"]: e for e in entries}
        for before, race in zip(old["entries"], data["entries"]):
            if rc.resolve(race, by_id) != before:
                raise SystemExit("resolving %s does not give the old entry back: nothing written" % race["id"])
        plans.append((os.path.join(races_dir, name), data, os.path.join(out_dir, name), moved))
    os.makedirs(out_dir, exist_ok=True)
    for race_path, data, ab_path, moved in plans:
        dump(race_path, data)
        dump(ab_path, moved)
        print("%s: %d abilities -> %s" % (os.path.basename(race_path), len(moved["entries"]), ab_path))


if __name__ == "__main__":
    main()
