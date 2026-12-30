"""The list of the catalog (package 79b part C): the columns of each kind, what a cell says and sorts by, the order of the
rows and the folding groups of the weapons. Qt-free; the numbers are the entry's own, a price is what Buy takes (the
rules of catalog_take_cmds), never counted a second way.

columns(kind, rows) - the column ids of a tab; a column no row has anything for is left out.
cell(ctx, row, col) -> Cell(text, key, missing): missing > 0 = not enough money / training by that much.
arranged(ctx, kind, rows, sort) -> [(row or None, group id, group name)]: None = a group header (weapons only).
"""
from collections import namedtuple

from wp.app import dice_shown, does
from wp.app import race_words
from wp.app import ui_data
from wp.catalog import store as cs
from wp.commands import catalog_take_cmds as ct
from wp.core import magic as mg
from wp.model import trainings as trn
from wp.rules_data import rules as rd

Cell = namedtuple("Cell", "text key missing full")
COLUMNS = {
    "weapons": ("name", "damage", "crit", "hands", "level", "does", "weight", "price"),
    "armor_shields": ("name", "category", "ac", "max_dex", "skill", "penalty", "does", "weight", "price"),
    "items": ("name", "slot", "does", "weight", "price"),
    "spells": ("name", "circle", "classes", "mana", "time", "price"),
    "feats": ("name", "price", "text"), "race_abilities": ("race", "name", "price", "text"),
    "class_abilities": ("name", "from_level", "price", "mark", "text"), "trainings": ("name", "price", "text"),
    "weapon_groups": ("name", "scale", "difficulty", "does"),
    "": ("name", "type", "price"),
}
DEFAULT = ("name", "text")
ARMOR_ORDER = ("armor", "shield")
CATEGORY_ORDER = ("light", "medium", "heavy", "tower")
CELL = 400                              # signs of the free column: the table cuts it to its width
SHORT = 70                              # signs of a short text in a cell; the hover has all (UI, not a rule)
NO_GROUP = ""                           # the folding group of a weapon without a group


class Context:
    """What the cells need, read once per redraw."""

    def __init__(self, session, tr, lang="ru"):
        self.s, self.tr, self.lang, self.ch = session, tr, lang, session.character
        self.cache = {}

    def names(self, kind):
        if kind not in self.cache:
            self.cache[kind] = {e["id"]: str(e.get("name") or e["id"]) for e, _l in cs.merged(self.s.catalog(kind))}
        return self.cache[kind]

    def statuses(self):
        if "*statuses" not in self.cache:
            self.cache["*statuses"] = does.statuses(self.s)
        return self.cache["*statuses"]


def word(tr, prefix, value):
    key = prefix + str(value)
    return tr(key) if value and tr(key) != key else str(value or "")


def cell_of(text, key=None, missing=0, full=""):
    text = "" if text is None else str(text)
    if key is None:
        key = (0, 0, "") if not text else (1, 0, text.casefold())
    elif isinstance(key, (int, float)):
        key = (1, key, "")
    return Cell(text, key, missing, full)


def short(text):
    text = " ".join(str(text or "").split())
    return cell_of(text if len(text) <= SHORT else text[:SHORT].rstrip() + "...", full=text if len(text) > SHORT else "")


def number(v, text=None):
    if v is None or v == "" or isinstance(v, bool):
        return cell_of("")
    try:
        key = float(v)
    except (TypeError, ValueError):
        return cell_of(v)
    return cell_of(v if text is None else text, key)


def price(ctx, row):
    """What Buy takes: money, else training points; with how much is missing."""
    e, kind, ch = row.entry, row.kind, ctx.ch
    money = ct.money_price(kind, e)
    if money is not None:
        have = None if ch is None else ch.coins
        return cell_of(ctx.tr("catalog_col.money", n=money), money, _missing(money, have))
    try:
        if kind == "trainings":
            if e.get("purchase") or str(e.get("price", "")).strip() == "":
                return short(e.get("price_text", ""))
            cost = trn.price(ch, e) if ch is not None else None
        else:
            cost = ct.price(kind, e, ch)
    except (KeyError, ValueError, TypeError, AttributeError, IndexError):      # a broken own entry says nothing
        cost = None
    if cost is None:
        return cell_of(e.get("price", "") if kind == "armor_shields" else "")
    return cell_of(ctx.tr("catalog_col.training", n=cost), int(cost), _missing(int(cost), None if ch is None else ch.training))


def _missing(cost, have):
    return 0 if have is None or cost <= have else cost - have


def _crit(e):
    top = int(rd.const("dice.d20_faces"))
    low, mult = e.get("crit_range"), e.get("crit_mult")
    if not low and not mult:
        return cell_of("")
    low = int(low or top)
    span = "%d-%d" % (low, top) if low < top else str(top)
    text = span + (" x%s" % mult if mult else "")
    return cell_of(text, (1, -low, str(mult or "")))


def _damage(ctx, e):
    return cell_of(dice_shown.text(ctx.tr, ctx.s.character, e) or str(e.get("damage_text") or ""))


def cell(ctx, row, col):
    e, tr = row.entry, ctx.tr
    if col == "name":
        race = e.get("race") if row.kind == "race_abilities" else None
        if race:                       # the race stands in its own column (package 102, B3)
            return cell_of(race_words.short(row.name, ui_data.race_labels(ctx.s).get(race, race)))
        return cell_of(row.name)
    if col == "race":
        from wp.app import catalog_groups as cg
        return cell_of(cg.race_of(ctx, e))
    if col == "from_level":
        from wp.app import catalog_groups as cg
        return number(cg.level_of(e))
    if col == "type":
        return cell_of(tr("tabs_page.catalog_kind." + row.kind))
    if col == "price":
        return price(ctx, row)
    if col == "damage":
        return _damage(ctx, e)
    if col == "crit":
        return _crit(e)
    if col == "hands":
        return number(e.get("hands") or None)
    if col == "level":
        return cell_of(e.get("qualification") or "")
    if col == "weight":
        v = e.get("weight") if row.kind == "armor_shields" else e.get("weight_l")
        return number(v)
    if col == "category":
        cat = e.get("category", "")
        rank = CATEGORY_ORDER.index(cat) if cat in CATEGORY_ORDER else len(CATEGORY_ORDER)
        return cell_of(word(tr, "choice.category.", cat), rank)
    if col == "ac":
        v = e.get("ac_bonus")
        return number(v, None if v is None else "%+d" % int(v))
    if col == "max_dex":
        return number(e.get("max_dex"))
    if col == "skill":
        return number(e.get("skill_penalty"))
    if col == "penalty":
        speed, mana = e.get("speed_penalty_ft"), e.get("spell_penalty_mana")
        if speed is None and mana is None:
            return cell_of("")
        return cell_of("%s / %s" % (speed or 0, mana or 0), int(speed or 0))
    if col == "slot":
        return cell_of(word(tr, "slot.", e.get("slot", "")))
    if col == "does":                  # items: made from the data; the others: their text
        said = does.of_entry(tr, ctx.ch, e, ctx.statuses()) if row.kind == "items" else does.plain(e)
        if e.get("moves"):             # package 87A M3
            said = tr("moves.mark") + (". " + said if said else "")
        return cell_of(said[:CELL], full=said)
    if col == "circle":
        return number(e.get("circle"))
    if col == "classes":
        names = ctx.names("classes")
        return short(", ".join(names.get(c, c) for c in e.get("classes", ()) or ()))
    if col == "mana":
        v = e.get("mana_cost")
        if v is None:
            try:
                v = mg.circle_mana(int(e.get("circle", 0)))
            except (ValueError, TypeError, IndexError):
                return cell_of("")
        return number(v)
    if col == "time":
        return cell_of(e.get("casting_time", ""))
    if col == "mark":                  # package 87A2: what the program does with a class ability
        return cell_of(tr("does." + e["does"]) if e.get("does") else "")
    if col == "text":
        return short(e.get("desc") or race_words.text_of(e))
    if col == "scale":
        return number(e.get("scale"))
    if col == "difficulty":
        return number(e.get("difficulty"))
    return cell_of("")


def table(ctx, kind, rows, sources):
    """(column ids, {id(row): [cells]}) of the tab: the kind's columns that say something, "source" when the rows do not
    all come from one source. sources: {source id: its name}."""
    wanted = COLUMNS.get(kind, DEFAULT)
    cells = {id(r): [cell(ctx, r, c) for c in wanted] for r in rows}
    keep = [i for i, c in enumerate(wanted) if c == "name" or any(x[i].text for x in cells.values())]
    cols = [wanted[i] for i in keep]
    differ = len({r.source for r in rows}) > 1
    out = {}
    for r in rows:
        line = [cells[id(r)][i] for i in keep]
        if differ:
            line.append(cell_of(sources.get(r.source, r.source)))
        out[id(r)] = line
    return cols + (["source"] if differ else []), out


def _default_key(kind, r):
    name = (r.name.casefold(), r.id)
    if kind == "armor_shields":                    # first armor from light to heavy, then shields
        k, cat = r.entry.get("kind", ""), r.entry.get("category", "")
        return (ARMOR_ORDER.index(k) if k in ARMOR_ORDER else len(ARMOR_ORDER),
                CATEGORY_ORDER.index(cat) if cat in CATEGORY_ORDER else len(CATEGORY_ORDER)) + name
    return ((r.kind,) if not kind else ()) + name


def ordered(kind, rows, cells, cols, sort):
    """sort = (column id, downwards) or None; equal cells keep the order of the tab."""
    out = sorted(rows, key=lambda r: _default_key(kind, r))
    if sort and sort[0] in cols:
        i = cols.index(sort[0])
        out.sort(key=lambda r: cells[id(r)][i].key, reverse=bool(sort[1]))
    return out


def grouped(ctx, rows):
    """[(group id, group name, rows)] of the weapons: a weapon of two groups stands under both; the rows without a group
    last."""
    names = ctx.names("weapon_groups")
    out = {}
    for r in rows:
        for g in tuple(r.entry.get("groups", ()) or ()) or (NO_GROUP,):
            out.setdefault(g, []).append(r)
    order = sorted(out, key=lambda g: (g == NO_GROUP, names.get(g, g).casefold(), g))
    return [(g, names.get(g, g) if g != NO_GROUP else ctx.tr("catalog_col.no_group"), out[g]) for g in order]


BY_CHOICE = ("race_abilities", "class_abilities")


def by_choice(ctx, rows):
    """[(group id, "Wizard > School of magic", rows)] (package 102, B3): by race / by class and choice, the common ones of a class first; inside
    by the level they come at."""
    from wp.app import catalog_groups as cg
    out = {}
    for r in rows:
        gid, name = cg.group_of(ctx, r)
        out.setdefault((name.partition(" \u203a ")[0].casefold(), name.endswith(ctx.tr("ns.cat.common_group")) is False, name.casefold(), gid, name), []).append(r)
    return [(k[-2], k[-1], sorted(out[k], key=lambda r: cg.level_of(r.entry) or 0) if rows[0].kind == "class_abilities" else out[k]) for k in sorted(out)]


def arranged(ctx, kind, rows, cells, cols, sort, folded=()):
    """[(row, None) or (None, (group id, group name, size, folded))] - what the table shows, top to bottom."""
    rows = ordered(kind, rows, cells, cols, sort)
    if kind not in ("weapons",) + BY_CHOICE:
        return [(r, None) for r in rows]
    out = []
    for gid, name, members in grouped(ctx, rows) if kind == "weapons" else by_choice(ctx, rows):
        shut = gid in folded
        out.append((None, (gid, name, len(members), shut)))
        if not shut:
            out.extend((r, None) for r in members)
    return out
