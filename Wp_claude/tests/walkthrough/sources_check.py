"""Package 50 P3: the sources check of Klementin through the window (PySide6 offscreen).
A copy of Wp_claude/tests/characters/clementine.json is opened with Character > Open (a temp folder); every number
of the window that opens Sources on a click (parameters, AC cells, bottom strip, resources and pools) is clicked and
every row of the dialog (show all on) is classified: which record of which list it names (race abilities, class
abilities, feats, items, statuses, trainings, quirks, the rule set) and its kind (rule formula / stored in the sheet
/ effect of a record / manual). Numbers without a Sources dialog (skills, base slots, professionalism) are rows too.
The shipped class abilities are read against D-SRC2 (RULES/catalog.md "Sources by design"). Writes
Wp_claude/tests/SOURCES_50.md. Not part of run_all. Run: python Wp_claude/tests/walkthrough/sources_check.py"""
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import wt_kit as k  # noqa: E402

CLEM = os.path.join(k.ROOT, "Wp_claude", "tests", "characters", "clementine.json")
OUT = os.path.join(k.ROOT, "Wp_claude", "tests", "SOURCES_50.md")
LISTS = {"race": "race abilities", "class": "class abilities"}
OK, FIND, NOTE = "OK", "FINDING", "note"
# stored base values the owner types in the sheet by design (not a change with a source): ability scores, level
BASE_STORED = ("ability", "level", "size", "base_speed")


def records(kit):
    """label -> [(list, record id, record kind)] of every record that can carry effects."""
    from wp.app import ui_data
    ch = kit.char()
    out = {}

    def put(label, lst, rid, kind):
        if label:
            out.setdefault(label, []).append((lst, rid, kind))
    for f in ch.feats:
        lst = LISTS.get(f.source.split(":")[0], "feats")
        kind = "conditional (%s)" % f.condition_tag if f.condition_tag != "none" else (
            "stance" if f.is_stance else "permanent")
        put(f.title, lst, f.fid, kind)
        put(f.fid, lst, f.fid, kind)
    for s in ch.statuses:
        put(s.name, "statuses", s.sid, "status (%s)" % ("on" if s.active else "off"))
        put(s.sid, "statuses", s.sid, "status (%s)" % ("on" if s.active else "off"))
    for i in ch.items:
        put(i.name, "items", i.iid, "item")
    for t in ch.trainings:
        e = ui_data.catalog_entry(kit.session, "trainings", t.tid) or {}
        put(e.get("name", t.tid), "trainings", t.tid, "permanent")
        put(t.tid, "trainings", t.tid, "permanent")
    for q in ch.quirks:
        put(getattr(q, "name", ""), "quirks", getattr(q, "qid", ""), "quirk")
    if ch.mechanics.name:
        put(ch.mechanics.name, "rule set", ch.mechanics.mid, "rule set")
    return out


def numbers(kit):
    """(where, caption, opener) of every number with a Sources dialog."""
    from wp.ui import strip_logic as sl
    from wp.ui.sources_dialog import open_sources
    w, out = kit.win, []
    for blk in ("parameters", "ac_block"):
        for key, c in w.blocks[blk].cells.items():
            out.append(("%s %s" % (blk, c.nid), c.caption.text(), c.value.text(),
                        lambda b=w.blocks[blk], n=c.nid: b.open_sources(n)))
    state = w.blocks["identity"].state             # package 70: OT, pain, morale and the weight of the header
    for nid, c in state.cells.items():
        out.append(("state line %s" % sl.number_of(nid), nid, c.text(), lambda n=sl.number_of(nid): open_sources(w, n)))
    res = w.blocks["resources"]
    for rid, r in res.rows.items():
        mx = r.data.get("max") if isinstance(r.data, dict) else r.data
        out.append(("resources " + rid, rid, str(mx), lambda x=rid: res.open_sources(x)))
    return out


def classify(row, recs):
    """(record, list, kind, verdict, note) of one dialog row (the view row of the same index)."""
    kind, label, value = row["kind"], row["id"], row["value"]
    if kind == "rule":
        return ("-", "rules formula", "rule (%s)" % row["rule"], OK, "a formula of RULES (base, ability modifier, "
                                                                       "level), not a change")
    if kind == "manual":
        return ("-", "-", "manual", FIND, "a manual correction typed in the editor mode: no record")
    if kind == "stored":
        if label.startswith(BASE_STORED):
            return ("-", "sheet", "stored base", OK, "a base value of the sheet")
        return ("-", "sheet (stored field '%s')" % label, "stored", FIND if value else NOTE,
                "a number typed in the sheet editor with no record (D-SRC: the change must sit in a record)"
                if value else "0: nothing stored")
    hits = recs.get(label) or recs.get(re.sub(r"^source\.", "", row["name"])) or []
    if not hits:
        if label in ("morale",):
            return ("-", "statuses (morale)", "effect", OK if not value else NOTE,
                    "the morale of the active statuses (combat.md)")
        return ("?", "?", "effect", FIND, "the effect label '%s' names no record of any list" % label)
    lists = sorted(set(h[0] for h in hits))
    ids = sorted(set(h[1] for h in hits))
    if len(ids) > 1:
        return (", ".join(ids), ", ".join(lists), "effect", FIND, "the label names %d records" % len(ids))
    return (ids[0], lists[0], hits[0][2], OK, "")


def check_numbers(kit):
    recs = records(kit)
    rows = []
    for where, cap, val, opener in numbers(kit):
        try:
            dlg = opener()
        except Exception as e:  # noqa: BLE001 - the click raises in the window: a finding
            rows.append((where + " = " + val, "-", "-", "-", "-", FIND, "a click on the number RAISES in the window: "
                         "%s: %s" % (type(e).__name__, str(e)[:80])))
            continue
        k.pump()
        if dlg is None:
            you = where.endswith("ac:5")
            rows.append((where, val, "-", "-", "-", NOTE if you else FIND,
                         "the cell 'you' of the doll: no Sources by design" if you else "no Sources dialog opens"))
            continue
        dlg.show_all.setChecked(True)
        k.pump()
        try:
            view = kit.session.view("sources", number=dlg.number)
        except Exception as e:  # noqa: BLE001 - a number the dialog cannot show is a finding
            rows.append((where + " = " + val, "-", "-", "-", "-", FIND, "the dialog opens but shows no rows: %s "
                         "(dialog text: %s)" % (getattr(e, "reason", e), dlg.total.text() or dlg.message.text())))
            continue
        shown = dlg.table.rowCount()
        for i, r in enumerate(view["rows"]):
            if not r["value"] and r["kind"] != "manual":
                continue
            text = dlg.table.item(i, 0).text() if i < shown and dlg.table.item(i, 0) else "?"
            rec, lst, kind, verdict, note = classify(r, recs)
            if verdict == OK and text.startswith("source."):
                verdict, note = FIND, (note + "; " if note else "") + "the dialog shows the raw prefix 'source.' "                    "before the record name (the effect label is not a text key)"
            if verdict == OK and re.match(r"^[a-z_.:]+$", text) and text not in ("-",):
                verdict, note = FIND, (note + "; " if note else "") + "the dialog shows the raw key '%s'" % text
            rows.append((where + " = " + val, "%s %+d" % (text, r["value"]), rec, lst, kind, verdict, note))
    return rows


def no_dialog(kit):
    """Numbers of the window that open no Sources: skills, base slots, professionalism, the class tab."""
    rows = []
    sk = kit.tab("skills")
    for r in range(sk.table.rowCount()):
        name, bonus = sk.table.item(r, 0).text(), sk.table.item(r, 3).text()
        rows.append(("skill " + name + " = " + bonus, "-", "-", "-", "-", FIND,
                     "the Skills tab has no Sources for a skill bonus (ranks, tier, ability, racial / class bonuses "
                     "are not shown by record)"))
    tv = kit.session.view("training")
    rows.append(("base slots = %s" % (tv.get("base_slots"),), "-", "-", "-", "-", FIND,
                 "base slots have no Sources (where the +4 of the tower comes from is not shown)"))
    texts = " ".join(k.widget_texts(kit.win)) + " ".join(k.widget_texts(kit.tab("feats")))
    prof = kit.char().professionalism
    rows.append(("professionalism = %s" % prof, "-", "-", "-", "-", FIND,
                 "the professionalism number is shown nowhere in the window"))
    tower = bool(re.search(u"\u0411\u0430\u0448\u043d\u044f: \u0437\u0430\u043d\u044f\u0442\u043e", texts))
    has = any(f.fid == "volsh_tower" for f in kit.char().feats)
    rows.append(("tower line", "-", "volsh_tower" if has else "(no tower at professionalism %s)" % prof,
                 "class abilities", "-", OK if tower else FIND,
                 "'Bashnya: zanyato X iz Y slotov' shown: %s (walkthrough 7.3 / 7.4: with the tower at "
                 "professionalism 2 the line is not shown either; the Class tab is a placeholder)" % tower))
    return rows


TEMP_WORDS = (u"\u0440\u0430\u0443\u043d\u0434", u"\u043c\u0438\u043d\u0443\u0442", u"\u0434\u043e \u043a\u043e\u043d\u0446\u0430",
              u"\u043d\u0430 \u0432\u0440\u0435\u043c\u044f", u"\u043f\u043e\u043a\u0430")          # round, minut, until end, for a time, while
BONUS = re.compile(u"(\u0431\u043e\u043d\u0443\u0441|\\+\\d|\u0448\u0442\u0440\u0430\u0444|-\\d)")  # bonus / +N / penalty


CHECK = "check"
HAND = {   # read by hand in package 50 (the text of the ability against its data)
    "volsh_tower": (OK, "permanent: +2 base slots per professionalism from the 2nd, counted (D-SRC2 OK); the "
                        "heuristic hit 'poka' in the text"),
    "otst_unstable": (OK, "permanent: spell resistance 10 + the pool, counted (D-SRC2 OK)"),
    "volsh_bond_armor_2": (FIND, "the text removes the balance penalty of casting in the focus armor; nothing in "
                                 "the data counts it (no effect, no rule switch)"),
    "koldun_discard_materials": (FIND, "the text grants the trait 'discard materials' as a bonus one; the data grants "
                                       "nothing (no brought record)"),
    "volsh_language": (OK, "a language choice (text): languages are typed in the sheet; no number"),
    "volsh_school_enchantment_1": (OK, "a penalty on enemies under the field mark: text only, nothing of the sheet"),
}


def class_data():
    """D-SRC2 over the shipped class abilities: temporary -> a status made on use; permanent -> counted (effects);
    on / off -> a conditional buff (a status the player turns on)."""
    path = os.path.join(k.ROOT, "wp", "catalog", "data", "class_abilities", "core.json")
    d = json.load(open(path, encoding="utf-8"))
    rows = []
    for e in d["entries"] if isinstance(d, dict) else d:
        text = e.get("text", "")
        has_eff, has_st, has_act = bool(e.get("effects")), bool(e.get("statuses")), bool(e.get("actives"))
        temp = any(w in text for w in TEMP_WORDS)
        bonus = bool(BONUS.search(text))
        if has_eff and temp:
            v, note = FIND, "the text sounds temporary but the effect is permanent on the ability (D-SRC2: a status)"
        elif has_st and not has_act:
            v, note = NOTE, "statuses given with the ability (the player turns them on): an on / off buff, D-SRC2 OK"
        elif bonus and not (has_eff or has_st or e.get("numbers") or e.get("pools") or e.get("usage")):
            v, note = FIND, "the text names a bonus or a penalty but nothing counts it (no effects / statuses)"
        else:
            continue
        if e["id"] in HAND:
            v, note = HAND[e["id"]]
        elif v == FIND:
            v, note = CHECK, "heuristic, not read by hand: " + note
        rows.append((e["id"], e.get("name", ""), "effects" if has_eff else "-", "statuses" if has_st else "-",
                     "actives" if has_act else "-", v, note))
    return rows


def run():
    kit = k.Kit("src")
    os.makedirs(kit.chars, exist_ok=True)
    shutil.copy(CLEM, os.path.join(kit.chars, "clementine.json"))
    kit.win.files.open_name("clementine")
    k.pump()
    rows = check_numbers(kit) + no_dialog(kit)
    cls = class_data()
    kit.close()
    return rows, cls


def write(rows, cls):
    f = sum(1 for r in rows if r[5] == FIND)
    fc = sum(1 for r in cls if r[5] == FIND)
    lines = ["# Package 50: the sources check (SOURCES_50)", "",
             "Generated by Wp_claude/tests/walkthrough/sources_check.py. Klementin (a copy of "
             "tests/characters/clementine.json) opened in the window; every number with a Sources dialog is clicked "
             "('show all' on, rows with value 0 left out) and each contribution is classified against D-SRC / D-SRC2 "
             "(RULES/catalog.md 'Sources by design').", "",
             "Summary: contributions and numbers %d; findings %d. Class ability data rows listed %d; findings %d." % (
                 len(rows), f, len(cls), fc), "",
             "## Every number of Klementin", "",
             k.table(rows, ("number", "contribution", "source record", "list", "kind", "OK / finding", "note")), "",
             "## Shipped class abilities against D-SRC2 (only rows worth a look)", "",
             "A heuristic over the text (time words, a bonus or a penalty named) and the data (effects / statuses / "
             "actives); rows read by hand carry OK / FINDING, the others 'check' (not counted as findings).", "",
             k.table(cls, ("id", "name", "effects", "statuses", "actives", "OK / finding", "note")), ""]
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    return len(rows), f, len(cls), fc


if __name__ == "__main__":
    print("sources: rows %d, findings %d; class data rows %d, findings %d" % write(*run()))
