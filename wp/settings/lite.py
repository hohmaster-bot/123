"""The Lite mode in the settings (package 75 D, UI/DESIGN_SYSTEM.md 9): everything here is the active lite layout profile,
so it belongs to the design profile (wp/settings/designs.py).

pages = [{"id", "kind", "key"}]: what a page shows (KINDS: the fight page and the tab pages of the main window) and the
global key that opens it (F2, F3, F4 at first; "" = no key). plates = {plate id: [x, y, width, height]}, px from the corner
of the free area of the main screen; height 0 = by the content; a plate that is not there stands where layout_spec.json puts
it. scale = the scale of Lite in percent. opacity = the plate in percent; without it: overlay_opacity of the theme.
show_hotkey (fold / unfold), click_through_hotkey, exit_hotkey = the other global keys; the key that switches the modes is the
app setting "hotkeys" (toggle_mode).

Commands: lite_page_add, lite_page_set, lite_page_remove, lite_place, lite_place_reset. Two actions on one key are refused
(settings_cmds.check_hotkeys); one page always stays."""
from wp.commands.base import CommandError
from wp.settings import schema as sch
from wp.settings import settings_cmds as sc
from wp.settings import store as st

MODE = "lite"
COMBAT, SKILLS, DOLL = "combat", "skills", "doll"
KINDS = (COMBAT, SKILLS, DOLL, "spells", "abilities", "feats", "class", "race", "inventory", "pouch", "base", "training",
         "injuries", "drives", "narrative", "journal")
FOLD, THROUGH, EXIT = "show_hotkey", "click_through_hotkey", "exit_hotkey"
KEYS = (FOLD, THROUGH, EXIT)
PAGE = "page:"


def own_keys(prof):
    """[(key, "what")] of a lite profile: its three keys and the keys of its pages."""
    return [(prof[k], k) for k in KEYS if prof.get(k)] + [(p["key"], PAGE + p["id"]) for p in prof.get("pages", ())
                                                          if p.get("key")]


def _save(app, **fields):
    prof = dict(st.profile(app, MODE), **fields)
    return sc.SettingsResult(sc._checked(sc._with_profile(app, MODE, st.freeze(prof))), {"id": prof["id"]})


def _pages(app):
    return [dict(p) for p in st.profile(app, MODE).get("pages", ())]


def _check(kind, key):
    if kind not in KINDS:
        raise CommandError("no page kind %r" % (kind,), "not_allowed", values=(kind,), allowed=KINDS)
    bad = sch.check_value({"type": "hotkey"}, key)
    if bad:
        sc.refuse(bad)


def _page(pages, pid):
    p = next((x for x in pages if x["id"] == pid), None)
    if p is None:
        raise CommandError("no page %r" % (pid,), "no_lite_page", values=(pid,))
    return p


@sc.settings_command
def lite_page_add(app, kind="", key=""):
    _check(kind, key)
    pages = _pages(app)
    have, n, pid = {p["id"] for p in pages}, 1, kind
    while pid in have:
        pid, n = "%s_%d" % (kind, n), n + 1
    r = _save(app, pages=pages + [{"id": pid, "kind": kind, "key": key}])
    r.info["id"] = pid
    return r


@sc.settings_command
def lite_page_set(app, pid="", kind=None, key=None):
    pages = _pages(app)
    p = _page(pages, pid)
    p.update({k: v for k, v in (("kind", kind), ("key", key)) if v is not None})
    _check(p["kind"], p["key"])
    return _save(app, pages=pages)


@sc.settings_command
def lite_page_remove(app, pid=""):
    pages = _pages(app)
    _page(pages, pid)
    if len(pages) == 1:
        raise CommandError("the last page stays", "last_page", values=(pid,))
    return _save(app, pages=[p for p in pages if p["id"] != pid])


@sc.settings_command
def lite_place(app, plate="", rect=()):
    """A plate dropped in the editor mode."""
    bad = sch.check_value({"type": "rect"}, rect)
    if bad:
        sc.refuse(bad)
    return _save(app, plates=dict(st.profile(app, MODE).get("plates", {}), **{str(plate): [int(v) for v in rect]}))


@sc.settings_command
def lite_place_reset(app):
    return _save(app, plates={})
