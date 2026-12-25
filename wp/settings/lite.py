"""The Lite mode in the settings (packages 75 D and 76 B, UI/DESIGN_SYSTEM.md 9): everything here is the active lite layout
profile, so it belongs to the design profile (wp/settings/designs.py). The keys do not: wp/settings/keys.py.

pages = [{"id", "name", "panels"}]: panels = the kinds of KINDS the page shows, in their order. name "" = the name of the program
(name_key). BLOCKS = blocks of the main window, TABS = its tab pages. A kind stands on a page once.
plates = {place id: [x, y, width, height]}, px from the corner of the free area of the main screen; height 0 = by the content; a
place id = "<page id>/<kind>" (place), the quick access panel, the bar and the pill have one place for all pages (SHARED). A plate
that is not there stands where wp/ui/lite_places.py puts it. scale = the scale of Lite in percent. opacity = the plate in
percent; without it: overlay_opacity of the theme.

Commands: lite_page_add, lite_page_rename, lite_page_move, lite_page_remove (one page always stays), lite_panels (what a page
shows and in what order), lite_place, lite_place_reset."""
from functools import lru_cache

from wp.commands.base import CommandError
from wp.settings import keys as ky
from wp.settings import schema as sch
from wp.settings import settings_cmds as sc
from wp.settings import store as st

MODE = "lite"
LIFE, FIGHT, STATUSES, QUICK, ATTACKS, DEFENSE, RESOURCES = "life", "fight", "statuses", "quick", "attacks", "defense", "resources"
SKILLS, DOLL = "skills", "doll"
BLOCKS = (LIFE, FIGHT, STATUSES, QUICK, ATTACKS, DEFENSE, "parameters", RESOURCES, "favorites", "reminders")
TABS = (SKILLS, DOLL, "inventory", "pouch", "spells", "rest", "narrative", "abilities", "feats", "class", "race", "base",
        "training", "injuries", "drives", "journal", "summons")
KINDS = BLOCKS + TABS
BAR, PILL = "bar", "pill"
SHARED = (QUICK, BAR, PILL)
NEW = "page_%d"                        # the ids of the pages the player adds


@lru_cache(maxsize=1)
def _shipped():
    return tuple(st._shipped_profiles()[MODE][0]["pages"])


def place(page, kind):
    """The id of the place of a kind on a page."""
    return kind if kind in SHARED else "%s/%s" % (page["id"], kind)


def _good(p):
    return isinstance(p.get("panels"), (list, tuple)) and bool(p.get("id"))


def pages(prof):
    """The pages of a lite profile; a record without panels is not a page, without any page: the shipped ones."""
    got = tuple(p for p in prof.get("pages", ()) if _good(p))
    return got or _shipped()


def name_key(page):
    """(text id, its number) of a page without a name of its own: a shipped page is called after what it shows."""
    if any(p["id"] == page["id"] for p in _shipped()):
        return "tab." + page["id"], 0
    number = page["id"].rsplit("_", 1)[-1]
    return "lite.page_n", int(number) if number.isdecimal() else 1


def _save(app, **fields):
    prof = dict(st.profile(app, MODE), **fields)
    return sc.SettingsResult(sc._with_profile(app, MODE, st.freeze(prof)), {"id": prof["id"]})


def _pages(app):
    return [dict(p) for p in pages(st.profile(app, MODE))]


def _page(rows, pid):
    p = next((x for x in rows if x["id"] == pid), None)
    if p is None:
        raise CommandError("no page %r" % (pid,), "no_lite_page", values=(pid,))
    return p


def _kinds(panels, kept=()):
    """Every kind once, in this order; `kept` = the ones the page has already, of a newer version too (A7)."""
    bad = next((k for k in panels if k not in KINDS and k not in kept), None)
    if bad is not None:
        raise CommandError("no panel kind %r" % (bad,), "not_allowed", values=(bad,), allowed=KINDS)
    return tuple(dict.fromkeys(panels))


def _known_elsewhere(app, pid):
    """Does another design have a page of this id (its key is for that one too)?"""
    return any(pid in [p["id"] for p in pages((d.get("content") or {}).get(MODE) or {})] for d in app.designs
               if d["id"] != app.design)


@sc.settings_command
def lite_page_add(app, name="", panels=(QUICK,)):
    rows, n = _pages(app), 1
    while NEW % n in [p["id"] for p in rows]:
        n += 1
    r = _save(app, pages=rows + [{"id": NEW % n, "name": str(name).strip(), "panels": _kinds(panels)}])
    r.info["id"] = NEW % n
    return r


@sc.settings_command
def lite_page_rename(app, pid="", name=""):
    """"" = the name of the program again."""
    rows = _pages(app)
    _page(rows, pid)["name"] = str(name).strip()
    return _save(app, pages=rows)


@sc.settings_command
def lite_page_move(app, pid="", step=0):
    """The page some places to the left (below 0) or to the right."""
    rows = _pages(app)
    p = _page(rows, pid)
    at = rows.index(p)
    rows.insert(max(0, min(len(rows) - 1, at + int(step))), rows.pop(at))
    return _save(app, pages=rows)


@sc.settings_command
def lite_page_remove(app, pid=""):
    rows = _pages(app)
    _page(rows, pid)
    if len(rows) == 1:
        raise CommandError("the last page stays", "last_page", values=(pid,))
    plates = {k: v for k, v in st.profile(app, MODE).get("plates", {}).items() if not k.startswith(pid + "/")}
    r = _save(app, pages=[p for p in rows if p["id"] != pid], plates=plates)
    return r if _known_elsewhere(app, pid) else sc.SettingsResult(ky.without(r.state, ky.PAGE + pid), r.info)


@sc.settings_command
def lite_panels(app, pid="", panels=()):
    """What the page shows, in this order; a panel that is gone leaves no place behind."""
    rows = _pages(app)
    p = _page(rows, pid)
    p["panels"] = _kinds(panels, p["panels"])
    gone = {place(p, k) for k in KINDS if k not in p["panels"]} - set(SHARED)
    return _save(app, pages=rows, plates={k: v for k, v in st.profile(app, MODE).get("plates", {}).items() if k not in gone})


@sc.settings_command
def lite_place(app, plate="", rect=()):
    """A plate dropped (or its numbers typed) in the editor mode."""
    bad = sch.check_value({"type": "rect"}, rect)
    if bad:
        sc.refuse(bad)
    return _save(app, plates=dict(st.profile(app, MODE).get("plates", {}), **{str(plate): [int(v) for v in rect]}))


@sc.settings_command
def lite_place_reset(app, plate=""):
    """One plate ("" = all of them) where the program puts it."""
    plates = {k: v for k, v in st.profile(app, MODE).get("plates", {}).items() if plate and k != plate}
    return _save(app, plates=plates)
