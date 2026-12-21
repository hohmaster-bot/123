"""The statuses block and the combat tab without Qt (package 34 part 2): pure functions, tested without PySide6.

next_square(squares) -> the number the next spend takes: the SMALLEST free one (the core spends smallest first);
    None when every square is spent.
tab_list(item, default) -> the tab ids of the tab bar (the layout item's own "tabs" or the default data).
"""


def next_square(squares):
    free = [n for n, spent in squares if not spent]
    return min(free) if free else None


def tab_list(item, default):
    return list((item or {}).get("tabs") or default)
