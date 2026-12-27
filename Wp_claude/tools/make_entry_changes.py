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


CLASS_KEYS = ("caster", "mana_table", "divine")          # what a class record on a sheet may learn (entry_fill._classes)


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


WORDS = ("text", "desc", "description", "situational", "note")          # package 93 (A0 e): the shown sentences of an entry


def _sentences(node, path=(), out=None):
    out = {} if out is None else out
    for k, v in (node.items() if isinstance(node, dict) else enumerate(node) if isinstance(node, list) else ()):
        if k in WORDS and isinstance(v, str) and v.strip():
            out[path + (k,)] = v
        else:
            _sentences(v, path + (k,), out)
    return out


def texts_changed(commit):
    """{old sentence: new sentence} of every shipped entry of every kind (a taken feat, status, training is a copy)."""
    out, base = {}, "wp/catalog/data"
    for folder, _d, names in sorted(os.walk(os.path.join(ROOT, base))):
        for name in sorted(n for n in names if n.endswith(".json")):
            rel = os.path.relpath(os.path.join(folder, name), ROOT).replace(os.sep, "/")
            got = subprocess.run(["git", "show", "%s:%s" % (commit, rel)], cwd=ROOT, capture_output=True)
            with io.open(os.path.join(folder, name), encoding="utf-8") as f:
                now = json.load(f)
            if got.returncode or not now.get("entries"):
                continue
            old, new = json.loads(got.stdout.decode("utf-8")), {e.get("id"): e for e in now["entries"]}
            for e in old.get("entries", ()):
                words = _sentences(new.get(e.get("id"), {}))
                out.update({v: words[at] for at, v in _sentences(e).items() if at in words and words[at] != v and " " in v})
    return out


def write_texts(commit, version, check):
    """The block "texts" of the file: one line for each version, the way of the other blocks."""
    with io.open(PATH, encoding="utf-8", newline="") as f:
        text = f.read()
    nl = "\r\n" if "\r\n" in text else "\n"
    rows, head = texts_changed(commit), ' "texts": {' + nl
    line = '  "%s": %s' % (version, json.dumps(rows, ensure_ascii=False))
    if check:
        return line in text or not rows
    if head not in text:
        end = text.rindex("}")
        text = text[:end].rstrip() + "," + nl + head + line + nl + " }" + nl + text[end:]
    else:
        at = text.index(head) + len(head)
        first = text[at:text.index(nl, at)]
        mine = first.startswith('  "%s": ' % version)
        text = text[:at] + line + ("," if not mine or first.endswith(",") else "") + (nl if not mine else "") + (
            text[at + len(first):] if mine else text[at:])
    json.loads(text)
    with io.open(PATH, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print("%d sentences" % len(rows))
    return True


def main(commit, version, check=False):
    if not write_texts(commit, version, check):
        print("texts NOT written")
        return 1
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
        head = ' "classes": {' + nl            # package 93: a new version stands before the older ones
        if '  "%s": ' % version in text[text.index(head):text.index(nl + " }", text.index(head))]:
            sys.exit("the block of classes has another content: edit the tool")
        text = text.replace(head, head + block + "," + nl)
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
