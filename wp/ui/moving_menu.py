"""The small arrow beside "Movement" (package 87A2 D1): the ways of moving with their actions; under them the ones that are
only words, each with a small button "+1 movement"."""
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QWidget, QWidgetAction

from wp.app import moving_rows as mr
from wp.ui import components as cp

WORDS = 300                            # px: the width of a text of the list


def press(run, tr, wid):
    return run("move", **mr.params(tr, wid))


def fill(menu, tr, session, run):
    """{id: the action} of the list; a row of words is a widget: {id: its button}."""
    acts, words = {}, []
    for row in mr.rows(session, tr):
        if row["only_text"]:
            words.append(row)
            continue
        a = acts[row["id"]] = menu.addAction(mr.line(tr, row))
        a.setToolTip(mr.tip(tr, row))
        a.triggered.connect(lambda _=False, w=row["id"]: press(run, tr, w))
    menu.addSeparator()
    for row in words:
        place, inner = QWidgetAction(menu), QWidget()
        lay = QHBoxLayout(inner)
        label = QLabel("%s: %s" % (row["name"], row["text"]))
        label.setWordWrap(True)
        label.setFixedWidth(WORDS)
        b = acts[row["id"]] = cp.kind(QPushButton(tr("moving.add")), "segment")
        b.setToolTip(tr("moving.add_tip"))
        b.clicked.connect(lambda _=False, w=row["id"]: (menu.close(), press(run, tr, w)))
        lay.addWidget(label, 1)
        lay.addWidget(b)
        place.setDefaultWidget(inner)
        menu.addAction(place)
    return acts
