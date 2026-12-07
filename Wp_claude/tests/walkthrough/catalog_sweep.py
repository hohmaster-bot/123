"""Package 50 P2: the catalog sweep (PLAYER_WALKTHROUGH.md section 8a) through the real window (PySide6 offscreen).
On the demo character (Character > New demo character, in a temp folder; never Klementin): for every catalog kind,
entry and ready pack the catalog window buttons Add (and Buy where the entry has a price) are pressed; then the
tab that shows the new record, the changed numbers and their Sources, the statuses block, the reminders actives
and the hover of the buttons are checked and every exception is caught; then every new record is removed in the
editor mode with the Remove button of the tab (or of the statuses block) and the saved state must equal the
state before. Writes Wp_claude/tests/CATALOG_SWEEP_50.md; screenshots only for failures (the first per kind
and problem). Not part of run_all (a discovery run). Run: python Wp_claude/tests/walkthrough/catalog_sweep.py"""
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import wt_kit as k  # noqa: E402
import sweep_kit as sk  # noqa: E402

OUT = os.path.join(k.ROOT, "Wp_claude", "tests", "CATALOG_SWEEP_50.md")
ERRORS = []


def _hook(tp, val, tb):
    ERRORS.append("%s: %s" % (tp.__name__, str(val)[:160]))


def one(kit, cat, row, key, base):
    """Press key (add / buy) on one catalog row; check; remove; compare. Returns (status, problems, info)."""
    probs, info = [], {}
    page = sk.select(kit, cat, row)
    if page is None:
        return "not listed", ["the row is not in the catalog window list"], info
    b = cat.buttons[key]
    info["tip"] = b.toolTip()
    if not b.isEnabled() or b.isHidden():
        return "refused", [], info
    nums0 = sk.numbers(kit)
    act0 = set(kit.win.blocks["reminders"].active_buttons)
    n_err, n_msg = len(ERRORS), len(kit.win.messages)
    kit.win.answer, kit.win.answer_text = True, "Sweep"
    b.click()
    k.pump()
    if len(ERRORS) > n_err:
        probs.append("exception on %s: %s" % (key, ERRORS[-1]))
    after = sk.state(kit.char())
    new = sk.new_records(base, after)
    fields = sk.changed_fields(base, after)
    info["new"] = new
    info["fields"] = fields
    if not new and not fields:
        probs.append("%s pressed, nothing changed (message: %s)" % (key, " / ".join(kit.win.messages[n_msg:])[:120]))
        return "no change", probs, info
    shown = {}
    for coll, rid in new:
        tab = sk.shown_in(kit, coll, rid)
        shown[(coll, rid)] = tab
        if tab is None:
            probs.append("%s %s is shown in no tab / block" % (coll, rid))
    info["shown"] = shown
    nums1 = sk.numbers(kit)
    changed = [n for n in nums0 if nums0[n] != nums1.get(n)]
    names = {row.name} | {sk.record_name(kit.char(), c, r) for c, r in new}
    named, unnamed = [], []
    for nid in changed[:12]:
        texts = sk.sources_texts(kit, nid)
        (named if any(nm and nm in t for t in texts for nm in names) else unnamed).append(nid)
    info["numbers"] = (changed, named, unnamed)
    if unnamed:
        probs.append("numbers changed without the entry in Sources: %s" % ", ".join("%s %s" % n for n in unnamed[:6]))
    acts = set(kit.win.blocks["reminders"].active_buttons) - act0
    no_tip = [a for a in acts if not kit.win.blocks["reminders"].active_buttons[a].toolTip()]
    info["actives"] = sorted(a[1] for a in acts)
    if no_tip:
        probs.append("active buttons without a hover: %s" % ", ".join(a[1] for a in no_tip))
    if sk.ru_bad(kit, new):
        probs.append("not Russian in a shown row: %s" % "; ".join(sk.ru_bad(kit, new))[:120])
    kit.editor(True)
    not_removed = []
    for coll, rid in new:
        if not sk.remove(kit, coll, rid):
            not_removed.append("%s %s" % (coll, rid))
    kit.editor(False)
    if len(ERRORS) > n_err and not any(p.startswith("exception") for p in probs):
        probs.append("exception on remove: %s" % ERRORS[-1])
    if not_removed:
        probs.append("no Remove in the window for: %s" % ", ".join(not_removed)[:160])
    end = sk.state(kit.char())
    if row.kind == "mechanics":
        info["back"] = sk.mechanics_back(kit, cat, base)
        fields = [f for f in fields if f != "mechanics"] if info["back"] else fields
        end = sk.state(kit.char())
    if key == "buy" and "training" in fields:
        fields = [f for f in fields if f != "training"]      # the price paid; Remove gives nothing back
        info["paid"] = True
    if row.kind == "summon_templates" and not shown.get(new[0]) if new else False:
        return "out of scope", ["the creature card is not shown: the summons windows are not built (out of scope)"], info
    if fields:
        probs.append("fields changed that no Remove restores: %s" % ", ".join(fields)[:120])
    diff = [f for f in sk.diff(base, end) if not (key == "buy" and f == "training")
            and not (f == "mechanics" and info.get("back"))]
    info["diff"] = diff
    if diff and not not_removed and not fields:
        probs.append("after Remove the state differs: %s" % ", ".join(diff)[:160])
    return ("ok" if not probs else "problem"), probs, info


def sweep():
    sys.excepthook = _hook
    kit = k.Kit("cs")
    kit.act("new_demo")
    kit.win.files.save()
    name = kit.session.name
    kit.win.blocks["statuses"].set_mode("all")
    demo_char = kit.char()
    from wp.model import factory
    fresh_char = factory.new_character()   # WORKAROUND: no "New character" in the menu (walkthrough 1.1)
    cat = kit.catalog()
    out, shots = [], set()
    t0 = time.time()
    for kind, rows in list(sk.catalog_rows(kit, cat)):
        base_char = fresh_char if kind in ("classes", "packs") else demo_char
        kit.session.character = base_char
        kit.win.character_changed()
        k.pump()
        cat = kit.catalog()
        sk.show_kind(cat, kind)
        base = sk.state(base_char)
        for row in rows[:int(os.environ.get("SWEEP_LIMIT", "100000"))]:
            for key in ("add", "buy"):
                if key == "buy" and not sk.priced(kind):
                    continue
                try:
                    status, probs, info = one(kit, cat, row, key, base)
                except Exception:  # noqa: BLE001 - a crash is a finding
                    status, probs, info = "crash", [traceback.format_exc().strip().splitlines()[-1][:200]], {}
                shot = ""
                if probs and (kind, status) not in shots:
                    shots.add((kind, status))
                    shot = kit.shot("cs_%s_%s" % (kind, status.replace(" ", "_")),
                                    kit.win.page_windows["catalogs"])
                out.append((kind, row.id, row.name, key, status, probs, info, shot))
                if sk.state(kit.char()) != base:          # TEST RESET (harness, not a player step)
                    kit.session.character = base_char
                    kit.win.character_changed()
                    k.pump()
                    cat = kit.catalog()
    kit.session.character = demo_char
    kit.win.character_changed()
    base = sk.state(demo_char)
    mech = demo_char.mechanics.mid
    saved = sk.saved_equal(kit, name, base)
    kit.close()
    return out, time.time() - t0, mech, saved


NOTES = """## Checked by hand (what the grouped problems mean)

- Skills (45): the Skills tab shows a catalog skill by its id and tier in English ("acrobatics", "normal"), and the
  Skills tab has no Remove (SkillsPage is not REMOVABLE): a skill taken by mistake stays.
- Sources: "Load" names only the formula row (gear.md), not the item that adds the weight; CMB after
  Finesse names only formula rows; mana after the training "Ragmal mana" shows the raw key
  "source.training:ragmal_mana" (no text key); race abilities that change numbers (21) and classes (3) are not
  named in Sources of the changed number.
- Trainings: after Add the Training tab list of catalog trainings is empty until it is refreshed (stale list), so
  the training is shown nowhere and cannot be removed there.
- Classes and class packs: Add sets class_id / class_info; no window control removes a class. Race packs set
  race_name / base_speed; professionalism packs set the professionalism number: nothing in the window undoes them.
- Packs with trigger notes (12): the notes are shown nowhere and have no Remove.
- Mechanics: changing a chosen rule set needs the editor mode; the Add button is still enabled without a hover and
  the click is refused with a message ("turn on the editor mode").
- Latin text: the shipped sample entries (armor and shields 23, items 3, spells 2, feats 1) have English names only.
- Buy of an entry without a training price is grey with the hover "<id> has no price ..." that names the id, not the
  name.
"""


def grouped(out):
    import re
    from collections import Counter
    c = Counter()
    for kd, _i, _n, _key, st, probs, _inf, _s in out:
        if st in ("ok", "refused", "out of scope"):
            continue
        for p in probs:
            p = re.sub(r"latin: .*", "latin text", p)
            p = re.sub(r"(Sources: ).*", r"\1(numbers listed per row)", p)
            p = re.sub(r"(no Remove in the window for: \w+).*", r"\1", p)
            p = re.sub(r"^(\w+ ).*( is shown in no tab).*", r"\1(record)\2", p)
            c[(kd, p[:120])] += 1
    return [(kd, p, n) for (kd, p), n in sorted(c.items())]


def write(out, secs, mech, saved):
    from collections import OrderedDict
    by = OrderedDict()
    for kind, _id, _n, key, status, probs, info, _s in out:
        d = by.setdefault(kind, {"rows": 0, "add ok": 0, "buy ok": 0, "refused": 0, "problem": 0})
        d["rows"] += key == "add"
        if status == "ok":
            d[key + " ok"] += 1
        elif status in ("refused", "out of scope"):
            d["refused"] += 1
        else:
            d["problem"] += 1
    ok = sum(1 for r in out if r[4] == "ok")
    bad = sum(1 for r in out if r[4] not in ("ok", "refused", "out of scope"))
    ref = sum(1 for r in out if r[4] == "refused")
    lines = ["# Package 50: the catalog sweep (CATALOG_SWEEP_50)", "",
             "Generated by Wp_claude/tests/walkthrough/catalog_sweep.py (owner scenario section 8a). The demo "
             "character (Character > New demo character) in a temp folder, never Klementin. For every entry: the "
             "catalog window button Add (and Buy where the entry has a price) -> the tab / block shows the new "
             "record, the changed numbers name the entry in Sources, the new reminders actives have a hover, no "
             "exception -> Remove in the editor mode (the tab's Remove, the statuses block Remove) -> the state "
             "equals the state before. Refused = the button is grey; its hover gives the reason (listed below).",
             "", "Summary: presses %d; ok %d; refused (grey with a reason) %d; problems %d; %.0f s." % (
                 len(out), ok, ref, bad, secs),
             "Mechanics switched back to the start one through the catalog: %s. Saved file after the sweep equals "
             "the file before: %s." % (mech, saved), "",
             "Kinds classes and packs run on a character without a class (the demo has one; WORKAROUND: no 'New "
             "character' in the menu). Buy: the training paid is not given back by Remove (not counted as a "
             "difference). Mechanics: 'Remove' = Add the start rule set again in the editor mode (the rule set id and effects are "
             "compared; the record keeps 'chosen' and its name). Summon templates: out of scope.", "",
             "## Problems grouped (kind, problem type, presses)", "", k.table(grouped(out), ("kind", "problem", "presses")),
             "", "## By kind", "", k.table([(kd,) + tuple(d.values()) for kd, d in by.items()],
                                       ("kind", "entries", "add ok", "buy ok", "refused", "problem")), "",
             "## Problems (one row per press)", ""]
    rows = [(kd, i, n, key, st, "; ".join(p)[:400], s) for kd, i, n, key, st, p, _inf, s in out
            if st not in ("ok", "refused", "out of scope")]
    lines += [k.table(rows, ("kind", "id", "name", "button", "status", "problem", "screenshot")) if rows else
              "none", "", "## Refusals by reason (the hover of the grey button)", ""]
    reasons = {}
    for kd, _i, _n, key, st, _p, inf, _s in out:
        if st == "refused":
            reasons.setdefault((kd, key, inf.get("tip", "")), []).append(_i)
    lines += [k.table([(kd, key, tip or "(no hover)", len(ids), ", ".join(ids[:6])) for (kd, key, tip), ids in
                       sorted(reasons.items())], ("kind", "button", "hover reason", "count", "examples")), ""]
    lines += [NOTES]
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    return len(out), ok, ref, bad


if __name__ == "__main__":
    res = sweep()
    n, ok, ref, bad = write(*res)
    print("catalog sweep: presses %d, ok %d, refused %d, problems %d" % (n, ok, ref, bad))
    json.dumps(None)
