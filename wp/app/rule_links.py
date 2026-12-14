"""Package 61 (owner answer 9, 2026-12-10): the links to the owner's rule documents (data/rule_links.json, a list the
owner edits: tab -> title -> url). The program only shows them as buttons and opens them in the browser; it reads
nothing from the documents. A broken entry (no tab, no title, an address that is not http / https) is skipped, a
broken file gives no links: warn, never block. No Qt here.

- load(path=DATA) -> tuple of Link(tab, title, url), in the file order.
- links_for(tab, path=DATA) -> the links of one tab.
"""
import io
import json
import os
from collections import namedtuple

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "rule_links.json")
SCHEMES = ("http://", "https://")

Link = namedtuple("Link", "tab title url")


def _link(raw):
    if not isinstance(raw, dict):
        return None
    tab, title, url = (str(raw.get(k, "") or "").strip() for k in ("tab", "title", "url"))
    if not tab or not title or not url.lower().startswith(SCHEMES):
        return None
    return Link(tab, title, url)


def load(path=DATA):
    try:
        with io.open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return ()
    raw = data.get("links") if isinstance(data, dict) else None
    if not isinstance(raw, list):
        return ()
    return tuple(x for x in (_link(r) for r in raw) if x is not None)


def links_for(tab, path=DATA):
    return tuple(x for x in load(path) if x.tab == tab)
