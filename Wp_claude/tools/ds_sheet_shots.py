"""Package 66, part B: the pictures of the REAL read-only character sheet (wp/ui/sheet_window.py), the whole page at
900 px, the dark theme: Klementin, the warrior, the heavy character of tools/demo_characters.py.
python Wp_claude/tools/ds_sheet_shots.py  -> Wp_claude/tests/ui_shots/ds_sheet_<case>.png (shown in UI/WIREFRAMES.md)
"""
import os
import sys
import tempfile

import ds_wireframes as dw

import demo_characters
from wp.app.session import Session
from wp.ui.sheet_window import FRAME_W, MAX_W, open_sheet
from wp.ui.window import MainWindow

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tests", "core"))
import wp_tmp  # noqa: E402,F401  one place for the temporary folders

CASES = ("clementine", "warrior", "heavy")


def open_for(ch, folder, cid):
    """(main window, sheet) of one character in a temp user folder, Russian, dark."""
    app = dw.app()
    s = Session(os.path.join(folder, cid, "characters"), os.path.join(folder, cid, "settings"))
    win = MainWindow(s, quiet=True, system_dark=True)
    win.set_setting("language", "ru")
    s.character = ch
    win.refresh_all()
    win.retranslate()
    dlg = open_sheet(win)
    app.processEvents()
    return win, dlg


def whole_page(dlg):
    """The page as it is when the window is tall enough for all of it."""
    dlg.ensurePolished()
    dlg.resize(MAX_W + 2 * FRAME_W, dlg.page.sizeHint().height())
    dlg.show()
    dw.app().processEvents()
    dlg.resize(MAX_W + 2 * FRAME_W, dlg.page.heightForWidth(MAX_W) if dlg.page.hasHeightForWidth()
               else dlg.page.sizeHint().height())
    dw.app().processEvents()
    dlg.page.setFixedWidth(MAX_W)
    dw.app().processEvents()
    return dlg.page.grab()


def main():
    cases = dict(demo_characters.CASES)
    with tempfile.TemporaryDirectory() as folder:
        for cid in CASES:
            win, dlg = open_for(cases[cid](), folder, cid)
            pm = whole_page(dlg)
            print(dw.save(pm, "ds_sheet_%s.png" % cid), pm.width(), pm.height())
            dlg.close()
            win.hide()
    return 0


if __name__ == "__main__":
    sys.exit(main())
