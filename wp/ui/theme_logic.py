"""The theme editor and the background picture without Qt (package 35 P3, ROADMAP step 1b; UI_WISHES "Classic screen
v2" point 16). Pure functions, tested without PySide6.

color_tokens() -> every colour token of the theme schema (the editor lists them all: every screen colour is a token).
editable(tid, shipped_ids) -> False for the three shipped themes (they stay untouched: copy one to edit it).
contrast_rows(theme) -> ((fg, bg, ratio, the needed ratio, ok, element), ...) for the real token pairs (WCAG 2).
dim_alpha(dim) -> the alpha 0..255 of the black dimming over the background picture for the app setting
    background_dim 0..100 (round half up).
background_qss(theme, readable) -> extra QSS rules while a background picture is shown: the blocks and strips get
    the token background_overlay (with alpha) behind them when "keep numbers readable" is on; "" otherwise.
"""
from wp.theme import qss
from wp.theme import themes

ALPHA_MAX = 255                        # an 8-bit alpha channel (not a game rule)
PCT = 100                              # background_dim is a percent
ROUND_HALF = 0.5


def color_tokens():
    """The colours every theme gives, then those it may leave out (they come from its own other ones; package 97)."""
    every = tuple(themes.SCHEMA["colors"])
    return every + tuple(t for t in themes.SCHEMA["derived"] if t not in every)


def colors(session, tid):
    """The colours of one style, for its small sample."""
    entry = themes._current(session.themes, tid)[0]
    return themes.complete(entry)["colors"]


def names(tr, rows):
    """((the words of the group, ((id, name), ...)), ...): the one list of styles (package 97), for every place that offers them."""
    def name(r):
        said = tr("theme." + r[0])
        return said if said != "theme." + r[0] else (r[1] or r[0])
    return tuple((tr("theme.group." + g), tuple((r[0], name(r)) for r in found)) for g, found in themes.groups(rows))


def fill(box, tr, rows):
    """A list to choose from: the words of a group cannot be chosen."""
    for head, found in names(tr, rows):
        box.addItem(head, "")
        box.model().item(box.count() - 1).setEnabled(False)
        for tid, name in found:
            box.addItem(name, tid)


def editable(tid, shipped_ids):
    return tid not in tuple(shipped_ids)


def contrast_rows(theme):
    return themes.contrast_rows(theme)


def warning_lines(tr, theme):
    """Package 67: one line per element that is hard to read in this theme (named, never a token), its worst pair:
    "Hard to read: <element> (2.9, needs 4.5)"."""
    worst = {}
    for fg, bg, ratio, need, ok, element in contrast_rows(theme):
        if not ok and (element not in worst or ratio < worst[element][0]):
            worst[element] = (ratio, need, fg, bg)
    return tuple(tr("theme_editor.low_contrast", element=tr("contrast." + e), ratio=r, need=n, fg=fg, bg=bg)
                 for e, (r, n, fg, bg) in worst.items())


def dim_alpha(dim):
    d = max(0, min(PCT, int(dim)))
    return int(d * ALPHA_MAX / float(PCT) + ROUND_HALF)


def background_qss(theme, readable):
    if not readable:
        return ""
    color = qss.qt_color((theme.get("colors") or {}).get("background_overlay", ""))
    return "QFrame#block, QFrame#strip {\n    background-color: %s;\n}\n" % color
