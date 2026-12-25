"""Every name a module uses exists (package 87B, "wider than the fault": a missing import broke the right button of every
attack and only the press of it told; the module itself loaded well). Checks every .py of wp/, tests and tools by the symbol
tables of Python. Package 87C: also what is read FROM a module of the program (press_ask.prc.HIT) exists there. Run: python Wp_claude/tests/test_known_names.py   (exit 1 if a name is unknown)"""
import ast
import builtins
import importlib
import os
import symtable
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from test_ascii_code import REPO, py_files  # noqa: E402

OWN = ("__file__", "__doc__", "__name__", "__path__")


def unknown(path):
    with open(path, encoding="utf-8") as f:
        src = f.read()
    if "import *" in src:
        return []
    table, out = symtable.symtable(src, path, "exec"), []
    top = {s.get_name() for s in table.get_symbols() if s.is_assigned() or s.is_imported() or s.is_namespace()}

    def look(t):
        for s in t.get_symbols():
            name = s.get_name()
            if s.is_referenced() and (s.is_global() or t is table) and name not in top and name not in OWN \
                    and not hasattr(builtins, name) and "global " + name not in src:
                out.append("%s: %s (in %s)" % (os.path.relpath(path, REPO), name, t.get_name()))
        for child in t.get_children():
            look(child)
    look(table)
    return out


def missing(path):
    """What a module of wp/ reads from another module of wp/ and is not there: "mod.name", "mod.other.name"."""
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    mods, out, two = {}, [], set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "wp":
            for a in node.names:
                got = getattr(importlib.import_module(node.module), a.name, None)
                if got is None:
                    try:
                        got = importlib.import_module(node.module + "." + a.name)
                    except ImportError:
                        out.append("%s: %s.%s" % (os.path.relpath(path, REPO), node.module, a.name))
                key = a.asname or a.name
                if isinstance(got, type(os)):
                    if mods.setdefault(key, got) is not got:
                        two.add(key)               # one short name for two modules in different functions: not looked at
    changed = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)} | \
        {a.arg for a in ast.walk(tree) if isinstance(a, ast.arg)}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Attribute):
            continue
        chain = [node.attr]
        at = node.value
        while isinstance(at, ast.Attribute):
            chain.insert(0, at.attr)
            at = at.value
        if not isinstance(at, ast.Name) or at.id not in mods or at.id in changed or at.id in two:
            continue
        here = mods[at.id]
        for name in chain:
            if not isinstance(here, type(os)):
                break
            if not hasattr(here, name):
                out.append("%s:%d %s.%s" % (os.path.relpath(path, REPO), node.lineno, at.id, ".".join(chain)))
                break
            here = getattr(here, name)
    return sorted(set(out))


def program_files():
    return [p for p in py_files() if os.path.relpath(p, REPO).split(os.sep)[0] == "wp"]


if __name__ == "__main__":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    sys.path.insert(0, REPO)
    found = [x for path in py_files() for x in unknown(path)] + [x for path in program_files() for x in missing(path)]
    print("| id | source | expected | got | status |")
    print("|---|---|---|---|---|")
    print("| names | every name a module uses exists | [] | %s | %s |" % (found[:10], "FAIL" if found else "PASS"))
    sys.exit(1 if found else 0)
