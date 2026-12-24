"""What a thing does, in words (package 86 F3, [OWNER]): its use, the statuses the use gives, its constant effects, its
charges; nothing countable = the beginning of its text. Qt-free; the column of the catalog and the hovers of a thing
(inventory, pouch, quick panel) all ask here.

parts(tr, ch, it, statuses, effects=None) -> the countable parts of an Item; effects = which effect records count as
    constant (None: both tabs of the item);
statuses(session) -> {status id: (name, effect records)} of the status catalog and of the sheet;
of_entry(tr, ch, entry, statuses) -> the line of a catalog entry of an item.
"""
from wp.app import change_text
from wp.app import effect_text as et
from wp.catalog import convert as cv
from wp.catalog import store as cs


def statuses(session):
    out = {}
    for e, _layer in cs.merged(session.catalog("statuses")):
        try:
            out[e["id"]] = (str(e.get("name") or e["id"]), cv.status_from_entry(e, e["id"]).effects)
        except (KeyError, ValueError, TypeError, AttributeError):      # a broken own entry: the name only
            out[e["id"]] = (str(e.get("name") or e["id"]), ())
    ch = session.character
    for st in (ch.statuses if ch is not None else ()):
        out[st.sid] = (st.name, st.effects)
    return out


def _words(tr, ch, records):
    out = []
    for r in records:
        try:
            out.append(et.effect(tr, ch, r))
        except (KeyError, ValueError, TypeError, AttributeError):
            continue
    return out


def parts(tr, ch, it, known, effects=None):
    out = []
    if it.on_use:
        out.append(", ".join(change_text.lines(tr, ch, it.on_use)))
    for sid in (it.on_use_status,):
        if sid in known:
            name, records = known[sid]
            given = _words(tr, ch, records)
            out.append(name + (": " + ", ".join(given) if given else ""))
    constant = _words(tr, ch, tuple(it.effects_off) + tuple(it.effects_on) if effects is None else effects)
    if constant:
        out.append(", ".join(dict.fromkeys(constant)))
    if it.usage is not None and it.usage.charges_max:
        out.append(tr("does.charges", n=it.usage.charges_max))
    return out


def plain(entry):
    """The text of a catalog entry in one line."""
    return " ".join(str(entry.get("desc") or entry.get("text") or entry.get("description") or "").split())


def of_entry(tr, ch, entry, known):
    try:
        it = cv.item_from_entry(dict(entry, name=str(entry.get("name") or entry["id"])), "x")
        found = parts(tr, ch, it, known)
    except (KeyError, ValueError, TypeError, AttributeError):          # a broken own entry says its text
        found = []
    return "; ".join(found) or plain(entry)
