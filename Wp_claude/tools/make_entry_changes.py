"""Writes into wp/rules_data/entry_changes.json what the abilities of classes and races were in the last released version
(ARCH/compat.md "Entries that learned something"): every shipped ability that is not what it was then, as one line of the
block of the version being made. Run again after every change of the catalog.

python Wp_claude/tools/make_entry_changes.py <commit of the last release> <version being made> [--check]"""
import io
import json
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
PATH = os.path.join(ROOT, "wp", "rules_data", "entry_changes.json")
FOLDERS = ("class_abilities", "race_abilities")


def _entries(text):
    return {e["id"]: e for e in json.loads(text)["entries"]}


def _rules(entry):
    """An entry without its module mark: the mark is not copied to a sheet (package 93)."""
    return {k: v for k, v in entry.items() if k != "module"}


CLASS_KEYS = ("caster", "mana_table")          # what a class record on a sheet may learn (entry_fill._classes)


def classes_changed(commit):
    """{class id: {key: the value it had}} of the shipped classes."""
    out, base = {}, "wp/catalog/data"
    for name in sorted(os.listdir(os.path.join(ROOT, base))):
        if not name.startswith("classes"):
            continue
        got = subprocess.run(["git", "show", "%s:%s/%s" % (commit, base, name)], cwd=ROOT, capture_output=True)
        if got.returncode:
            continue
        old = _entries(got.stdout.decode("utf-8"))
        with io.open(os.path.join(ROOT, base, name), encoding="utf-8") as f:
            new = _entries(f.read())
        for i, e in old.items():
            now = new.get(i, {})
            was = {k: e[k] for k in CLASS_KEYS if k in e
                   and (now.get(k) != e[k] or k == "mana_table" and now.get("tables_by_ability") and not e.get("tables_by_ability"))}
            if was:
                out[i] = was
    return out


def changed(commit):
    out = {}
    for folder in FOLDERS:
        base = "wp/catalog/data/" + folder
        for name in sorted(os.listdir(os.path.join(ROOT, base))):
            got = subprocess.run(["git", "show", "%s:%s/%s" % (commit, base, name)], cwd=ROOT, capture_output=True)
            if got.returncode or not name.endswith(".json"):
                continue                   # a new file: nobody has its entries
            old = _entries(got.stdout.decode("utf-8"))
            with io.open(os.path.join(ROOT, base, name), encoding="utf-8") as f:
                new = _entries(f.read())
            out.update({i: e for i, e in old.items() if i in new and _rules(new[i]) != _rules(e)})
    return out


def main(commit, version, check=False):
    with io.open(PATH, encoding="utf-8", newline="") as f:
        text = f.read()
    nl = "\r\n" if "\r\n" in text else "\n"
    classes = classes_changed(commit)
    block = '  "%s": %s' % (version, json.dumps(classes, ensure_ascii=False))
    if classes and not check and '"classes": {' not in text:
        end = text.rindex("}")
        text = text[:end].rstrip() + "," + nl + ' "classes": {' + nl + block + nl + " }" + nl + text[end:]
    elif classes and block not in text:
        if check:
            print("classes NOT written")
            return 1
        sys.exit("the block of classes has another content: edit the tool")
    rows = changed(commit)
    line = '  "%s": %s,' % (version, json.dumps(rows, ensure_ascii=False))
    head = ' "changes": {' + nl
    at = text.index(head) + len(head)
    first = text[at:text.index(nl, at)]
    old = first if first.startswith('  "%s": ' % version) else None
    if check:
        print("%d entries, %s" % (len(rows), "as written" if old == line or not rows and old is None else "NOT written"))
        return 0 if old == line or not rows and old is None else 1
    text = text[:at] + (line + nl if rows else "") + (text[at + len(old) + len(nl):] if old is not None else text[at:])
    json.loads(text)
    with io.open(PATH, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print("%d entries: %s" % (len(rows), ", ".join(rows)))
    return 0


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--check"]
    sys.exit(main(*args[:2], check="--check" in sys.argv))
