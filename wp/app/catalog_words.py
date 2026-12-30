"""What the list and the card of the new catalog window say (package 95 point 9), without Qt. A Line = a row of the list or the head of a group.
Every price is what Buy takes (catalog_columns.price); a price is a bare number, what the hero has already says "have"."""
import re
from typing import Any, NamedTuple, Tuple

from wp.app import catalog_columns as cc
from wp.app import catalog_groups as cg
from wp.app import catalog_spells as cs
from wp.app import does
from wp.app import spell_data as sd
from wp.app import spell_distance as sdi
from wp.app import spell_throws as spt
from wp.app import status_add as sa
from wp.app import status_names
from wp.app import ui_data
from wp.i18n import i18n

TIP = 600                              # signs of a hover
FOLDED, SHUT = "\u25be", "\u25b8"
RUSSIAN = re.compile("[\u0400-\u04ff]")
LASTS = re.compile(r"^(\d+)\s*(round|minute|min\.|hour|day)s?\s*(/\s*level)?\s*(\(d\))?$", re.I)
UNIT = {"min.": "minute"}
SENTENCE = (". ", "! ", "? ")
SPELLS, THINGS = "spells", ("items", "weapons", "armor_shields")
COMPARED = {"weapons": ("damage", "dmg_type", "crit", "hands", "range", "weight", "durability", "hp", "level", "price"),
            "armor_shields": ("category", "ac", "max_dex", "skill", "penalty", "weight", "durability", "hp", "price")}


class Said(NamedTuple):
    text: str
    tone: str = ""                     # good / muted / warn
    full: str = ""


class Line(NamedTuple):
    row: Any
    cells: Tuple[Said, ...]
    group: Any = None


def _head(gid, name, shut, n):
    return Line(None, (Said("%s %s" % (SHUT if shut else FOLDED, name)),) + (Said(""),) * (n - 1), (gid, name, 0, shut))


# ------------------------------------------------------------------ what the hero has of it
def have(session, row):
    """How many of this entry he has: a spell once, the same things by their name."""
    ch = session.character
    if row.kind == SPELLS:
        return sum(1 for sp in ch.spells if sp.source == "catalog:" + row.id or sp.name == row.name)
    if row.kind in THINGS:
        return sum(1 for it in ch.items if it.name == row.name)
    if row.kind == "feats":
        return sum(1 for f in ch.feats if f.fid == row.id)
    return 0


def price(ctx, row, circle=None):
    """The number of the price in its words; the money keeps its sign."""
    from wp.commands import catalog_take_cmds as ct
    if row.kind == SPELLS and circle is not None:
        row = row._replace(entry=dict(row.entry, circle=circle))
    got = cc.price(ctx, row)
    text = got.text if ct.money_price(row.kind, row.entry) is not None or not got.text or got.key[0] == 0 else str(got.key[1])
    return Said(text, "warn" if got.missing else "")


def cost(session, tr, row, circle=None):
    """The training points Buy takes, or None."""
    row = row._replace(entry=dict(row.entry, circle=circle)) if circle is not None else row
    got = cc.price(cc.Context(session, tr), row)
    return int(got.key[1]) if got.text and got.key[0] else None


def _priced(ctx, row, circle=None):
    if row.kind == SPELLS and have(ctx.s, row):
        return Said(ctx.tr("ns.cat.have"), "good")
    return price(ctx, row, circle)


# ------------------------------------------------------------------ what it does
def first_sentence(text):
    text = " ".join(str(text or "").split())
    ends = [text.find(x) for x in SENTENCE if x in text]
    return text[:min(ends) + 1] if ends else text


def spell_does(ctx, e):
    """The damage or the statuses of a spell in words; nothing of both = the first sentence of the original, muted."""
    said = [spt.full_all(ctx.tr, ctx.ch, e)] if e.get("damage") else []
    if e.get("status_block"):
        for b in sd.status_entries(ctx.s, e):
            words = "; ".join(sa.effect_text(ctx.tr, ctx.s, d) for d in b.get("effects") or ())
            text = str(b.get("text") or "")
            said.append(words or (text if RUSSIAN.search(text) else ""))
    text = "; ".join(" ".join(x.split()) for x in said if x)
    plain = " ".join(str(e.get("description") or "").split())
    return Said(text, "", text + "\n\n" + plain) if text else Said(first_sentence(plain), "muted", plain)


def gives(ctx, row):
    """The words of the card: "What it gives"."""
    if row.kind == SPELLS:
        said = spell_does(ctx, row.entry)
        return "" if said.tone == "muted" else said.text
    if row.kind == "statuses":
        return status_names.what(row.entry)
    if row.kind == "items":
        text = does.of_entry(ctx.tr, ctx.ch, row.entry, ctx.statuses())
        return "" if text == does.plain(row.entry) else text
    return ""


def original(row):
    e = row.entry
    if row.kind == "classes":
        return cg.class_text(e)
    if row.kind == "statuses" and status_names.spell(e) and status_names.what(e):
        return ""                      # "a status of the spell Bless" says nothing (package 102, B5)
    return str(e.get("description") or e.get("desc") or e.get("text") or "").strip()


# ------------------------------------------------------------------ the lists
def _twin(ctx, row, rows):
    """Two entries with one name: the brand or the group of the weapon behind it."""
    if sum(1 for r in rows if r.name == row.name) < len((0, 1)):
        return ""
    oid = row.entry.get("organisation")
    if oid:
        return ctx.names("organizations").get(oid, oid)
    return ", ".join(ctx.names("weapon_groups").get(g, g) for g in row.entry.get("groups") or ()) or str(row.entry.get("name_en") or "")


def spells(ctx, rows, cls, circle, school, seeking, folded):
    """(the columns, the lines): groups "Circle 2 - Enchantment"; the search has no groups, its best answer stands first."""
    tr, cols, out, last = ctx.tr, ("name", "does", "circle", "dist", "price"), [], None
    where = cs.placed(rows, cls, circle, school)
    if seeking:
        order = {id(r): i for i, r in enumerate(rows)}
        where.sort(key=lambda x: order[id(x[-1])])
    for n, kind, r in where:
        gid = "spell:%d:%s" % (n, kind)
        if not seeking and gid != last:
            out.append(_head(gid, tr("ns.cat.group", n=n, school=tr("spell_school." + kind)), gid in folded, len(cols)))
            last = gid
        if not seeking and gid in folded:
            continue
        out.append(Line(r, (Said(r.name, "", cs.ru_name(r.entry)), spell_does(ctx, r.entry), Said(", ".join(str(c) for c in cs.circles(r.entry))),
                            Said(sdi.shown(tr, ctx.s, r.entry), "", str(r.entry.get("range") or "")), _priced(ctx, r, n))))
    return cols, out


def plain(ctx, kind, rows, seeking, folded, sort):
    """The other kinds: the columns of the former list without the source; a price is a bare number."""
    cols, cells = cc.table(ctx, kind, rows, {})
    keep = [i for i, c in enumerate(cols) if c != "source"]
    cols = tuple(cols[i] for i in keep)
    names, out = {}, []
    for r in rows:
        names[r.name] = names.get(r.name, 0) + 1

    def line(r):
        said = []
        for i in keep:
            c, col = cells[id(r)][i], cols[keep.index(i)]
            if col == "price":
                said.append(_priced(ctx, r))
            elif col == "name" and names[r.name] > 1:
                more = _twin(ctx, r, rows)
                said.append(Said(c.text + (" \u00b7 " + more if more else ""), "", c.full))
            else:
                said.append(Said(c.full if col in ("does", "text") and c.full else c.text, "", c.full))
        return Line(r, tuple(said))
    if seeking and not sort:
        return cols, [line(r) for r in rows]
    for r, group in cc.arranged(ctx, kind, rows, cells, cc.table(ctx, kind, rows, {})[0], sort, () if seeking else folded):
        out.append(line(r) if r is not None else _head(group[0], group[1], group[-1], len(cols)))
    return cols, out


def packs(ctx, rows):
    """For whom, the level, what is inside by name (package 102, B4), under the kinds of the sets."""
    tr, cols, out, last = ctx.tr, ("name", "who", "at", "inside"), [], None
    for r in sorted(rows, key=lambda r: (str(r.entry.get("pack_kind", "")), r.name, r.id)):
        kind = str(r.entry.get("pack_kind", ""))
        if kind != last:
            out.append(_head("pack:" + kind, tr("tabs_page.catalogs.pack_kind." + kind), False, len(cols)))
            last = kind
        who, level, inside = cg.pack(ctx, r.entry)
        out.append(Line(r, (Said(r.name), Said(who), Said(level), Said(inside, "", inside))))
    return cols, out


# ------------------------------------------------------------------ the card
def cast_time(tr, text):
    """The casting time in the words of the program; unknown = the original."""
    key = "cast_time." + " ".join(str(text or "").lower().split(";")[0].split()).replace(" ", "_")
    return tr(key) if tr(key) != key else str(text or "")


def lasts(tr, ch, text):
    """"1 round a level: 6 rounds"; what the program cannot read stays the original."""
    from wp.model import classes as klass
    words = " ".join(str(text or "").replace(";", " ; ").split())
    if words.lower() in ("instantaneous", "permanent", "concentration"):
        return tr("lasts." + words.lower())
    m = LASTS.match(words)
    if not m:
        return words
    n, unit, each, _end = m.groups()
    said = lambda k: tr("lasts.%s.%s" % (UNIT.get(unit.lower(), unit.lower()), i18n.plural_form(k, "ru")), n=k)       # noqa: E731
    return tr("lasts.each", one=said(int(n)), all=said(int(n) * klass.caster_level(ch))) if each else said(int(n))


def numbers(ctx, row):
    """((the word, the value), ...) of the card."""
    tr, e = ctx.tr, row.entry
    if row.kind == SPELLS:
        from wp.app import roll_lines as rls
        save = rls.save_words(tr, e.get("save"), harmless=True)
        out = [(tr("ns.cat.dist"), sdi.shown(tr, ctx.s, e)), (tr("ns.cat.duration"), lasts(tr, ctx.ch, e.get("duration"))), (tr("ns.cat.time"), cast_time(tr, e.get("casting_time"))),
               (tr("ns.cat.save"), tr("ns.cat.no_save") if save is None else save or str(e.get("save") or ""))]
        return tuple(x for x in out if x[1])
    if row.kind == "classes":              # package 102, B6: the same template for every class
        return cg.class_card(ctx, row.entry)
    if row.kind in COMPARED:
        return tuple((w, v) for _c, w, v in compared(ctx, row) if v)
    out = [(tr("catalog_col." + c), cc.cell(ctx, row, c).text) for c in cc.COLUMNS.get(row.kind, ()) if c not in ("name", "price", "does", "text", "classes")]
    return tuple(x for x in out if x[1])


def compared(ctx, row):
    """((the id, the word, the value), ...) of a weapon or an armor: also what no column says (kind of damage, hardness, HP, distance)."""
    tr, e, out = ctx.tr, row.entry, []
    own = {"dmg_type": lambda: ", ".join(tr("damage_type." + t) if tr("damage_type." + t) != "damage_type." + t else str(t) for t in _listed(e.get("dmg_type"))),
           "range": lambda: tr("distance.feet", n=e["range_ft"]) if e.get("range_ft") else "",
           "durability": lambda: str(e.get("hardness") or e.get("durability") or ""), "hp": lambda: str(e.get("hp") or "")}
    for c in COMPARED[row.kind]:
        word = tr("ns.cat." + c) if c in own else tr("catalog_col." + c)
        out.append((c, word, own[c]() if c in own else price(ctx, row).text if c == "price" else cc.cell(ctx, row, c).text))
    return tuple(out)


LETTERS = {"P": "piercing", "S": "slashing", "B": "bludgeoning"}


def _listed(v):
    return [LETTERS.get(str(x).strip(), str(x).strip()) for x in _split(v)]


def _split(v):
    return v if isinstance(v, (list, tuple)) else [x for x in str(v or "").replace("/", ",").split(",") if x.strip()]
