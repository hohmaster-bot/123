"""What a radial menu holds now (package 79 A), Qt-free: the menus of the open character and the cells of each by its source.
The cells are the cells of the quick panel (wp/app/quick_cells.py): one kind, one look, one press. Geometry of the circle:
wp/app/radial.py; the commands on the menus: wp/settings/radial_menus.py; the keys: wp/app/key_table.py."""
from wp.app import lite_data as ld
from wp.app import quick_cells as qc
from wp.app import quick_more as qm
from wp.settings import radial_menus as _menus
from wp.settings.radial_menus import LIST, PAGE_ITEMS, SHIPPED_IDS, SOURCES, TIMES  # noqa: F401


def menus(session):
    return _menus.kept(session.profile(_menus.MODE))


def menu(session, mid):
    return next((m for m in menus(session) if m["id"] == mid), None)


def menu_name(tr, m):
    if m["name"]:
        return m["name"]
    return tr("menu.name." + m["id"]) if m["id"] in SHIPPED_IDS else tr("menu.unnamed")


def _cell(kind, oid, name):
    return {"kind": kind, "id": oid, "name": name}


def items(session, tr, m, lite=True):
    """The cells of the menu `m` of this moment; lite = False: the full window, where a page is its tab."""
    if m["source"] == LIST:
        return tuple(x for x in m["items"] if x["kind"] in qc.KINDS)
    if m["source"] == "pages":
        return tuple(_cell(qc.PAGE, p["id"], ld.page_name(tr, p)) for p in ld.pages(session) if lite or qm.tabs_of(p))
    if m["source"] == "attacks":
        return tuple(_cell(qc.ATTACK, r["id"], qm.attack_name(tr, r)) for r in qm.attacks(session))
    return tuple(_cell(qc.MANEUVER, r["id"], r["name"]) for r in qm.favorite_maneuvers(session))
