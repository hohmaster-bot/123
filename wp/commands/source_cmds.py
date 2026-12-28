"""Manual source rows of sheet numbers (package 34, model/sources.py): source_add(number, name, value),
source_edit(sid, name, value), source_toggle(sid, on), source_remove(sid). Journaled and undoable like every command;
the Session lets them run only in the editor mode (EDITOR_ONLY). A row of a number without an effect target (the
effects of a status) is refused: that number's sources are read-only (temp HP has the target temp_hp: package 35). The derived total is never written (the owner corrects a derived
row with a manual row)."""
from dataclasses import replace

from wp.commands.base import CommandError, command, commit
from wp.model import ids
from wp.model import source_row as sr
from wp.model import sources
from wp.model.source_row import SourceRow

EDITOR_ONLY = ("source_add", "source_edit", "source_toggle", "source_remove", "source_reset", "source_correct")


def _row(ch, sid):
    r = next((x for x in ch.source_rows if x.sid == sid), None)
    if r is None:
        raise CommandError("no source row %r" % (sid,), "not_found", values=("source_rows", sid))
    return r


def _btype(btype):
    from wp.core import bonuses as bo
    if btype and btype not in bo.TYPES:
        raise CommandError("no bonus type %r" % (btype,), "not_allowed", values=(btype,), allowed=tuple(sorted(bo.TYPES)))
    return "" if btype == bo.FLAT else str(btype)


def _formula(formula):
    from wp.model import formulas as fx
    text = str(formula or "").strip()
    if text:
        try:
            fx.validate(text)
        except Exception as e:         # noqa: BLE001 - whatever is wrong with the text, the player hears it
            raise CommandError("bad formula %r: %s" % (text, e), "bad_formula", values=(text,))
    return text


def _put(ch, row):
    return replace(ch, source_rows=tuple(row if x.sid == row.sid else x for x in ch.source_rows))


@command
def source_add(ch, number="", name="", value=0, when="", btype="", formula=""):
    """when = a condition ("against paralysis": never in the total); btype = the bonus type; formula instead of the value
    (package 94)."""
    if not sources.known(ch, number):
        raise CommandError("no sheet number %r" % (number,), "unknown_number", values=(number,))
    if not sr.target_of(number)[0]:
        raise CommandError("the sources of %s are read-only" % number, "sources_read_only", values=(number,))
    if not str(name).strip():
        raise CommandError("a source row needs a name", "source_name_needed")
    sid = ids.make_id(name, (x.sid for x in ch.source_rows))
    row = SourceRow(sid, number, str(name).strip(), int(value), True, str(when).strip(), _btype(btype), _formula(formula))
    return commit(replace(ch, source_rows=ch.source_rows + (row,)), "source_add",
                  "%s: %s %+d" % (number, row.name, row.value), {"id": sid})


@command
def journal_note(ch, text=""):
    """A note of the player in the journal (package 35 P2, the Journal tab): the text lives in its journal line
    (params); the character counts the notes (journal_notes) so the line is a change like every command."""
    if not str(text).strip():
        raise CommandError("a note needs a text", "note_needs_text")
    return commit(replace(ch, journal_notes=ch.journal_notes + 1), "journal_note", "note")


@command
def source_edit(ch, sid="", name=None, value=None, when=None):
    r = _row(ch, sid)
    if name is not None and not str(name).strip():
        raise CommandError("a source row needs a name", "source_name_needed")
    r2 = replace(r, name=r.name if name is None else str(name).strip(), value=r.value if value is None else int(value),
                 when=r.when if when is None else str(when).strip())
    return commit(_put(ch, r2), "source_edit", "%s: %s %+d" % (r2.number, r2.name, r2.value))


@command
def source_toggle(ch, sid="", on=True):
    r = _row(ch, sid)
    return commit(_put(ch, replace(r, on=bool(on))), "source_toggle", "%s: %s %s" % (r.number, r.name,
                                                                                    "on" if on else "off"))


@command
def source_correct(ch, number="", row="", name="", delta=0):
    """Package 94 B.10: another number typed over a derived row ("Base +2" -> "+4"): one manual row beside it keeps the difference
    (the derived row itself is never written); typed again = the same row changes, a difference of 0 = it goes."""
    sid = next((x.sid for x in ch.source_rows if x.number == number and x.of_row == row), None)
    if sid is None:
        got = source_add(ch, number, name, delta)
        new = got.state
        made = _row(new, got.info["id"])
        return commit(_put(new, replace(made, of_row=str(row))), "source_correct", "%s: %s %+d" % (number, made.name, made.value),
                      {"id": made.sid})
    old = _row(ch, sid)
    value = old.value + int(delta)
    new = _put(ch, replace(old, value=value)) if value else replace(ch, source_rows=tuple(x for x in ch.source_rows if x.sid != sid))
    return commit(new, "source_correct", "%s: %s %+d" % (number, old.name, value), {"id": sid})


@command
def source_reset(ch, number=""):
    """"As the rules say" (package 94 B.10): every manual row of the number goes, one undo."""
    left = tuple(x for x in ch.source_rows if x.number != number)
    if left == ch.source_rows:
        raise CommandError("%s has no manual rows" % number, "nothing_to_reset", values=(number,))
    return commit(replace(ch, source_rows=left), "source_reset", "%s: as the rules say" % number)


@command
def source_remove(ch, sid=""):
    r = _row(ch, sid)
    return commit(replace(ch, source_rows=tuple(x for x in ch.source_rows if x.sid != sid)), "source_remove",
                  "%s: %s removed" % (r.number, r.name))
