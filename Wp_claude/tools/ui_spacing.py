"""Package 67 (UI/DESIGN_ADDENDUM_1.md item 6): the paddings and gaps of wp/ui that are plain numbers instead of the
tokens space_1 ... space_8 of the style sheet. A LIST only (the owner: enforcing is stage 4): exit code 0 always.
    python Wp_claude/tools/ui_spacing.py [--list]
A violation = a call of CALLS in wp/ui/*.py with a number that is not 0: a literal or a constant of the module.
"""
import ast
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UI = os.path.join(ROOT, "wp", "ui")
CALLS = ("setContentsMargins", "setSpacing", "setHorizontalSpacing", "setVerticalSpacing", "addSpacing", "setMargin",
         "FlowLayout")


def constants(tree):
    """NAME = 4 and A, B = 4, 2 of the module: {name: number}."""
    out = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        for target in node.targets:
            names = target.elts if isinstance(target, ast.Tuple) else [target]
            values = node.value.elts if isinstance(node.value, ast.Tuple) else [node.value]
            for n, v in zip(names, values):
                if isinstance(n, ast.Name) and isinstance(v, ast.Constant) and isinstance(v.value, (int, float)):
                    out[n.id] = v.value
    return out


def found(text):
    """((line, call, numbers), ...) of one module text."""
    tree = ast.parse(text)
    known, out = constants(tree), []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = getattr(node.func, "attr", getattr(node.func, "id", ""))
        if name not in CALLS:
            continue
        numbers = []
        for a in list(node.args) + [k.value for k in node.keywords]:
            v = a.value if isinstance(a, ast.Constant) else known.get(getattr(a, "id", None))
            if isinstance(v, (int, float)) and not isinstance(v, bool) and v:
                numbers.append(v)
        if numbers:
            out.append((node.lineno, name, tuple(numbers)))
    return tuple(sorted(out))


def violations(folder=UI):
    """((file, line, call, numbers), ...) of every module of the window."""
    out = []
    for path in sorted(glob.glob(os.path.join(folder, "*.py"))):
        with open(path, encoding="utf-8") as f:
            out += [(os.path.basename(path),) + row for row in found(f.read())]
    return tuple(out)


if __name__ == "__main__":
    rows = violations()
    if "--list" in sys.argv:
        for name, line, call, numbers in rows:
            print("wp/ui/%s:%d %s%s" % (name, line, call, numbers))
    print("paddings written as numbers: %d in %d files (report only; stage 4 moves them to space_*)" % (
        len(rows), len({r[0] for r in rows})))
