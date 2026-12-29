"""The small card of a hit, of a damage (package 93 3.5), one for every place: the list, the techniques, the creatures, the spells with
a throw, Lite, the plate of the wheel. Qt-free. A row = an attack row (attack_rows.py) or a throw row (throw_rows.py,
creature_rolls.py): the same keys.

hit(tr, row, why) = the total, then every source that is not 0; damage(tr, session, row, maneuver) = the dice and the numbers by
their sources, the switches that are on too; crit_row = for the wheel, which shows the crit nowhere else."""
from wp.app import small_card as sc
from wp.app import strikes as st
from wp.app import roll_text as rt
from wp.app.attack_words import FIXED, line_label
from wp.i18n import numbers as num
from wp.rules_data import rules as rd

SOURCE, NEXT = "source.", "; "
QUALIFICATION, FLAT = "qualification", ("flat", "bonuses")
D20 = 20                               # the most a d20 shows
NOTE_ROWS, NOTE_WIDE = 3, 42           # a text of a technique under the card: rows, letters of a row (UI)


def big(text):
    text = str(text)
    return text[:1].upper() + text[1:]


def source_text(tr, s):
    """A source name: a record name as it is, an i18n key "source.<id>" in words (the id when no text)."""
    if not s.startswith(SOURCE):
        return s
    text = tr(s)
    return s[len(SOURCE):] if text == s else text


def _name(tr, label, sources):
    if label == QUALIFICATION:
        return tr("card.not_proficient")
    records = [s for s in sources if s and not s.startswith(SOURCE)]
    if label not in FIXED and ":" not in label and (records or label in FLAT and sources):
        return ", ".join(records or [source_text(tr, s) for s in sources if s])      # who gives it, not its kind
    return tr("card.own") if label in FLAT else line_label(tr, label)


def _lines(tr, lines):
    return tuple(sc.Row((big(_name(tr, label, sources)), sc.signed(n))) for label, n, sources in lines if n)


def why_rows(why):
    return tuple(sc.Row((big(x),)) for x in str(why or "").split(sc.NL) if x)


def hit(tr, row, why=""):
    missing = "" if row.get("available", True) else tr("card.missing", items=", ".join(row.get("missing") or ()) or "?")
    return sc.Card((tr("attack.what.hit"), sc.signed(row["to_hit"])), why_rows(missing) + why_rows(why) + _lines(tr, row["hit_lines"]),
                   note(NEXT.join(row.get("notes_hit") or ())))


def reach(tr, row):
    """How far it reaches in words; it stands beside the kind of the attack, not in the card of the hit (package 94 C9)."""
    return "%s: %s" % (tr("card.range"), tr("card.feet", n=row["range_ft"])) if row.get("range_ft") else ""


def standard(tr, row):
    """The number of a maneuver everybody has: its sources, then every armed thing; the words under them (package 94 C9)."""
    with_ = tuple(sc.Row((big(name), sc.signed(n))) for _rid, name, n in row["with"])
    more = (sc.Card((tr("card.with_thing"), ""), with_),) if with_ else ()
    return sc.Card((row["name"], sc.signed(row["number"])), _lines(tr, row["lines"]), (tr("std.tip", text=row["text"], n=row["actions"]),), more)


def of_moment(tr, session, moment):
    """The damage of an attack made already: in the log, under the last attack; None = it has none."""
    if moment is None or not moment.hits or moment.hits[0].row.get("kind") == "throw" and not st.hurts(moment.hits[0].row):
        return None
    with rd.using(moment.then):
        return damage(tr, session, moment.hits[0].row, moment.oid if moment.kind == "maneuver" else "")


def _switches(session, row, maneuver, extra=()):
    """The switches that are on and work with this row: ((dice, flat, type, name), ...)."""
    if session is None or session.character is None or row.get("kind") == "throw" and row.get("apart"):
        return rt.PLAIN, ()
    ch = session.character
    if not extra and not st.stk.on(ch):
        return rt.PLAIN, ()
    moment = st.Moment(None, "", "", "", "", (st._hit(row, maneuver),), ch)
    chosen = st._chosen(session, moment, moment.hits[0], extra)
    adds = tuple((str(s.strike.get("dice") or ""), st.stk.number(s, "flat"), str(s.strike.get("type") or ""), s.name)
                 for s in chosen if st.stk.adds(s))
    return st.mods_of(lambda key, **kw: key, chosen), adds


def _amount(tr, dice, flat, dtype=""):
    text = (("+" + dice if not dice.startswith("-") else dice) if dice else "") + (sc.signed(flat) if flat else "")
    word = rt.type_word(tr, dtype) if dtype else ""
    return " ".join(x for x in (text, word) if x)


def damage(tr, session, row, maneuver="", name="", extra=()):
    """extra = the switches a press takes besides the ones that are on; name = how the dice of the thing itself are called; "" = the name of the row."""
    mods, adds = _switches(session, row, maneuver, extra)
    with rd.using(session.character if session is not None else None):
        total = rt.damage_formula(tr, row, mods=mods)
    rows = []
    if row["dice"]:
        usual = row.get("usual", "")
        dice = tr("dice.usual", dice=row["dice"], usual=usual) if usual else row["dice"]
        rows.append(sc.Row((big(name or row.get("name") or tr("attack.unarmed")), dice)))
    rows += [sc.Row((big(source_text(tr, source) if source else note or tr("attack.what.damage")), _amount(tr, dice, flat, dtype)))
             for dice, flat, dtype, note, source in row["parts"] if dice or flat]
    rows += [sc.Row((big(who), _amount(tr, dice, flat, dtype))) for dice, flat, dtype, who in adds if dice or flat]
    word = row.get("word") or tr("attack.what.damage")
    return sc.Card((big(word), total.lstrip("+").replace("-", sc.MINUS)), tuple(rows) + _lines(tr, row["damage_lines"]),
                   note(NEXT.join(row.get("notes") or ())))


def crit_text(row):
    """"19-20 x2"."""
    low = int(row["crit_range"])
    return "%s \u00d7%d" % ("%d%s%d" % (low, sc.DASH, D20) if low < D20 else D20, row["crit_mult"])


def crit_row(tr, row):
    return sc.Row((tr("card.crit"), crit_text(row)))


def crit(tr, row):
    """The card of the word "crit" in the list."""
    rows = [sc.Row((tr("card.confirm"), sc.signed(rt.confirm_bonus(row))))]
    if row.get("confirm_lines"):                   # queue task 65: whose bonus it is
        hint = rt.crit_hint(row)
        rows += [sc.Row((tr("roll_read.confirm_part", n=row["crit_mult"]), sc.signed(hint)))] if hint else []
        rows += list(_lines(tr, row["confirm_lines"]))
    if row.get("lucky"):
        rows.append(sc.Row((tr("card.lucky"), num.plain(row["lucky"]) + "+")))
    return sc.Card((tr("card.crit"), crit_text(row)), tuple(rows))


def whole(tr, session, row, maneuver="", hits=True, hurts=True, why=(), extra=(), name=""):
    """The plate of the wheel: the hit, the crit, the damage under them; one part = only its own."""
    parts = []
    if hits:
        got = hit(tr, row)
        parts.append(got._replace(rows=got.rows + (crit_row(tr, row),)))
    if hurts:
        parts.append(damage(tr, session, row, maneuver, name=name or row.get("name") or tr("attack.unarmed"), extra=extra))
    if not parts:
        return sc.Card(rows=tuple(why))
    first = parts[0]._replace(rows=tuple(why) + parts[0].rows)
    return first._replace(more=tuple(parts[1:]))


def of_spell(tr, session, spid, moment):
    """The hit when the throw of the spell has one, the damage or the healing; None = it throws nothing."""
    if moment is None:
        return None
    row = moment.hits[0].row
    with rd.using(moment.then):
        return whole(tr, session, row, hits=bool(row["hit"]), hurts=st.hurts(row), name=next(
            (x.name for x in moment.then.spells if x.spid == spid), row["name"]))


def note(text, most=NOTE_ROWS * NOTE_WIDE):
    """A text the player must know, at most three rows."""
    text = " ".join(str(text or "").split())
    return (text if len(text) <= most else text[:most - 1].rstrip() + "\u2026",) if text else ()
