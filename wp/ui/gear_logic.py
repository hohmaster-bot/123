"""Package 52: the Qt-free part of the item tabs (wp/ui/tab_gear.py, tab_pouch.py, tab_doll.py, tab_base.py): rows and
hover lines from the views (no game number is computed here; D25: the pages change the character only through commands).

- in_place(items, gear, place): the items of one place (package 69: the bag, the unload and the base are three lists).
- cells(tr, ch, it, view, gear): {"name", "effects", "weight", "charges", "durability", "state"} of one row in words.
- applicable(it, gear, view, editor): the keys of the buttons that fit this item; the others are hidden (package 69).
- hover_lines(it, gear, tr): the hover of one item: description, requirements and the warnings (unticked, missing
  qualification), the source, the place, base slots / base buff, the effects of the acting tab.
- doll_rows(items_view): (entry id, item iid or "") for the 22 single slots and the two hands; fits(): what goes there.
- base_rows(items, gear): the items lying at the base, the immaterial ones first.
- usable(it): what "Use" runs ("consumable" / "charge" / "").
"""
from wp.app import attack_rows as ar
from wp.app import weapon_words
from wp.app import change_text
from wp.app import dice_shown, does
from wp.app import effect_text as et
from wp.app import gear_data as gd
from wp.app import spell_throws as spt
from wp.ui import attack_list as al

WARN_MARK = "\u26a0"                   # the yellow mark of an item with unmet requirements (shown by the font)


def own_form(it):
    """The short form of an own item (play mode): the base form for an immaterial one."""
    return "items_base" if it.base_buff else "items_own"


def in_place(items, gear, place):
    return [it for it in items if gear["places"][it.iid] == place]


def charges_text(gear, iid):
    c = gear["charges"].get(iid)
    if c is None:
        return ""
    return str(c[0]) if c[1] is None else "%d / %d" % c


def durability_text(view):
    return "%d / %d" % (view.hp_current, view.hp_max) if view.hp_max > 0 or view.state != "ok" else ""


def state_text(tr, it, view, marked):
    parts = [] if view.state == "ok" else [tr("gear.state." + view.state)]
    if it.activated:
        parts.insert(0, tr("gear.state.activated"))
    return ", ".join(parts) + ((" " if parts else "") + WARN_MARK if marked else "")


def name_text(it, name=""):
    """"Rope \u00d73": the pieces of a pile stand in the name; a thing that is used up has them in its own column."""
    name = name or it.name
    return "%s \u00d7%d" % (name, it.quantity) if it.quantity > 1 else name


def cells(tr, ch, it, view, gear):
    return {"name": (view.title or it.name) if it.iid in gear["expendable"] else name_text(it, view.title), 
            "effects": "; ".join(list(et.acting(tr, ch, it)) + change_text.lines(tr, ch, it.on_use) + weapon_words.lines(tr, ch, it)),
            "weight": gear["weights"][it.iid], "charges": charges_text(gear, it.iid), "durability": durability_text(view),
            "state": state_text(tr, it, view, any(gear["marks"].get(it.iid, (False, False)))),
            "base_slots": it.base_slot_cost}


def applicable(it, gear, view):
    """The buttons that do something for this item where it lies now."""
    place, slot, fixed = gear["places"][it.iid], gear["slots"][it.iid], it.iid in gear["immaterial"]
    out = {"card", "effects", "drop", "copy_code"}       # package 78: every item can be shared
    if not fixed and slot not in ("", gd.POUCH_SLOT) and place in (gd.BAG, gd.POUCH, gd.BASE):
        out.add("hands" if slot == gd.HANDS_SLOT else "equip")
    if not fixed and place in (gd.BAG, gd.BASE):          # package 101, A9: any thing (RULES/gear.md: a warning, never a block)
        out.add("to_pouch")
    if not fixed:
        out |= {"to_base"} if place in (gd.BAG, gd.POUCH) else set()
        out |= {"to_bag", "take"} if place in (gd.POUCH, gd.BASE) else set()
    if usable(it):
        out.add("use")
        if it.for_others:                  # package 102, C2
            out.add("use_other")
    if gear["charges"].get(it.iid) is not None:
        out |= {"minus", "plus", "set_charges"}
    if it.activated or it.activation_day > 0 or it.activation_decade > 0:
        out.add("activate")
    if view.hp_max > 0 or view.state != "ok":
        out.add("durability")
    if it.source == gd.OWN or it.iid in gear.get("use", ()):       # package 78: a bought weapon with two ways
        out.add("own_edit")
    return out


def place_text(tr, it, place):
    if place == gd.DOLL:
        return tr("gear.place.doll_slot", slot=tr("slot." + (it.worn_slot or gd.slot_of(it))))
    return tr("gear.place." + place)


def source_text(tr, source):
    if not source:
        return tr("gear.source.none")
    if source == gd.OWN:
        return tr("gear.source.own")
    head, _, tail = source.partition(":")
    return tr("gear.source.catalog", id=tail) if head == "catalog" and tail else source


def hover_lines(it, gear, tr, warn_color, qual=None, ch=None, brand="", known=None):
    """(text, colour or "") lines of the item hover; qual = gear_data.qualification_offer (package 55: the levels of
    THIS item and the price of the next one, the button "Kvalifikaciya +1"); brand = its own line (Ranniag, modules.md)."""
    out = []
    if it.text.strip():
        out.append((it.text.strip(), ""))
    if brand:
        out.append((tr("gear.hover.brand", name=brand), ""))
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
    base = it.iid in gear["immaterial"]
    if base or gear["places"][it.iid] == gd.BASE:
        out.append((tr("gear.hover.base_slots", n=it.base_slot_cost), ""))
    if base:
        out.append((tr("gear.hover.base_buff"), ""))
    elif gear["places"][it.iid] == gd.BASE:
        out.append((tr("gear.hover.stored"), ""))
    said = does.parts(tr, ch, it, known or {}, it.effects_on if it.activated else it.effects_off)
    if said:                           # package 86 F3: what the thing does, one line everywhere
        out.append((tr("gear.hover.does", list="; ".join(said)), ""))
    dice = dice_shown.text(tr, ch, it) if it.kind == "weapon" else ""
    if dice:                           # package 93: the dice of this hero
        out.append((tr("gear.hover.dice", dice=dice), ""))
    if it.damage_parts:                # package 73 C: what the weapon does besides its own dice
        own = ar.card_parts(ch, it)
        if own:
            out.append((tr("gear.hover.damage_parts", list=" + ".join(al.part_text(tr, p) for p in own)), ""))
    if it.throws:                      # package 91: what its use throws
        out.append((tr("gear.hover.throws", list="; ".join(spt.full(tr, g) for g in spt.groups(ch, it.throws))), ""))
    if it.iid in gear["expendable"]:
        out.append((tr("gear.hover.quantity", n=it.quantity), ""))
    elif it.usage is not None and it.usage.charges_max:
        out.append((tr("gear.hover.charges", cur=it.usage.charges_current, max=it.usage.charges_max,
                       when=tr("class_tab.recharge." + it.usage.recharge)), ""))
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
    """The items of the base: the immaterial ones (they give their bonuses) first, then the stored ones."""
    skip = gear.get("tower_bonus", ())          # package 86: a bonus of the class (the card), not a thing of the base
    rows = [it for it in in_place(items, gear, gd.BASE) if it.iid not in skip]
    return [it for it in rows if it.iid in gear["immaterial"]] + [it for it in rows if it.iid not in gear["immaterial"]]


def base_word(it, gear):
    """The i18n key of the column "Bonus bazy": gives a bonus / ran out / is only stored."""
    if it.iid not in gear["immaterial"]:
        return "gear.base_stored"
    return "gear.base_spent" if it.iid in gear["spent"] else "gear.base_bonus"


def fits(items, gear, entry):
    """(the bag items of this doll entry's slot, the other bag items that have a slot at all)."""
    want = gd.HANDS_SLOT if entry in gd.HAND_ENTRIES else entry
    bag = [it for it in in_place(items, gear, gd.BAG) if gear["slots"][it.iid] not in ("", gd.POUCH_SLOT)]
    return [it for it in bag if gear["slots"][it.iid] == want], [it for it in bag if gear["slots"][it.iid] != want]


def usable(it):
    return gd.usable(it)


def counter(tr, key, used, mx, over):
    return tr(key, used=used, max=mx) + (" " + WARN_MARK if over else "")
