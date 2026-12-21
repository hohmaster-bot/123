"""Package 65 (UI/DESIGN_SYSTEM.md section 15, stage 0): the inventory of the interface.

A fresh sweep of the window and the code (ui_sweep.py) joined with the hand-written places of
UI/inventory_rules.json -> UI/inventory.json (every control, read by check_ui_inventory.py and by the layout spec
checks) and UI/INVENTORY.md (one table per area, Russian).

python Wp_claude/tools/make_ui_inventory.py
"""
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ui_scan  # noqa: E402,F401 - puts the repo root on sys.path

UI = os.path.join(os.path.dirname(HERE), "UI")
RULES = os.path.join(UI, "inventory_rules.json")
JSON = os.path.join(UI, "inventory.json")
MD = os.path.join(UI, "INVENTORY.md")


def load_rules():
    with open(RULES, encoding="utf-8") as f:
        return json.load(f)


def place(rules, cid):
    """(frequency, target, duplicate group, remark) of one control; None = no rule fits."""
    for pattern, freq, target, dup, note in rules["rules"]:
        if re.search(pattern, cid):
            if target == "@tab":          # a button of any tab: where the tab itself goes
                tab = cid.split("/")[0].split(":")[1]
                target = "tabs" if tab in rules["visible_tabs"] else "more"
            return freq, target, dup, note
    return None


def place_command(rules, cmd):
    for pattern, freq, target, note in rules["commands"]:
        if re.search(pattern, cmd):
            return freq, target, note
    return None


def build(found, rules):
    """The inventory data of one sweep."""
    controls, bare = [], []
    for cid, rec in sorted(found["controls"].items()):
        got = place(rules, cid)
        if got is None:
            bare.append(cid)
            got = ("rare", "", "", "")
        freq, target, dup, note = got
        controls.append({"id": cid, "area": rec["area"], "label": rec["label"], "kind": rec["kind"],
                         "owner": rec["owner"], "file": rec["file"], "frequency": freq, "target": target,
                         "duplicate": dup, "note": note})
    commands = []
    for cmd, files in sorted(found["commands"].items()):
        got = place_command(rules, cmd)
        if got is None:
            bare.append("command:" + cmd)
            got = ("rare", "", "")
        commands.append({"id": cmd, "files": list(files), "frequency": got[0], "target": got[1], "note": got[2]})
    return {"controls": controls, "commands": commands, "windows": list(found["windows"])}, bare


def area_title(rules, area, tr):
    if area in rules["areas"]:
        return rules["areas"][area]
    kind, _, rest = area.partition(":")
    words = rules["titles"]
    if kind == "block":
        return words["block"] % rules["blocks"].get(rest, rest)
    if kind == "tab":
        return words["tab"] % tr("tab." + rest)
    cls, _, form = rest.partition(":")
    if cls == "PurchaseDialog":
        return words["purchase"] % tr("purchase." + form.partition(":")[2])
    return words["form"] % rules["forms"].get(form, form)


def cell(text):
    return str(text).replace("|", "/").replace("\n", " ").strip()


def counter(rows, key, names, head):
    n = collections.Counter(r[key] for r in rows)
    out = [head, "|---|---|"]
    for k, title in names.items():
        if n.get(k):
            out.append("| %s | %d |" % (title, n[k]))
    return out + [""]


def where(rec):
    owner = rec["id"].split("/", 1)[1]
    owner = owner.split(":", 1)[1] if rec["area"] == "question" else owner
    return "`%s` (%s)" % (cell(owner), os.path.basename(rec["file"]))


def markdown(data, rules, tr, jr):
    t, rows = rules["texts"], data["controls"]
    names, freqs = rules["targets"], rules["frequencies"]
    out = [t["title"], ""] + [x for line in t["intro"] for x in (line, "")]
    out += [t["counts"], "", "%s: **%d**. %s: %d. %s: %d." % (
        t["total"], len(rows), t["windows"], len(data["windows"]), t["commands_total"], len(data["commands"])), ""]
    out += [t["by_target"], ""] + counter(rows, "target", names, t["count_col"])
    out += [t["by_freq"], ""] + counter(rows, "frequency", freqs, t["freq_col"])
    out += [t["by_kind"], ""] + counter(rows, "kind", rules["kinds"], t["kind_col"])
    out += [t["unplaced"], ""]
    out += ["- %s (%s): %s" % (cell(r["label"]), where(r), r["note"]) for r in rows if not r["target"]]
    out += ["", "%s: %s." % (t["questions"], ", ".join(rules["questions"])), "", t["dups"], "", t["dups_note"], ""]
    for key, text in rules["duplicates"].items():
        n = sum(1 for r in rows if r["duplicate"] == key)
        if n:
            out.append("- %s (%s: %d)" % (text.rstrip("."), t["controls"], n))
    out += ["", t["absent"], ""]
    out += ["- **%s** \u2192 %s. %s" % (a, names.get(b, b), c) for a, b, c in rules["absent"]]
    out += ["", t["findings"], ""] + ["- " + x for x in rules["findings"]] + [""]
    areas = []
    for r in rows:
        if r["area"] not in areas:
            areas.append(r["area"])
    order = {"block": 0, "tab": 1, "popup": 2, "menu": 3, "lite": 4, "window": 5, "question": 6, "form": 7}
    for area in sorted(areas, key=lambda a: (order[a.split(":")[0]], a)):
        out += ["## " + area_title(rules, area, tr), "", t["head"], "|---|---|---|---|---|"]
        for r in rows:
            if r["area"] != area:
                continue
            note = "; ".join(x for x in (r["note"], t["dup"] if r["duplicate"] else "") if x)
            label = r["label"] or rules["kinds"].get(r["kind"], r["kind"])
            if area == "form":
                label = rules["forms"].get(label, label)
            out.append("| %s | %s | %s | %s | %s |" % (cell(label), where(r), freqs[r["frequency"]],
                                                       names[r["target"]], cell(note)))
        out.append("")
    silent = sum(1 for c in data["commands"] if not c["files"])
    out += [t["commands"], "", "%s: %d, %s: %d. %s" % (t["commands_total"], len(data["commands"]),
                                                       t["commands_silent"], silent, t["commands_note"]), "",
            t["commands_head"], "|---|---|---|---|---|"]
    for c in data["commands"]:
        files = ", ".join(os.path.basename(f) for f in c["files"]) or t["no_button"]
        out.append("| `%s` | %s | %s | %s%s | %s |" % (
            c["id"], cell(jr(c["id"])), freqs[c["frequency"]], names[c["target"]],
            ". " + c["note"] if c["note"] else "", files))
    return "\n".join(out) + "\n"


def journal_name(tr):
    """The journal text of a command without its fill-in parts."""
    def name(cmd):
        text = tr("journal.cmd." + cmd)
        while re.search(r"\[[^\[\]]*\]", text):
            text = re.sub(r"\[[^\[\]]*\]", "", text)
        text = re.sub(r"\s*\{[^}]*\}", "", text)
        return re.sub(r"\(\s*[,;]*\s*\)", "", text).strip(" :;,\u2192\u2014\u2212+")
    return name


def main():
    import ui_sweep
    from wp.i18n import i18n
    sys.stdout.reconfigure(encoding="utf-8")
    found, rules = ui_sweep.sweep(), load_rules()

    def tr(key):
        return i18n.t(key, "ru")
    data, bare = build(found, rules)
    with open(JSON, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    with open(MD, "w", encoding="utf-8", newline="\n") as f:
        f.write(markdown(data, rules, tr, journal_name(tr)))
    print("controls %d, unplaced %d, without a rule %s, windows never opened %s, errors %s" % (
        len(data["controls"]), sum(1 for c in data["controls"] if not c["target"]), bare, found["missed"],
        found["errors"]))
    return 1 if bare or found["missed"] or found["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
