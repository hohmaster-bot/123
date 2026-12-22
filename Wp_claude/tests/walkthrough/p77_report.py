"""Package 77 B: Wp_claude/tests/CHECK77_PLAY.md out of the files the parts of the walkthrough wrote (--json / P77_JSON).
Run: python Wp_claude/tests/walkthrough/p77_report.py <folder with *.json> <folder with the texts>
The texts are Russian (the owner reads the file), so they live in UTF-8 text files, not in this ASCII code:
head.md (everything above the numbers), nums.txt ("s12|name|by hand": s = story.json, r = rules.json, the row number),
reasons.txt ("prefix of a control id|why it was not used")."""
import collections
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
SOURCES = {"s": "story", "r": "rules"}


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def shown(v):
    if v is True or v is False:
        return ""
    if isinstance(v, list):
        return "; ".join(x for x in (shown(i) for i in v) if x)
    return str(v).replace("-", "\u2212")


def main(folder, texts):
    inv = json.load(open(os.path.join(TESTS, "..", "UI", "inventory.json"), encoding="utf-8"))
    controls = {c["id"]: c for c in inv["controls"]}
    used, commands, rows, errors = {}, collections.Counter(), {}, 0
    for path in glob.glob(os.path.join(folder, "*.json")):
        d = json.load(open(path, encoding="utf-8"))
        for cid, rec in d["cover"].items():
            if [x for x in rec["effects"] if x != "nothing"]:
                used.setdefault(cid, rec)
        commands.update(d["commands"])
        rows[os.path.basename(path)[:-5]] = d["rows"]
        errors += len(d["errors"])
    reasons = [ln.split("|", 1) for ln in read(os.path.join(texts, "reasons.txt")).splitlines() if "|" in ln]
    left = sorted(set(controls) - set(used))
    groups = collections.OrderedDict((why, []) for _p, why in reasons)
    bare = []
    for cid in left:
        why = next((w for p, w in reasons if cid.startswith(p)), None)
        (groups[why] if why else bare).append(cid)
    everything = [r for name in ("story", "rules", "long") for r in rows.get(name, ())]
    values = dict(used=len(set(controls) & set(used)), total=len(controls), left=len(left), commands=len(commands),
                  all_commands=len(inv["commands"]), numbers=len(everything), bad=sum(1 for r in everything if not r[4]), errors=errors)
    out = [read(os.path.join(texts, "head.md")).rstrip() % values, ""]
    lines = [ln.split("|") for ln in read(os.path.join(texts, "nums.txt")).splitlines() if ln.count("|") == 2]
    out += read(os.path.join(texts, "numbers.md")).rstrip().splitlines()
    for key, name, by_hand in lines:
        r = rows[SOURCES[key[0]]][int(key[1:])]
        out.append("| %s | %s | %s | %s | %s | %s |" % (r[0], name, by_hand, shown(r[2]), shown(r[3]), "\u0434\u0430" if r[4] else "**\u041d\u0415\u0422**"))
    out += ["", *read(os.path.join(texts, "left.md")).rstrip().splitlines()]
    for why, ids in groups.items():
        if ids:
            out += ["", "**%s** (%d)" % (why, len(ids)), "", ", ".join("`%s`" % i for i in ids)]
    if bare:
        out += ["", "**???** (%d)" % len(bare), "", ", ".join("`%s`" % i for i in bare)]
    with open(os.path.join(TESTS, "CHECK77_PLAY.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    print(values, "without a reason", len(bare), "numbers in the table", len(lines))


if __name__ == "__main__":
    main(*sys.argv[1:3])
