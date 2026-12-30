"""Package 84 part A: what the window shows of the organisations (brands) - the stamp of a thing, the strip of stamps,
the cards of the tab 'Narrative', the choices of the brand line of a thing. Qt-free; the count is
wp/model/organisations.py. Outside the rule set with the brand line everything here is empty."""
from typing import NamedTuple

from wp.app import ui_data
from wp.model import organisations as og
from wp.model.org_types import BUTTONS, COLORS, FORMS  # noqa: F401  (the windows read them here, D25)

KIND = "organizations"
OWN_TEXT = "text"                       # the choice "own text..." of the brand line
TAKEN, CATALOG = "org:", "catalog:"


class Sign(NamedTuple):
    """One stamp of the strip: one counted thing with a brand."""
    iid: str
    form: str
    color: str                          # "" = two brands: every sign is grey
    org: str                            # the oid
    tip: str


def shown(session):
    ch = session.character
    return ch is not None and og.enabled(ch)


def stamp(session, iid):
    """(form, color) of the organisation of a thing, or () (no brand, a plain word, another rule set)."""
    if not shown(session):
        return ()
    it = next((i for i in session.character.items if i.iid == iid), None)
    org = None if it is None else og.of(session.character, it)
    return () if org is None else (org.form, org.color)


def any_stamp(session):
    """Is there a thing with a stamp? (A list of things then keeps room for it beside the name.)"""
    return shown(session) and any(og.of(session.character, i) is not None for i in session.character.items)


def title(session, tr, it):
    """The name of the organisation of a thing, or ""."""
    org = og.of(session.character, it) if shown(session) else None
    return "" if org is None else org.name


def with_brand(session, tr, it, name):
    """"Panacea - Kashit": the brand stands behind the name (package 101, A9)."""
    word = title(session, tr, it)
    return "%s \u00b7 %s" % (name, word) if word else name


def item_tip(session, tr, it):
    """What the stamp of a thing says: the brand, its bonuses, how many of its things are worn."""
    org = og.of(session.character, it) if shown(session) else None
    if org is None:
        return ""
    known = org.source[len(CATALOG):] if org.source.startswith(CATALOG) else org.oid
    return brand_tip(session, tr, known) or "\n".join([tr("org.brand_worn", name=org.name, n=sum(1 for _i, o in og.marked(session.character) if o.oid == org.oid))]
                                                      + working(session.character, org, tr))


def working(ch, org, tr):
    """The texts of what works now: the base bonus and the ticked lines."""
    out = [org.text] if org.text else []
    out += ["%s: %s" % (x.condition, x.text) if x.text else x.condition for x in og.lines(org)]
    return out


def strip(session, tr):
    """(Sign, ...) sorted by organisation: one stamp for each counted thing with a brand."""
    if not shown(session):
        return ()
    ch = session.character
    pairs = og.marked(ch)
    orgs = {o.oid: o for _i, o in pairs}
    two = len(orgs) > 1
    tips = {}
    for oid, org in orgs.items():
        places = session.view("items")["gear"]["places"]      # package 86: where each lies, to find what disturbs
        names = [tr("org.strip.where", name=it.name or it.iid, place=tr("gear.place." + places[it.iid]))
                 for it, o in pairs if o.oid == oid]
        rows = ["%s: %s" % (org.name, tr("org.strip.things", n=len(names))), ", ".join(names),
                tr("org.strip.ticked", n=len(og.lines(org)))]
        rows += [tr("org.strip.two")] if two else working(ch, org, tr)
        tips[oid] = "\n".join(rows)
    return tuple(Sign(it.iid, org.form, "" if two else org.color, org.oid, tips[org.oid]) for it, org in pairs)


def brand_lines(session, tr, oid):
    """((the words, does it work now), ...) of the stamp of a brand (package 95 C13): the name and how many of its things are with the hero,
    the base bonus, each further line with its condition. Only from the data of the organisation."""
    ch = session.character
    e = ui_data.catalog_entry(session, KIND, oid)
    if e is None:
        return ()
    own = next((o for o in ch.organisations if o.oid == oid or o.source == CATALOG + oid), None) if ch is not None else None
    n = sum(1 for _i, o in og.marked(ch) if own is not None and o.oid == own.oid) if shown(session) else 0
    on = own is not None and works(session, own)
    ticked = {x.lid for x in og.lines(own)} if on else set()
    out = [(tr("org.brand_worn", name=e.get("name") or oid, n=n), True)]
    out += [(str(e["text"]), on)] if e.get("text") else []
    for x in e.get("lines") or ():
        out.append((": ".join(str(y) for y in (x.get("condition"), x.get("text")) if y), x.get("lid") in ticked))
    return tuple(out)


def worn(session, org):
    """How many of the things that count are of this brand."""
    return sum(1 for _i, o in og.marked(session.character) if o.oid == org.oid)


def brand_line(session, tr):
    """(the words, the hover, does a bonus work) of the line of the brands on top of "Things" (package 102, A13); ("", "", False) = no brand. One brand:
    its sign, its name, how many things, the bonus of now; two or more: their names and why no bonus works. Everything from strip() and working()."""
    if not shown(session):
        return "", "", False
    pairs = og.marked(session.character)
    orgs = {o.oid: o for _i, o in pairs}
    if not orgs:
        return "", "", False
    tips = {x.org: x.tip for x in strip(session, tr)}
    if len(orgs) > 1:
        names = ", ".join("%s (%d)" % (o.name, sum(1 for _i, x in pairs if x.oid == oid)) for oid, o in orgs.items())
        return "%s\n%s" % (tr("ns.things.brands", list=names), tr("ns.things.brands_two")), "\n\n".join(tips.values()), False
    oid, org = next(iter(orgs.items()))
    now = working(session.character, org, tr)
    head = "\u25c6 " + tr("org.brand_worn", name=org.name, n=len(pairs))
    return head + ("\n" + "; ".join(now) if now else ""), tips.get(oid, ""), bool(now)


def brand_tip(session, tr, oid):
    """The same as a hover: what works now carries a tick."""
    lines = brand_lines(session, tr, oid)
    return "\n".join([lines[0][0]] + [tr("org.brand_works" if on else "org.brand_waits", text=t) for t, on in lines[1:]]) if lines else ""


def works(session, org):
    """Is this organisation the active one now?"""
    return og.state(session.character, org) == og.ACTIVE


def state_text(session, tr, org):
    return tr("org.state." + og.state(session.character, org))


def have_now(session, tr, condition):
    """What the character has of what a condition names, when the program knows it ("you have 1"), else ""."""
    ch = session.character
    low = condition.casefold()
    court = next((c for c in ch.courts if c.name and low.startswith(c.name.casefold())), None)
    if court is not None:
        return tr("org.have", n=court.level)
    drives = [d.level for d in ch.drives
              if any(w and low.startswith(w.casefold()) for w in (d.name, d.dtype and _drive_name(session, d.dtype)))]
    if drives:
        return tr("org.have", n=max(drives))
    if low.startswith(tr("org.stories_word").casefold()):
        return tr("org.have", n=len(ch.stories))
    return ""


def _drive_name(session, dtype):
    e = ui_data.catalog_entry(session, "drive_types", dtype)
    return str((e or {}).get("name") or dtype)


def catalog(session):
    """((id, name), ...) of the organisations of the catalog, by name."""
    from wp.catalog import store as cs
    from wp.app import module_view as mv                  # package 86 F4: the organisations of this module
    out = [(e["id"], str(e.get("name") or e["id"]))
           for e in mv.listed(session, [e for e, _layer in cs.merged(session.catalog(KIND))], KIND)]
    return tuple(sorted(out, key=lambda x: (x[1].casefold(), x[0])))


def brand_choices(session, tr):
    """((key, text), ...): no brand, the character's organisations, the catalog ones not taken yet, own text."""
    ch = session.character
    have = {o.source for o in ch.organisations}
    out = [("", tr("org.brand.none"))]
    out += [(TAKEN + o.oid, o.name) for o in ch.organisations]
    out += [(CATALOG + eid, name) for eid, name in catalog(session) if "catalog:" + eid not in have]
    return tuple(out) + ((OWN_TEXT, tr("org.brand.text")),)


def brand_key(session, iid):
    it = next((i for i in session.character.items if i.iid == iid), None)
    if it is None:
        return ""
    if og.of(session.character, it) is not None:
        return TAKEN + it.org
    return OWN_TEXT if it.brand else ""


def brand_params(session, iid, key, text=""):
    """The parameters of set_item_org for a choice of brand_choices."""
    if key.startswith(TAKEN):
        return {"iid": iid, "oid": key[len(TAKEN):]}
    if key.startswith(CATALOG):
        return {"iid": iid, "entry": ui_data.catalog_entry(session, KIND, key[len(CATALOG):])}
    return {"iid": iid, "brand": text if key == OWN_TEXT else ""}


def form_fields(session, fields, iid):
    """The fields of the item form: the brand only where the rule set has it; its value is the choice key."""
    if not og.enabled(session.character):
        return [f for f in fields if f.key != "brand"]
    key = brand_key(session, iid)
    return [f._replace(value=key) if f.key == "brand" and key.startswith(TAKEN) else f for f in fields]


def brand_commands(session, form, iid, changed):
    """[(command, params)] for the changed brand line of the item form; takes "brand" out of the changed fields."""
    if form != "items" or "brand" not in changed:
        return []
    value = str(changed.pop("brand") or "")
    if value.startswith((TAKEN, CATALOG)):
        return [("set_item_org", brand_params(session, iid, value))]
    return [("set_item_org", brand_params(session, iid, OWN_TEXT, value))]
