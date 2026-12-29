"""Package 95 C4: the Russian names of the shipped spells (field name_i18n.ru), for the search and the second name of the card: from the name
of its one status, then from the audit list (a tsv with the columns id, name_ru). Nothing is invented; a name that is there stays. The shown
name stays the English one.

python Wp_claude/tools/name_spells_ru.py <audit.tsv> [--check]"""
import csv
import io
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
PATH = os.path.join(ROOT, "wp", "catalog", "data", "spells", "classic.json")
LATIN = re.compile(r"\s*\([A-Za-z' ,/-]+\)$")


def main(argv):
    with io.open(argv[0], encoding="utf-8-sig", newline="") as f:
        audit = {r["id"]: (r.get("name_ru") or "").strip() for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)}
    with io.open(PATH, encoding="utf-8") as f:
        data = json.load(f)
    made, without = 0, []
    for e in data["entries"]:
        if (e.get("name_i18n") or {}).get("ru"):
            continue
        block = e.get("status_block") or ()
        name = LATIN.sub("", str(block[0].get("name") or "")) if len(block) == 1 else ""
        name = name if re.search("[\u0400-\u04ff]", name) else audit.get(e["id"], "")
        if name:
            e["name_i18n"] = {"ru": name}
            made += 1
        else:
            without.append(e["name"])
    print("named %d, without a Russian name %d of %d" % (made, len(without), len(data["entries"])))
    if "--check" not in argv and made:
        with io.open(PATH, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
