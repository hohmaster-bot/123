"""Package 57 Part 2 (owner Q405 answer: own status sources ("Soyuzniki" and any the player saves) live in the CATALOG
shared by all characters, not in one character file). Through the Session (the window runs the same calls,
app/status_window.save_as_source):
- "Sokhranit' kak istochnik..." of a sheet status: an entry of the user catalog file catalogs/statuses.json with
  own_source "Soyuzniki" (the numbers of the status: Shield of the rage example +4 Str, -2 AC, 6 rounds, aftermath
  x 2); the sheet status is linked (own_source), the source shows ONE row (the sheet record).
- a second character (another file, the same user folder) sees the source "Soyuzniki" and its entry; applied: Str
  10 -> 14, 6 rounds.
- a catalog row saved as a source: the entry copied with own_source (no sheet copy).
- a character whose status names an own source missing from the catalog opens (never blocked) with one reminder
  "status_window.own_source_missing" naming it; with the source in the catalog: no reminder.
Run: python Wp_claude/tests/app/test_p57.py"""
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.app import status_window as sw  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402

S = Suite("test_p57")
TMP = tempfile.mkdtemp(prefix="wp_p57_")
STATUSES = {e["id"]: e for e in cs.load_shipped("statuses").entries}
ALLIES = "\u0421\u043e\u044e\u0437\u043d\u0438\u043a\u0438"
RAGE = "\u042f\u0440\u043e\u0441\u0442\u044c (\u043f\u0440\u0438\u043c\u0435\u0440)"


def session(tag, name, ch=None):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, "user"))
    s.new(name, ch or ck.hero())
    return s


def user_file():
    p = os.path.join(TMP, "user", "catalogs", "statuses.json")
    if not os.path.exists(p):
        return []
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)["entries"]


def _save():
    s = session("a", "first")
    s.dispatch("apply_status", entry=STATUSES["rage_example"])
    st = next(x for x in s.character.statuses if x.name == RAGE)
    row = next(r for r in sw.rows(s, sw.ALL) if r.sid == st.sid)
    res = sw.save_as_source(s, row, ALLIES)
    e = next(x for x in user_file() if x.get("own_source") == ALLIES)
    shown = sw.rows(s, sw.GROUP + ALLIES)
    linked = next(x for x in s.character.statuses if x.sid == st.sid).own_source
    return (res.ok, e["name"], [(x["target"], x["value"]) for x in e["effects"]], e["full_ticks"], e["aftermath_rule"],
            e["aftermath_n"], linked, [(r.name, r.place) for r in shown], (sw.GROUP + ALLIES) in sw.sources(s))


S.case("save", "saved to the user catalog (own_source Soyuzniki): +4 Str, -2 AC, 6 rounds, x 2; linked; one row",
       (True, RAGE, [("stat:str", 4), ("ac", -2)], 6, "lasted", 2, ALLIES, [(RAGE, "sheet")], True))(_save)


def _second():
    s = session("b", "second")
    src = sw.GROUP + ALLIES
    rows = sw.rows(s, src)
    r = rows[0]
    s.dispatch("apply_status", entry=r.entry)
    on = next(x for x in s.character.statuses if x.name == RAGE)
    return src in sw.sources(s), [(x.name, x.place) for x in rows], dv.ability_current(s.character, "str"), on.remaining


S.case("second-character", "another character sees Soyuzniki with the entry; applied: Str 14, 6 rounds",
       (True, [(RAGE, "entry")], 14, 6))(_second)


def _catalog_row():
    s = session("c", "third")
    row = next(r for r in sw.rows(s, sw.CATALOG) if r.name == STATUSES["shaken"]["name"])
    res = sw.save_as_source(s, row, "\u0412\u0440\u0430\u0433\u0438")
    e = next(x for x in user_file() if x.get("own_source") == "\u0412\u0440\u0430\u0433\u0438")
    return res.ok, e["name"], len(s.character.statuses) == len(ck.hero().statuses), [r.place for r in sw.rows(
        s, sw.GROUP + "\u0412\u0440\u0430\u0433\u0438")]


S.case("catalog-row", "a catalog row saved as a source: copied with own_source, no sheet copy",
       (True, STATUSES["shaken"]["name"], True, ["entry"]))(_catalog_row)


def _missing():
    s = session("d", "fourth")
    s.dispatch("apply_status", entry=STATUSES["shaken"], ticks=3)
    st = next(x for x in s.character.statuses if x.source == "catalog:shaken")
    s.dispatch("set_status_group", sid=st.sid, group="\u041d\u0435\u0442 \u0442\u0430\u043a\u043e\u0433\u043e")
    s.save()
    again = Session(s.characters_dir, os.path.join(TMP, "user"))
    again.open("fourth")
    ok = Session(s.characters_dir, os.path.join(TMP, "user"))
    s2 = session("d", "fifth")
    s2.dispatch("apply_status", entry=STATUSES["rage_example"])
    s2.dispatch("set_status_group", sid=s2.character.statuses[-1].sid, group=ALLIES)
    s2.save()
    ok.open("fifth")
    return (again.character is not None, again.notes, ok.notes)


S.case("missing", "a missing own source: the character opens with one reminder naming it; a known one: none",
       (True, (("status_window.own_source_missing", ("\u041d\u0435\u0442 \u0442\u0430\u043a\u043e\u0433\u043e",)),), ()))(
    _missing)


if __name__ == "__main__":
    sys.exit(S.run())
