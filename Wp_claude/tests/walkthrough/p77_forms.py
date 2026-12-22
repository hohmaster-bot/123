"""Package 77 B: every entry of the shipped catalog is opened in its form and "saved" with nothing typed: nothing may change. Found this
way: a class got a BAB growth, a ready pack another ability of the same name, a pool another rest. Not in run_all (about 10 minutes);
the found entries and the forms of the sheet are in tests/ui/test_p77d.py.
Run: python Wp_claude/tests/walkthrough/p77_forms.py [kind ...]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "ui"))

import _p74_kit as kit  # noqa: E402
from PySide6.QtCore import QEvent  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402
from wp.app import forms, ui_data  # noqa: E402
from wp.catalog import catalog_index as ci  # noqa: E402
from wp.ui.form_dialog import open_form  # noqa: E402


def main(kinds):
    s, w, _p = kit.hero("forms")
    s.set_editor_mode(True)
    total = bad = 0
    for kind in kinds or ui_data.catalog_kinds():
        found, n = {}, 0
        for row in ci.rows(s.catalog(kind)):
            n += 1
            d = open_form(w, "catalog:" + kind, row[0])
            try:
                todo = forms.plan(s, "catalog:" + kind, d.raws(), row[0])
            except forms.FormError as e:
                todo = [str(e)]
            d.deleteLater()
            QApplication.sendPostedEvents(None, QEvent.DeferredDelete)
            if todo:
                found[row[0]] = str(todo[0])[:300]
        total, bad = total + n, bad + len(found)
        print(kind, "entries", n, "change by themselves", len(found), list(found.items())[:4], flush=True)
    print("entries", total, "change by themselves", bad)


if __name__ == "__main__":
    main(sys.argv[1:])
