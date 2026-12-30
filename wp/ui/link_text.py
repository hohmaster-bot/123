"""Links in descriptions (package 102, A6 [OWNER]: "links in descriptions can be pressed everywhere"): a text with an address or with the words
[name](address) becomes a text whose links open in the browser; every other text stays plain. One place for all labels: dress(label)."""
import html
import re

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel

LINK = re.compile(r"\[([^\]\n]+)\]\((https?://[^\s)]+)\)|(https?://[^\s<>\"\u00bb)]+)")
END = ".,;:!?"                         # a sign behind an address belongs to the sentence


def has(text):
    return "http" in str(text) and LINK.search(str(text)) is not None


def rich(text):
    """The text as html with its links."""
    out, at, text = [], 0, str(text)
    for m in LINK.finditer(text):
        url = m.group(2) or m.group(3).rstrip(END)
        tail = "" if m.group(2) else m.group(3)[len(url):]
        out.append(html.escape(text[at:m.start()]))
        out.append('<a href="%s">%s</a>%s' % (html.escape(url, True), html.escape(m.group(1) or url), html.escape(tail)))
        at = m.end()
    return "".join(out + [html.escape(text[at:])]).replace("\n", "<br>")


def plain(text):
    """The words without the addresses in brackets (a hover, one line)."""
    return LINK.sub(lambda m: m.group(1) or m.group(3), str(text))


def open_link(url):
    from wp.ui import rule_links_ui
    return rule_links_ui.open_url(url)


def dress(label, text=None):
    """The label with the links of its text (text None: the one it has)."""
    said = label.text() if text is None else text
    if isinstance(label, QLabel) and has(said):
        label.setTextFormat(Qt.RichText)
        label.setTextInteractionFlags(Qt.LinksAccessibleByMouse | Qt.LinksAccessibleByKeyboard)
        label.setText(rich(said))
        label.linkActivated.connect(open_link)
    return label
