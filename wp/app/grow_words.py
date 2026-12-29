"""A number that grows, in words (package 99, ergo/ux3_prompt.txt stage 4 point 6). The stored text is an ordinary formula:
steps "from level N so much" = at(level, ...); each "+1 for every N BAB" = 1 + bab / 4. Qt-free.

read(text) -> ("steps", ((level, value), ...)), ("each", base, variable, n), or None: the formula stays a text.
steps(rows) / each(base, variable, n) -> the formula."""
import re

STEPS, EACH = "steps", "each"
VARIABLES = ("level", "bab", "professionalism", "max_circle")
_AT = re.compile(r"^\s*at\(\s*level\s*,([\s\d,+-]+)\)\s*$")
_EACH = re.compile(r"^\s*(?:([+-]?\d+)\s*\+\s*)?(%s)\s*(?:/\s*(\d+))?\s*$" % "|".join(VARIABLES))


def read(text):
    found = _AT.match(str(text or ""))
    if found:
        try:
            values = [int(x) for x in found.group(1).split(",")]
        except ValueError:
            return None
        rows = tuple((i + 1, v) for i, v in enumerate(values) if i == 0 or v != values[i - 1])
        return (STEPS, rows) if steps(rows, len(values)) == steps_text(values) else None
    found = _EACH.match(str(text or ""))
    if found:
        base, variable, n = found.groups()
        return EACH, int(base or 0), variable, int(n or 1)
    return None


def steps_text(values):
    return "at(level, %s)" % ", ".join(str(v) for v in values)


def steps(rows, length=0):
    """((level, value), ...) -> the formula; before the first level the number is 0; length = levels at least written."""
    rows = sorted({int(a): int(v) for a, v in rows}.items())
    if not rows:
        return "0"
    last, out = max(rows[-1][0], length), []
    for level in range(1, last + 1):
        out.append(next((v for a, v in reversed(rows) if a <= level), 0))
    return steps_text(out)


def each(base, variable, n):
    tail = variable if n <= 1 else "%s / %d" % (variable, n)
    return "%d + %s" % (base, tail) if base else tail


def words(tr, text):
    """The formula as a player reads it, or the text itself."""
    found = read(text)
    if found is None:
        return str(text)
    if found[0] == STEPS:
        return ", ".join(tr("grow.from", level=a, n="%+d" % v) for a, v in found[1])
    _kind, base, variable, n = found
    return (("%+d, " % base) if base else "") + tr("grow.each", n=n, what=tr("grow.var." + variable))
