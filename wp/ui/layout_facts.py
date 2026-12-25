"""What the layout of the new screens needs to know about a character (packages 65 and 66, UI/DESIGN_SYSTEM.md principle 10).

facts(session) -> plain numbers and names read from the same views the window blocks read. No character, class, race or
module is named here: a block is shown because its data is not empty (wp/ui/layout_spec.py, "show"). No Qt. Not wired
into the window yet (only the spec and the wireframes are built)."""
from wp.app import attack_rows, favorite_names
from wp.ui import params_logic as pl

ABILITIES = ("str", "dex", "con", "int", "wis", "cha")       # the fixed order of the header (section 10.7)
RACE, CLASS, TEMPLATE = "race:", "class:", "template:"
YOU = "5"
GRID = (("1", "2", "3"), ("4", YOU, "6"), ("7", "8", "9"))
HINT = "first_run"                                           # the first-run line of the window
PARAMS = ("attack_melee", "attack_ranged", "initiative", "cmb", "cmd", "fort", "ref", "will")


def _pool(row):
    return (row["current"], row["max"])


def _feats(ch):
    """(racial, class, other) names of the abilities, by their source."""
    out = {RACE: [], CLASS: [], "": []}
    for f in ch.feats:
        src = f.source or ""
        out[RACE if src.startswith(RACE) else CLASS if src.startswith((CLASS, TEMPLATE)) else ""].append(f.title or f.fid)
    return tuple(tuple(out[k]) for k in (RACE, CLASS, ""))


def facts(session):
    """Everything the spec and the wireframes read: one plain dict."""
    ch = session.character
    res, sheet, st = session.view("resources"), session.view("sheet"), session.view("statuses")
    book, items = session.view("notebook"), session.view("items")
    rem, quick = session.reminders_view(), session.quick_view()
    xp = session.view("training")["experience"]
    defense = session.view("defense")
    favs = st["favorites"]
    racials, class_abilities, feats = _feats(ch)
    attacks = attack_rows.rows(session)
    names = {i: n for i, n in _names(ch)}
    rerolls = [(left, most) for *_source, left, most, _when in session.view("rerolls")]
    return {
        "name": ch.name, "class": sheet["class"].name if sheet["class"] else "", "race": ch.race_name,
        "level": sheet["level"], "xp": (xp["total"], xp["next_level_at"]), "can_level": bool(xp["can_level_up"]),
        "abilities": tuple((a,) + tuple(sheet["abilities"][a]) for a in ABILITIES),
        "hp": _pool(res["hp"]), "balance": _pool(res["balance"]), "spirit": _pool(res["spirit"]),
        "mana": _pool(res["mana"]), "account": {"comfort": res["comfort"]["current"], "training": ch.training, "attention": ch.attention},
        "rerolls": (sum(a for a, _m in rerolls), sum(m for _a, m in rerolls)), "rerolls_max": sum(m for _a, m in rerolls),
        "balance_max": res["balance"]["max"], "spirit_max": res["spirit"]["max"], "mana_max": res["mana"]["max"],
        "hint": "hint." + HINT if session.hint_visible(HINT) else "",
        "pools": tuple((name, p["current"], p["max"]) for pid, name, p, *_rest in res["pools"]
                       if res["pool_info"][pid]["where"] == "resources"),      # package 68: the place of a resource
        "statuses": tuple((favorite_names.status_name(s), s.active) for s in sorted(ch.statuses, key=lambda s: not s.active)),   # on first
        "favorites": tuple(favorite_names.name(session, str, *key) for key in [("status", s) for s in favs["statuses"]]
                           + [a.split(":", 1) for a in favs["abilities"]]),
        "reminders": len(rem["standing"]) + len(rem["notes"]) + len(rem["triggers"]) + len(rem["actives"]),
        "spells": len(ch.spells),
        "attacks": tuple((r["name"], r.get("to_hit")) for r in attacks if r["kind"] == "attack"),
        "actions": res["actions"]["max"], "reactions": res["reactions"]["max"],
        "quick": quick["cells"], "quick_names": tuple(b[1] for b in quick["buttons"]),
        "ac": _ac(defense), "modes": dict(defense["modes"]), "numbers": _numbers(session, res, sheet, items),
        "skills": len(session.view("skills")), "drives": len(book["drives"]), "courts": len(book["courts"]),
        "drives_courts": len(book["drives"]) + len(book["courts"]),
        "quirks": len(book["quirks"]) + len(book["stories"]),
        "special_attacks": sum(1 for r in attacks if r["kind"] != "attack") + len(rem["actives"]),
        "special_defences": len(defense["abilities"]),
        "gear": len(items["items"]), "feats": len(feats), "racials": len(racials),
        "class_abilities": len(class_abilities),
        "sheet_resources": sum(1 for k in ("spirit", "mana") if res[k]["max"]),
    }


def _ac(defense):
    """The AC numbers of the nine cells, "you" empty, in the order of the grid."""
    cells = pl.ac_cells(defense, GRID, YOU)
    return tuple("" if c not in cells else str(cells[c][0]) for row in GRID for c in row)


def _numbers(session, res, sheet, items):
    """The texts of the Parameters block and of the state line by their number id (morale = the bonus the scale
    gives to the rolls, package 85)."""
    out = {"number." + n: pl.number_of(sheet, items, n)[0] for n in PARAMS}
    load = items["load"]
    out["number.load"] = "%s / %s" % (load["carried_l"], load["heavy_max_l"])
    combat = session.view("combat")
    for nid, v in (("ot", res["ot"]), ("pain", res["pain"]), ("morale", combat["morale"]["bonus"]),
                   ("speed", sheet["speed"])):
        out["number." + nid] = ("%+d" if nid == "morale" and v else "%d") % int(v)
    return out


def _names(ch):
    for s in ch.statuses:
        yield s.sid, s.name
    for f in ch.feats:
        yield f.fid, f.title or f.fid
        yield "feat:" + f.fid, f.title or f.fid
