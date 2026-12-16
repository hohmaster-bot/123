"""The statuses block and the combat tab without Qt (package 34 part 2): pure functions, tested without PySide6.

next_square(squares) -> the number the next spend takes: the SMALLEST free one (the core spends smallest first);
    None when every square is spent.
grid_shape(cells, columns, lo, hi) -> (cells, columns, rows): the quick grid size clamped to lo..hi (UI_WISHES 9:
    default 8, 4-16); columns at least 1 and at most cells.
tab_list(item, default) -> the tab ids of the tab bar (the layout item's own "tabs" or the default data).
"""


def next_square(squares):
    free = [n for n, spent in squares if not spent]
    return min(free) if free else None


def grid_shape(cells, columns, lo, hi):
    n = max(lo, min(hi, int(cells or lo)))
    cols = max(1, min(n, int(columns or 1)))
    rows = (n + cols - 1) // cols
    return n, cols, rows


def tab_list(item, default):
    return list((item or {}).get("tabs") or default)
