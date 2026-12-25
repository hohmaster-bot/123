"""Hovers of the sheet numbers (package 59, GP28; UI_WISHES 11: "reference numbers by click / hover with the source
breakdown"). No Qt: the window sets the text as the tooltip of a number; tests read it.

tip(tr, session, number, value_text=None, extra=()) -> the hover text (3-6 short lines, Russian through tr):
  1. "<name>: <value>" (the value of the sheet, or the given text such as "12 iz 139 L"),
  2. the one-line rule of RULES (i18n "tip.rule.<number>"; a pool: "tip.rule.pool"; none when the key is missing),
  3. the breakdown from the SAME data as the Sources dialog (session.view("sources")): one source -> "istochnik:
     <name>"; several -> "<name> 2 + <name> 6 = 8" (the counted rows that are not 0, wrapped to short lines),
  4. the caller's extra lines (the load items, the overload, the tower part ...), then "shchelchok - vse istochniki"
     (OT: the click opens the Injuries window, package 70).
row_name(tr, session, row) -> the name of one Sources row in words (never the raw "source." prefix, a raw key or a
  module id: GP43, GP64); record_text(tr, row) -> the kind of record ("rasovaya sposobnost'", "predmet", "pravilo").
No number is computed here: the totals and rows are the Sources view.
"""
NL = "\n"
WRAP = 60                              # characters of one breakdown line before it wraps (UI, not a rule)
SHOW_ITEMS = 4                         # load items named in the hover before "and N more" (UI)
POOL = "pool:"
OT = "ot"                              # package 70: a click on OT opens the Injuries window, not the Sources


def _label(tr, key, fallback):
    text = tr(key)
    return fallback if text == key else text


def number_title(tr, number, name=""):
    if name:
        return name
    if number.startswith(POOL):
        return number[len(POOL):]
    return _label(tr, "number." + number, number)


def row_name(tr, session, row):
    """A Sources row in words: a record by its name; "stat.<id>" the ability; "source.<id>" / "layer.<id>" the
    locale text (an attack line "<stat>_<grip>" as "Sila (odna ruka)"; a catalog training by its name); a formula
    row changed by a feat (GP42, Finesse) adds the feat: "Lov (Fekhtovanie)"."""
    raw = row["name"] if isinstance(row, dict) else str(row)
    via = tuple(row.get("via", ())) if isinstance(row, dict) else ()
    text = _raw_name(tr, session, raw)
    if isinstance(row, dict) and row.get("record") == "organisation":      # package 84 A2
        text = tr("source.organisation", name=text)
    return tr("sources.via", name=text, via=", ".join(via)) if via else text


def _raw_name(tr, session, raw):
    if raw.startswith("stat."):
        return tr(raw)
    if not raw.startswith(("source.", "layer.")):
        return raw
    rest = raw.split(".", 1)[1]
    if rest.startswith("training:") and session is not None:
        from wp.app import ui_data
        e = ui_data.catalog_entry(session, "trainings", rest[len("training:"):]) or {}
        rest = e.get("name") or rest
    text = tr(raw)
    if text != raw:
        return text
    head, sep, tail = rest.partition("_")       # an attack line "str_one": the ability and the grip
    if sep and tr("stat." + head) != "stat." + head:
        return tr("attack.line.stat_part", stat=tr("stat." + head), how=_label(tr, "attack.grip." + tail, tail))
    return _label(tr, "attack.line." + rest, rest)


def record_name(session, src):
    """A source id of an effect (a status / feat / item id ...) as the record name (package 59, P6: the DR and
    resistance entries of the combat tab); the id itself when it is no record."""
    from wp.model import source_names as sn
    ch = session.character if session is not None else None
    return (sn.name_of(ch, src) if ch is not None else "") or str(src)


def record_text(tr, row):
    """The kind column / the hover mark: the record kind (GP43) or the row kind with its RULES file."""
    rec = row.get("record", "")
    if rec:
        return tr("sources.record." + rec)
    return tr("sources.kind." + row["kind"]) + (" (%s)" % row["rule"] if row.get("rule") else "")


def _value(n):
    return str(int(n))


def breakdown(tr, session, view):
    """The breakdown lines of a Sources view (the counted rows that are not 0)."""
    rows = [r for r in view["rows"] if r["counted"] and r["value"]]
    total = int(view["total"])
    if not rows:                       # package 63 (owner Q449): all parts 0 -> the formula with its zero parts
        rows = [r for r in view["rows"] if r["counted"]]
        if not rows:
            return [tr("tip.no_sources", total=total)]
        return _join([("" if i == 0 else " + ") + _named(tr, session, r) + " 0" for i, r in enumerate(rows)]
                     + [" = " + _value(total)])
    if len(rows) == 1 and int(rows[0]["value"]) == total:
        r = rows[0]
        return [tr("tip.single", name=_named(tr, session, r))]
    parts = []
    for i, r in enumerate(rows):
        v = int(r["value"])
        sign = "" if i == 0 else (" + " if v >= 0 else " - ")
        parts.append(sign + _named(tr, session, r) + " " + _value(abs(v) if i else v))
    parts.append(" = " + _value(total))
    return _join(parts)


def _join(parts):
    """The parts of a breakdown wrapped at WRAP characters; the total stays on the last line."""
    lines, cur = [], ""
    for p in parts:
        if cur and len(cur) + len(p) > WRAP and not p.startswith(" = "):   # the total stays on its line
            lines.append(cur)
            cur = p.lstrip()
        else:
            cur += p
    return lines + ([cur] if cur else [])


def _named(tr, session, r):
    name = row_name(tr, session, r)
    rec = r.get("record", "")
    return tr("tip.record", name=name, kind=tr("sources.record." + rec)) if rec else name


def rule_line(tr, number):
    key = "tip.rule." + ("pool" if number.startswith(POOL) else number)
    text = tr(key)
    return "" if text == key else text


def _limits(tr, session, view):
    """A characteristic above the limit of a source (package 87C G4): the sum and what it counts as."""
    return [tr("tip.limit", sum=r["limit"][0], most=r["limit"][1], name=row_name(tr, session, r)) for r in view["rows"] if r.get("limit")]


def _templates(tr, session, number):
    """The base score a template made (package 87C G3): what it was before."""
    head, _sep, stat = number.partition(":")
    if head != "ability" or session.character is None:
        return []
    return [tr("tip.template", was=was, now=now, name=t.name) for t in session.character.templates for s, was, now in t.scores if s == stat]


def tip(tr, session, number, value_text=None, extra=(), name="", click=None):
    try:
        view = session.view("sources", number=number)
    except Exception:                  # noqa: BLE001 - a number without a Sources view: no hover
        return ""
    head = tr("tip.head", name=number_title(tr, number, name),
              value=value_text if value_text is not None else view["total"])
    lines = [head]
    rule = rule_line(tr, number)
    if rule:
        lines.append(rule)
    lines += breakdown(tr, session, view) + _limits(tr, session, view) + _templates(tr, session, number)
    if view.get("load"):
        lines += load_lines(tr, view["load"])
    if view.get("base"):
        lines += base_lines(tr, view["base"])
    lines += [x for x in extra if x]
    if view.get("situational"):
        lines.append(tr("tip.situational", n=len(view["situational"])))
    lines.append(click or tr("tip.click_ot" if number == OT else "tip.click"))
    return NL.join(lines)


# ------------------------------------------------------------------ extra lines of some numbers
def move_lines(tr, sheet):
    """The speed: fly / swim / climb in feet (package 36, decision 10)."""
    return tuple(tr("move.line", mode=tr("move." + m), feet=ft, quality=q) for m, ft, q, _src in sheet.get("moves", ()))


def load_lines(tr, detail):
    """The items that weigh (the first SHOW_ITEMS by weight) and the unload part (GP41)."""
    items = sorted(detail["items"], key=lambda x: -x[1])
    out = []
    if items:
        named = ", ".join(tr("tip.load_item", name=n, l=w) for n, w, _p in items[:SHOW_ITEMS])
        more = len(items) - SHOW_ITEMS
        out.append(tr("tip.load_items", items=named) + (tr("tip.more", n=more) if more > 0 else ""))
    used, cap, _over = detail["pouch"]
    if used:
        out.append(tr("tip.load_pouch", used=used, cap=cap))
    out.append(tr("tip.load_limits", light=detail["light"], heavy=detail["heavy"]))
    return out


def base_lines(tr, detail):
    """GP31: "zanyato X iz Y" and the tower part."""
    out = [tr("tip.base_used", used=detail["used"], max=detail["max"])]
    t_used, t_max, _over = detail["tower"]
    if t_max or t_used:
        out.append(tr("tip.base_tower", used=t_used, max=t_max, prof=detail["professionalism"]))
    return out
