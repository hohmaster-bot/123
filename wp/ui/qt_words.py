"""Package 77: the words Qt itself writes (Yes / No / OK / Cancel of the questions, the menu of a text field: Copy, Paste ...) in the
language of the program: the translation file that comes with PySide6, else (no file) they stay English."""
from PySide6.QtCore import QCoreApplication, QLibraryInfo, QTranslator

_now = {}                                  # {"lang", "translator"} of this process


def install(lang):
    app = QCoreApplication.instance()
    if app is None or _now.get("lang") == lang:
        return
    old = _now.pop("translator", None)
    if old is not None:
        app.removeTranslator(old)
    _now["lang"] = lang
    t = QTranslator(app)
    if t.load("qtbase_" + lang, QLibraryInfo.path(QLibraryInfo.TranslationsPath)):
        app.installTranslator(t)
        _now["translator"] = t
