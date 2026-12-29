"""The look of the window (package 67): which theme is shown now and the tokens of the window, for one main window.

system_dark(win) -> True / False / None: the system mode (win._system_dark set by tests, else Qt).
system_contrast(win) -> None, or the five system colours while Windows runs a contrast theme (tests set
    win._system_contrast); then system_contrast.build replaces every theme, the user's own ones too.
theme(win), fonts(win, theme), tokens(win) -> the flat tokens (scale, density, fonts applied), style(win) -> the QSS.
watch(win), palette_changed(win): the system mode and a contrast theme change the window live.
"""
import ctypes

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFontDatabase, QGuiApplication, QPalette

from wp.ui import auto_scale as asc
from wp.ui import skins
from wp.theme import qss
from wp.theme import system_contrast as sysc
from wp.theme import themes

SPI_GETHIGHCONTRAST, HCF_HIGHCONTRASTON = 0x0042, 0x0001       # the Windows API
ROLES = {"window": (QPalette.Active, QPalette.Window), "text": (QPalette.Active, QPalette.WindowText),
         "highlight": (QPalette.Active, QPalette.Highlight),
         "highlight_text": (QPalette.Active, QPalette.HighlightedText),
         "disabled": (QPalette.Disabled, QPalette.WindowText)}


class _HighContrast(ctypes.Structure):
    """HIGHCONTRASTW of the Windows API."""
    _fields_ = [("cbSize", ctypes.c_uint), ("dwFlags", ctypes.c_uint), ("lpszDefaultScheme", ctypes.c_void_p)]


def high_contrast():
    """Windows: is a contrast theme on (SystemParametersInfo SPI_GETHIGHCONTRAST)? Elsewhere False. (The Qt object
    styleHints().accessibility() is deleted under PySide6 6.12 after the first use, so it is not used.)"""
    if not hasattr(ctypes, "windll"):
        return False
    info = _HighContrast(ctypes.sizeof(_HighContrast), 0, None)
    ok = ctypes.windll.user32.SystemParametersInfoW(SPI_GETHIGHCONTRAST, info.cbSize, ctypes.byref(info), 0)
    return bool(ok) and bool(info.dwFlags & HCF_HIGHCONTRASTON)


def system_dark(win):
    if win._system_dark is not None:
        return win._system_dark
    hints = QGuiApplication.styleHints()
    scheme = hints.colorScheme() if hasattr(hints, "colorScheme") else None
    return {Qt.ColorScheme.Dark: True, Qt.ColorScheme.Light: False}.get(scheme)


def palette_colors(palette):
    return {k: palette.color(*role).name() for k, role in ROLES.items()}


def system_contrast(win):
    if win._system_contrast is not None:
        return win._system_contrast or None
    if not high_contrast():
        return None
    return palette_colors(QGuiApplication.palette())


def theme(win):
    own = win.session.theme(system_dark(win))
    system = system_contrast(win)
    if system is None:
        return own
    return sysc.build(dict(own, colors=qss.all_colors(own, qss.fallback_of(own))), system)


def over_game(win, shown, opacity=None):
    """The theme of Lite and of the wheels (package 97): the colours a skin gives for glass over the game; opacity = percent of the plates."""
    if not shown.get("skin"):
        return shown
    out = themes.over_game(shown)
    alpha = round(255 * (float(opacity or shown["overlay_opacity"]) / 100))
    out["colors"] = dict(out["colors"], overlay_on="1", background_overlay=out["colors"]["background_overlay"][:7] + "%02x" % alpha)
    return out


def fonts(win, shown, size=None):
    """The app font settings (package 33): family, numbers family, body size (or the tried `size`); not installed ->
    fallback."""
    s = win.session
    if shown.get("skin"):
        skins.fonts()
    return qss.fonts(shown, s.setting("font_family"), s.setting("font_family_numbers"), size or s.setting("font_size"),
                     QFontDatabase.families(), QFontDatabase.systemFont(QFontDatabase.GeneralFont).family())


def _args(win, shown, size=None, scale=None):
    """scale: the one of the setting ui_scale, or the own one of the Lite mode (package 75)."""
    s = win.session
    return dict(scale=float(scale or asc.number(s)), fonts=fonts(win, shown, size), density=s.setting("density"))


def tokens(win, shown=None, size=None, scale=None):
    shown = theme(win) if shown is None else shown
    return qss.scaled(shown, **_args(win, shown, size, scale))


def style(win, shown=None, size=None, scale=None):
    shown = theme(win) if shown is None else shown
    return qss.build_qss(shown, **_args(win, shown, size, scale))


def watch(win):
    hints = QGuiApplication.styleHints()
    if hasattr(hints, "colorSchemeChanged"):
        hints.colorSchemeChanged.connect(lambda *_: win.apply_settings())


def palette_changed(win):
    """The application palette changed: only a contrast theme switched on, off or recoloured restyles the window."""
    now = system_contrast(win)
    if now != win.contrast_shown:
        QTimer.singleShot(0, win.apply_settings)
