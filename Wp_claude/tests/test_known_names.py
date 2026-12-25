"""Every name a module uses exists (package 87B, "wider than the fault": a missing import broke the right button of every
attack and only the press of it told; the module itself loaded well). Checks every .py of wp/, tests and tools by the symbol
tables of Python. Run: python Wp_claude/tests/test_known_names.py   (exit 1 if a name is unknown)"""
import builtins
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


if __name__ == "__main__":
    found = [x for path in py_files() for x in unknown(path)]
    print("| id | source | expected | got | status |")
    print("|---|---|---|---|---|")
    print("| names | every name a module uses exists | [] | %s | %s |" % (found[:10], "FAIL" if found else "PASS"))
    sys.exit(1 if found else 0)
