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
    return tuple(themes.SCHEMA["colors"])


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
