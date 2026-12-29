"""What the windows of the Lite mode need of its settings (packages 75 D, 76 B): the words of wp/settings/lite.py, where the
commands and the checks are, and the names of the pages and the panels. wp/ui reads them through the application layer (D25)."""
from wp.settings import lite as _lite
from wp.settings.lite import (ATTACKS, BAR, BLOCKS, DEFENSE, DOLL, FIGHT, KINDS, LIFE, MODE, PILL, QUICK,  # noqa: F401
                              RESOURCES, SHARED, SKILLS, STATUSES, TABS, place)

NAMED = {"narrative": "lite.panel.narrative", BAR: "lite.bar", PILL: "layout.lite.pill"}


SPELL_PAGE = "spells"                  # package 80: the shipped fourth page, there for a character who has spells


def pages(session):
    """The pages of now; the shipped page of the spells stays away from a character without any (the editor mode shows it)."""
    ch = session.character
    none = not (ch is not None and ch.spells) and not session.editor_mode
    every = _lite.pages(session.profile(MODE))
    shown = tuple(p for p in every if not (none and p["id"] == SPELL_PAGE))
    return shown or tuple(every)        # never no page at all (the others removed, no spell yet)


def untouched(session):
    """The player never changed the pages, the places or the look of Lite (package 96: then he gets the new one)."""
    prof = session.profile(MODE)
    shipped = [(p["id"], "", tuple(p["panels"])) for p in _lite._shipped()]
    mine = [(p["id"], str(p.get("name") or ""), tuple(p["panels"])) for p in _lite.pages(prof)]
    return mine == shipped and not [k for k in prof.get("plates") or () if "@" not in k]      # "@" = a part of the new Lite, moved by hand


def page_name(tr, page):
    if page.get("name"):
        return page["name"]
    key, n = _lite.name_key(page)
    return tr(key, n=n)


def kind_name(tr, kind):
    """A panel in words: a block of the main window, or the name of its tab."""
    if kind not in KINDS and kind not in NAMED:
        return tr("quick.unknown")
    return tr(NAMED.get(kind) or ("lite.panel." if kind in BLOCKS else "tab.") + kind)


def with_kind(session, kind, now=""):
    """The page to open for a panel: the one shown now if it is there, else the first page with it; None = no page."""
    got = [p for p in pages(session) if kind in p["panels"]]
    return next((p for p in got if p["id"] == now), got[0] if got else None)


def moved(kinds, kind, step):
    """The kinds with one of them some places up (below 0) or down."""
    out = list(kinds)
    at = out.index(kind)
    out.insert(max(0, min(len(out) - 1, at + step)), out.pop(at))
    return out
