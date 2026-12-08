"""Package 52: the Qt-free part of the Inventory / Doll / Base tabs (wp/ui/tab_gear.py): rows and hover lines from
the views (no game number is computed here; D25: the pages change the character only through commands).

- inventory_rows(items, views, gear): (iid, name, place, weight L, quantity, state, marked) per item.
- hover_lines(it, gear, tr): the hover of one item: description, requirements and the warnings (unticked, missing
  qualification), the source, the place, base slots / base buff, the effects of the acting tab.
- doll_rows(items_view): (entry id, item iid or "") for the 22 single slots and the two hands.
- base_rows(items, gear): the items lying at the base.
- usable(it): what "Use" runs ("consumable" / "charge" / "").
"""
from wp.app import gear_data as gd

WARN_MARK = "\u26a0"                   # the yellow mark of an item with unmet requirements (shown by the font)


def own_form(it):
    """The short form of an own item (play mode): the base item form for a base item."""
    return "items_base" if it.kind == gd.BASE_KIND else "items_own"


def inventory_rows(items, views, gear):
    by_id = {v.iid: v for v in views}
    out = []
    for it in items:
        v = by_id[it.iid]
        marked = any(gear["marks"].get(it.iid, (False, False)))
        out.append((it.iid, v.title or it.name, gear["places"][it.iid], it.weight_l, v.quantity, v.state, marked))
    return out


def place_text(tr, it, place):
    if place == gd.DOLL and it.slot:
        return tr("gear.place.doll_slot", slot=tr("slot." + it.slot))
    return tr("gear.place." + place)


def source_text(tr, source):
    if not source:
        return tr("gear.source.none")
    if source == gd.OWN:
        return tr("gear.source.own")
    head, _, tail = source.partition(":")
    return tr("gear.source.catalog", id=tail) if head == "catalog" and tail else source


def _effects(it):
    tab = it.effects_on if it.activated else it.effects_off
    return ["%s %s" % (e.target, e.value if str(e.value).startswith(("-", "+")) else "+%s" % (e.value,))
            for e in tab]


def hover_lines(it, gear, tr, warn_color, qual=None):
    """(text, colour or "") lines of the item hover; qual = gear_data.qualification_offer (package 55: the levels of
    THIS item and the price of the next one, the button "Kvalifikaciya +1")."""
    out = []
    if it.text.strip():
        out.append((it.text.strip(), ""))
    unticked, missing = gear["marks"].get(it.iid, (False, False))
    if it.requirements.strip():
        out.append((tr("gear.hover.requirements", text=it.requirements.strip()), ""))
        if unticked:
            out.append((WARN_MARK + " " + tr("warning.requirements_unmet"), warn_color))
    if qual is not None and qual["top"] > 0:
        out.append((tr("gear.hover.qualification", level=qual["level"], top=qual["top"]), ""))
        if qual["need"] > 0:
            out.append((tr("gear.hover.qualification_need", n=qual["need"]), ""))
        if qual["price"] is not None:
            out.append((tr("gear.hover.qualification_next", level=qual["level"] + 1, price=qual["price"]), ""))
    if missing:
        out.append((WARN_MARK + " " + tr("warning.qualification_missing"), warn_color))
    out.append((tr("gear.hover.source", source=source_text(tr, it.source)), ""))
    out.append((tr("gear.hover.place", place=place_text(tr, it, gear["places"][it.iid])), ""))
    if it.base_buff or gear["places"][it.iid] == gd.BASE:
        out.append((tr("gear.hover.base_slots", n=it.base_slot_cost), ""))
    if it.base_buff:
        out.append((tr("gear.hover.base_buff"), ""))
    eff = _effects(it)
    if eff:
        out.append((tr("gear.hover.effects", list=", ".join(eff)), ""))
    if it.usage is not None and it.usage.charges_max:
        out.append((tr("gear.hover.charges", cur=it.usage.charges_current, max=it.usage.charges_max), ""))
    return out


def html(lines):
    return "<br>".join('<span style="color:%s">%s</span>' % (c, t) if c else t for t, c in lines)


def doll_rows(items_view):
    """(entry, iid) of every doll entry: the single slots in the slot order, then the two hands."""
    worn, hands = items_view["doll"], items_view["hands"]
    out = [(s, worn.get(s, "")) for s in gd.ENTRY_IDS if s not in gd.HAND_ENTRIES]
    for entry, side in sorted(gd.HAND_ENTRIES.items()):
        out.append((entry, hands.get(side, "") or ""))
    return out


def base_rows(items, gear):
    return [it for it in items if gear["places"][it.iid] == gd.BASE]


def usable(it):
    return gd.usable(it)


def counter(tr, key, used, mx, over):
    return tr(key, used=used, max=mx) + (" " + WARN_MARK if over else "")
