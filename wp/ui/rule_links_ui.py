"""Package 61 (owner answer 9): the buttons of the owner's rule documents on a tab (wp/app/rule_links.py). A click
opens the address in the browser (QDesktopServices); the hover names the address. The title is the owner's data."""
from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QPushButton

from wp.app import rule_links as rl

URL = "rule_url"                       # the button property with the address (tests read it)


def open_url(url):
    """Open the address in the system browser (tests replace this function)."""
    return QDesktopServices.openUrl(QUrl(url))


def add_buttons(layout, tab):
    """One small button per link of the tab, added to the layout; returns them."""
    out = []
    for link in rl.links_for(tab):
        b = QPushButton(link.title)
        b.setObjectName("small")
        b.setProperty(URL, link.url)
        b.clicked.connect(lambda _=False, u=link.url: open_url(u))
        layout.addWidget(b)
        out.append(b)
    return out


def retranslate(buttons, tr):
    for b in buttons:
        b.setToolTip(tr("rule_links.tip", url=b.property(URL)))
