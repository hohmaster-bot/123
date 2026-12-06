"""One-time data move of package 40 P3 (owner decision 3), kept as the record of how the files were made.

Every shipped race (wp/catalog/data/races/<module>.json, after package 40 P2 only a name and the list of its
abilities) becomes a READY PACK: an entry of the new catalog kind packs in wp/catalog/data/packs/<module>.json (the
same source label), {"id": <race id>, "name", "name_en", "module", "pack_kind": "race", "entries": ["race_abilities:
<ability id>", ...]}. A pack lists the abilities the race gave when it was taken (an ability with no price and not
marked "auto": false: the base parts and the free abilities); the priced traits, the buy-outs and the Mordon
histories stay single catalog entries (bought or added on their own). The kind races is retired: its files are
removed (a race is a free name now, decision 4).
The script checks that the pack of every race lists exactly the abilities the old take_race gave (in the same order)
before it writes anything. Run once: python Wp_claude/tools/make_race_packs.py

Package 45 (owner, closes Q309): a shipped race pack ALSO holds the priced traits of its race (Flight 600, Good flight
300, ...): every race ability of the same race with a price, not marked "auto": false and not the buy-out of such an
ability (a buy-out needs a Mordon history, which stays a single entry), appended after the pack's entries in file
order. Buy of such a pack pays their prices (pack_buy). Run once: python Wp_claude/tools/make_race_packs.py --priced
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
DATA = os.path.join(ROOT, "wp", "catalog", "data")
REF = "race_abilities:"


def dump(path, data):
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def load(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


def auto(a):
    return bool(a.get("auto", not int(a.get("price", 0))))


def priced(abilities):
    """The priced traits a race pack gets (package 45, Q309): priced, not "auto": false, not a buy-out."""
    histories = {a["id"] for a in abilities if a.get("auto") is False}
    return [a for a in abilities if int(a.get("price", 0) or 0) and a.get("auto") is not False
            and a.get("needs", "") not in histories]


def add_priced():
    for name in sorted(os.listdir(os.path.join(DATA, "packs"))):
        path = os.path.join(DATA, "packs", name)
        packs = load(path)
        ab = load(os.path.join(DATA, "race_abilities", name))["entries"]
        for p in packs["entries"]:
            if p.get("pack_kind") != "race":
                continue
            refs = [REF + a["id"] for a in priced([a for a in ab if a.get("race") == p["id"]])]
            new = [r for r in refs if r not in p["entries"]]
            p["entries"] = list(p["entries"]) + new
            if new:
                print("%s %s: + %s" % (name, p["id"], ", ".join(new)))
        dump(path, packs)


def main():
    if "--priced" in sys.argv[1:]:
        return add_priced()
    plans = []
    races_dir = os.path.join(DATA, "races")
    for name in sorted(os.listdir(races_dir)):
        races = load(os.path.join(races_dir, name))
        ab = {e["id"]: e for e in load(os.path.join(DATA, "race_abilities", name))["entries"]}
        packs = []
        for r in races["entries"]:
            refs = [REF + cid for cid in r["abilities"] if auto(ab[cid])]
            old = [cid for cid in r["abilities"] if auto(ab[cid])]
            if [x[len(REF):] for x in refs] != old or any(ab[c]["race"] != r["id"] for c in old):
                raise SystemExit("%s: the pack does not list the abilities of the race: nothing written" % r["id"])
            packs.append({"id": r["id"], "name": r["name"], "name_en": r.get("name_en", ""),
                          "module": r.get("module", ""), "pack_kind": "race", "entries": refs})
        data = {"kind": "packs", "format": 1, "title": races["title"], "counter": 0, "retired": [],
                "meta": {"note": "Package 40 P3 (owner decision 3): the ready packs of the game module %s: one race "
                                 "pack per race (the abilities the race gave when taken; tools/make_race_packs.py)."
                                 % races["title"]},
                "source": races["source"], "entries": packs}
        plans.append((os.path.join(races_dir, name), os.path.join(DATA, "packs", name), data))
    os.makedirs(os.path.join(DATA, "packs"), exist_ok=True)
    for race_path, pack_path, data in plans:
        dump(pack_path, data)
        os.remove(race_path)
        print("%s: %d packs" % (os.path.basename(pack_path), len(data["entries"])))
    os.rmdir(races_dir)


if __name__ == "__main__":
    main()
