"""Qt-free logic of the dialogs and the tab bar (package 35 P1), tested without PySide6.

visible_rows(rows, show_all) -> the source rows the Sources dialog shows: by default the rows whose value is 0 are
    hidden (owner review 3); show_all shows every row.
show_all_start(saved, editor) -> the first state of the "show all" toggle: ON in the editor mode, else the saved one.
fit_size(content, saved, screen) -> (w, h) of a dialog: the size the owner dragged it to (saved) or the size of its
    content, never larger than the screen (owner review 4).
flow_rows(widths, avail, gap) -> rows of item indexes: the items flow onto further rows when the width is short.
pinned_rows(count, rows) -> rows of item indexes for a pinned tab bar: exactly `rows` rows (0 = automatic).
"""


def visible_rows(rows, show_all):
    """The rows shown: the zero rows hidden unless show all; package 63 (owner Q449): when EVERY row is 0 the zero
    parts are shown (the formula), never an empty table."""
    shown = [r for r in rows if show_all or int(r.get("value", 0)) != 0]
    return shown if shown else list(rows)


def show_all_start(saved, editor):
    return True if editor else bool(saved)


def fit_size(content, saved, screen):
    w, h = (int(v) for v in (saved or content))
    sw, sh = (int(v) for v in screen)
    return max(1, min(w, sw)), max(1, min(h, sh))


def flow_rows(widths, avail, gap):
    rows, row, used = [], [], 0
    for i, w in enumerate(widths):
        need = w if not row else used + gap + w
        if row and need > avail:
            rows.append(row)
            row, need = [], w
        row.append(i)
        used = need
    if row:
        rows.append(row)
    return rows


def pinned_rows(count, rows):
    """Full rows first (13 in 3 -> 5 + 5 + 3, owner review 5); when that gives fewer rows than pinned, the rows are
    balanced so the number is exact (package 62: 16 tabs pinned to 5 rows were 4 rows of 4)."""
    if rows <= 0 or count <= 0:
        return []
    n = min(rows, count)
    per = -(-count // n)
    full = [list(range(i, min(count, i + per))) for i in range(0, count, per)]
    if len(full) == n:
        return full
    per, extra = divmod(count, n)
    out, i = [], 0
    for r in range(n):
        size = per + (1 if r < extra else 0)
        out.append(list(range(i, i + size)))
        i += size
    return out
