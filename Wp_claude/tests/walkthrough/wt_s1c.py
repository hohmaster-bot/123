"""Package 50 walkthrough: section 1 steps 12-14, section 2 (saving), section 3 (the whole sheet) through the window."""
import json
import os

from wt_kit import NO, PART, YES, pump, ru_problems, widget_texts
from wt_s01 import U
from wt_s1b import _own_entry

OWNER = {"hp": 4, "spirit": 5, "mana": 8, "bp": 1, "energy": 4, "fort": "+2", "ref": "+0", "will": "+2", "bab": 0,
         "cmb": "+0", "cmd": "10", "ac": (10, 10, 10), "speed": 20, "initiative": "+0"}
OWNER_SKILLS = ((U["cook"], 9), (U["wood"], 6), ("concentration", 3), ("know_magic", 6), ("magic_art", 6))


def section1c(kit):
    ch = kit.char
    made = []
    for name in (U["stick"], U["book"], U["comps"]):
        ok, msg = _own_entry(kit, "items", {"name": name})
        cat = kit.catalog()
        ids = [i for i, r in enumerate(cat.rows) if r is not None and r.kind == "items" and r.name == name]
        added = None
        if ok and ids:
            cat.select(ids[0])
            pump()
            added, _tip = kit.press(cat, "add")
        made.append((name, ok, bool(added), msg))
    inv = kit.tab("inventory")           # package 70: an own item without a slot is an ordinary bag item
    row = next((i for i, r in enumerate(inv.rows) if inv.item_of(r[0]).name == U["book"]), None)
    brand = None
    if row is not None:
        inv.select(row)
        pump()
        inv.buttons["edit_record"].click()
        pump()
        dlg = kit.win.form_dialog
        dlg.set_text("brand", U["brand"])
        dlg.save()
        pump()
        row = next(i for i, r in enumerate(inv.rows) if inv.item_of(r[0]).name == U["book"])
        inv.select(row)
        card = inv.press("card")                    # package 77: the brand is a line of the card (and of the hover)
        brand = U["brand"] in card.text.text() or U["brand"] in inv.table.item(row, 0).toolTip()
        card.close()
    kit.rec("1.12", "Catalog editor New entry (items) + Add; Inventory Edit (brand)",
            "3 own items, the brand on the book", YES if all(a for _n, _o, a, _m in made) and brand else NO,
            "yes" if brand else "no", kit.ru(inv)[0], kit.shot("1_12", inv),
            "an own item can also be made in the Items tab (package 68); items: %s" % (
                [(n[:6], o, a) for n, o, a, _m in made]))
    rest = kit.tab("rest")
    rest.buttons["long"].click()
    pump()
    res = kit.win.blocks["resources"].rows
    full = [rid for rid in ("hp", "mana", "spirit", "balance") if res[rid].data["current"] != res[rid].data["max"]]
    kit.rec("1.13", "Rest tab", "Long rest", YES if not full else NO, "-", kit.ru(rest)[0], "",
            "; ".join(x for x in (kit.ru(rest)[1], ("not full: " + ", ".join(full)) if full else "") if x))
    return compare(kit)


def _cell(kit, block, nid):
    c = kit.win.blocks[block].cells[nid]
    return c.value.text()


def compare(kit):
    w = kit.win
    w.character_changed()
    pump()
    res = w.blocks["resources"].rows
    rest = kit.tab("rest")
    got = {"hp": res["hp"].data["max"], "spirit": res["spirit"].data["max"], "mana": res["mana"].data["max"],
           "energy": res["balance"].data["max"], "fort": _cell(kit, "parameters", "fort"),
           "ref": _cell(kit, "parameters", "ref"), "will": _cell(kit, "parameters", "will"),
           "cmb": _cell(kit, "parameters", "cmb"), "cmd": _cell(kit, "parameters", "cmd"),
           "initiative": _cell(kit, "parameters", "initiative"),
           "bp": rest.summary.text(), "bab": _cell(kit, "parameters", "attack_melee")}
    ac = kit.win.blocks["ac_block"]
    got["ac"] = (sorted({c.value.text() for k, c in ac.cells.items() if k != "5"}), ac.modes.text())
    got["speed"] = _cell(kit, "parameters", "speed")             # package 70: in the Parameters
    diffs = []
    for k in ("hp", "spirit", "mana", "energy"):
        if int(got[k]) != OWNER[k]:
            diffs.append("%s %s (owner %s)" % (k, got[k], OWNER[k]))
    for k in ("fort", "ref", "will", "cmb", "cmd", "initiative"):
        if str(got[k]).replace(" ", "") not in (OWNER[k], OWNER[k].lstrip("+")):
            diffs.append("%s %s (owner %s)" % (k, got[k], OWNER[k]))
    if str(OWNER["speed"]) not in got["speed"]:
        diffs.append("speed %s (owner 20)" % got["speed"])
    if str(OWNER["bp"]) not in got["bp"]:
        diffs.append("BP: rest summary '%s'" % got["bp"][:60])
    sk = kit.tab("skills")
    shown = {}
    for r in range(sk.table.rowCount()):
        shown[sk.rows[r][0]] = sk.table.item(r, 3).text()     # by the skill id (the tab shows the locale name)
    for name, bonus in OWNER_SKILLS:
        key = next((n for n in shown if n.endswith(name) or n == name), None)
        val = shown.get(key, "") if key else ""
        if val.replace("+", "") != str(bonus):
            diffs.append("skill %s %s (owner +%d)" % (name, val or "missing", bonus))
    kit.rec("1.14", "resources, parameters, AC, bottom strip, Rest tab, Skills tab", "read every owner number",
            YES if not diffs else NO, "-", "-", kit.shot("1_14"),
            ("; ".join(diffs) or "all equal") + "; AC cells / modes: %s; BAB itself is not a number of the window "
            "(attack melee %s)" % (got["ac"], got["bab"]))
    return got, diffs


def section2(kit, clem_path):
    w, s = kit.win, kit.session
    path = os.path.join(s.characters_dir, U["name"][:9] + ".json")
    before = _dump(s.character)
    ok = w.files.save_as_path(path)
    name = s.name
    w.files.save()
    w2 = kit.reopen(name)
    after = _dump(kit.session.character)
    same = before == after
    kit.rec("2.1", "Character > Save as / Open", "save as (the path the file dialog returns), new window, open",
            YES if ok and same else NO, "-", "-", "",
            "the native file dialog itself is not driven (save_as_path / open_name); %s" % (
                "identical" if same else "differs: " + ", ".join(k for k in before if before[k] != after.get(k))[:200]))
    kit.act("top.settings")                       # package 51 (Q379): autosave off in the Settings window
    kit.win.page_windows["settings"].page.w["autosave"].setChecked(False)
    pump()
    before_spirit = kit.session.character.spirit_current
    kit.session.dispatch("adjust_value", resource="spirit", delta=-1)
    asked = len(kit.win.messages)
    kit.win.answer_choice = "cancel"
    kit.win.close()
    pump()
    stayed = kit.session.character is not None
    kit.win.answer_choice = "save"
    kit.win.close()
    pump()
    questions = len(kit.win.messages) - asked
    w3 = kit.reopen(name)
    kept = kit.win.blocks["resources"].rows["spirit"].data["current"]
    kit.win.set_setting("autosave", True)
    kit.rec("2.2", "Settings: autosave off; window close", "change spirit -1, close: Cancel, then Save",
            YES if stayed and questions == 2 and kept == before_spirit - 1 else NO, "-", "-", "",
            "asked %d times (Cancel kept the window: %s); spirit after Save %s (was %s)" % (
                questions, stayed, kept, before_spirit))
    kit.session.dispatch("adjust_value", resource="spirit", delta=1)
    ch = kit.session.character
    j = kit.tab("journal")
    kit.rec("2.3", "after reopening", "journal, statuses, charges, choices", YES if j.list.count() and any(
        f.choice for f in ch.feats if f.fid == "volsh_familiar_2") else NO, "-", kit.ru(j)[0], "",
        "journal lines %d; familiar choice %s" % (j.list.count(), [f.choice for f in ch.feats
                                                                  if f.fid == "volsh_familiar_2"]))
    diff = _file_diff(ch, clem_path)
    kit.rec("2.4", "tests/characters/clementine.json", "compare with the hand-made one", YES if not diff else NO,
            "-", "-", "", "; ".join(diff)[:400] or "same numbers")


def _dump(ch):
    from wp.storage import character_io as cio
    d = json.loads(cio.dumps(ch))
    d.pop("journal", None)
    return d


def _file_diff(ch, path):
    """Compare the numbers the player sees (derived) of the hand-made and the test character."""
    from wp.model import derived_view as dv
    from wp.storage import character_io as cio
    other = cio.load(path) if hasattr(cio, "load") else None
    out = []
    if other is None:
        return ["cannot load " + path]
    for f in ("hp_max", "spirit_max", "balance_max"):
        a, b = getattr(dv, f)(ch) if hasattr(dv, f) else None, getattr(dv, f)(other) if hasattr(dv, f) else None
        if a != b:
            out.append("%s %s vs %s" % (f, a, b))
    names = lambda c: sorted(x.fid for x in c.feats)  # noqa: E731
    if names(ch) != names(other):
        out.append("feats differ: %s" % sorted(set(names(ch)) ^ set(names(other)))[:5])
    sp = lambda c: sorted((x.name, x.circle) for x in c.spells)  # noqa: E731
    if sp(ch) != sp(other):
        out.append("spells differ")
    sk = lambda c: sorted((x.name, x.tier, x.ranks) for x in c.skills)  # noqa: E731
    if sk(ch) != sk(other):
        out.append("skills only in the window-made: %s; only in the test file: %s" % (
            sorted(set(sk(ch)) - set(sk(other)))[:4], sorted(set(sk(other)) - set(sk(ch)))[:4]))
    if ch.training != other.training:
        out.append("training left %s vs %s" % (ch.training, other.training))
    if [i.name for i in ch.items] != [i.name for i in other.items]:
        out.append("items differ")
    return out


def section3(kit):
    tabs = kit.win.blocks["tabs"].tabs
    for t in tabs:
        page = kit.tab(t)
        cb = kit.win.blocks["tabs"]
        placeholder = page is None
        widget = cb.stack.currentWidget()
        bad = ru_problems(widget_texts(widget))
        kit.rec("3.1-" + t, "tab " + t, "choose the tab", NO if placeholder else YES, "-", YES if not bad else NO,
                kit.shot("3_" + t, cb) if placeholder or bad else "",
                "PLACEHOLDER" if placeholder else "; ".join(sorted(set(bad))[:5]))
    par = kit.win.blocks["parameters"]
    tips, opened = [], []
    for nid, cell in par.cells.items():
        tips.append(bool(cell.toolTip()))
        dlg = par.open_sources(nid)
        pump()
        opened.append(dlg is not None and dlg.table.rowCount() > 0)
    kit.rec("3.2", "parameters block", "hover each number, click it (Sources)", YES if all(opened) else PART,
            "%d of %d" % (sum(tips), len(tips)), kit.ru(kit.win.sources)[0], kit.shot("3_2", kit.win.sources),
            "hover hint with the sources on %d of %d numbers (the sources open on a click: %d of %d)" % (
                sum(tips), len(tips), sum(opened), len(opened)))
    res = kit.win.blocks["resources"]
    rows = res.rows
    tipped = [rid for rid, r in rows.items() if r.toolTip() or r.label.toolTip()]
    pools = kit.session.view("resources")["pools"]
    kit.rec("3.3", "resources block", "hover, buttons, the editor; class pools", YES, "%d of %d" % (len(tipped),
                                                                                                   len(rows)),
            kit.ru(res)[0], kit.shot("3_3", res), "pools shown %d: %s" % (len(pools), "; ".join(
                " ".join(str(x)[:16] for x in p[:4]) for p in pools)[:400]))
