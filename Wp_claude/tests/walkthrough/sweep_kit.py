"""Package 50 P2: helpers of the catalog sweep (catalog_sweep.py): the state, the new records, where a record is
shown, the numbers of the window and their Sources, Remove through the tab buttons."""
import glob
import json
import os

import wt_kit as k

IGNORE = ("log", "log_seq")           # the journal itself; id counters are compared apart (see diff)
ID_KEYS = ("iid", "fid", "sid", "tid", "did", "spid", "jid", "eid", "cid", "qid", "name")
TABS = {"items": ("inventory",), "feats": ("feats", "race"), "spells": ("spells",), "skills": ("skills",),
        "trainings": ("training",), "drives": ("drives",), "injuries": ("injuries",), "weapons": ("training",),
        "quirks": ("narrative",), "quests": ("narrative",), "courts": ("narrative",), "stories": ("narrative",)}


def state(ch):
    from wp.storage import character_io as cio
    d = json.loads(cio.dumps(ch))
    d = d.get("character", d)
    return {f: v for f, v in d.items() if f not in IGNORE}


def _rid(e):
    if not isinstance(e, dict):
        return None
    for key in ID_KEYS:
        if key in e and isinstance(e[key], str):
            if key == "name" and e.get("sub") and not e["name"].endswith(":" + e["sub"]):
                return e["name"] + ":" + e["sub"]
            return e[key]
    return None


def _ids(v):
    if not isinstance(v, list):
        return None
    ids = [_rid(e) for e in v]
    return None if v and any(i is None for i in ids) else ids


def new_records(base, after):
    out = []
    for f, v in after.items():
        a, b = _ids(v), _ids(base.get(f))
        if a is None or b is None:
            continue
        out += [(f, i) for i in a if i not in b]
    return out


def changed_fields(base, after):
    """Fields that changed other than by new records (a list with only new records is not listed)."""
    out = []
    for f, v in after.items():
        if f.endswith("_counter") or v == base.get(f):
            continue
        a, b = _ids(v), _ids(base.get(f))
        if a is not None and b is not None:
            old = [e for e in v if _rid(e) in b]
            if old == base.get(f):
                continue
        out.append(f)
    return out


def diff(base, end):
    return [f for f in end if f not in base or end[f] != base[f]
            if not f.endswith("_counter")] + [f for f in base if f not in end]


def priced(kind):
    from wp.catalog import schema
    t = schema.TAKE.get(kind, {})
    return "price" in t or "price_rule" in t


def catalog_rows(kit, cat):
    from wp.app import ui_data
    for kind in ui_data.catalog_kinds():
        packs = kind == "packs"
        cat.show_packs(packs)
        if not packs:
            cat.types.setCurrentIndex(ui_data.catalog_kinds().index(kind) + 1)
        cat.search.setText("")
        k.pump()
        yield kind, [r for r in cat.rows if r is not None and (packs or r.kind == kind)]


def select(kit, cat, row):
    return cat if kit.cat_select(cat, row.kind, row.id, packs=row.kind == "packs") else None


def numbers(kit):
    """Every number of the window with a Sources opener: (block, nid) -> text."""
    w, out = kit.win, {}
    for blk in ("parameters", "ac_block", "bottom_strip"):
        for key, c in w.blocks[blk].cells.items():
            out[(blk, c.nid)] = c.value.text()
    for rid, r in w.blocks["resources"].rows.items():
        out[("resources", rid)] = str(r.data.get("max")) if isinstance(r.data, dict) else str(r.data)
    return out


def sources_texts(kit, nid):
    blk, n = nid
    dlg = kit.win.blocks[blk].open_sources(n)
    k.pump()
    if dlg is None:
        return []
    t = dlg.table
    return [t.item(r, c).text() for r in range(t.rowCount()) for c in range(t.columnCount()) if t.item(r, c)]


def record_name(ch, coll, rid):
    for e in getattr(ch, coll, ()) or ():
        for key in ID_KEYS:
            v = getattr(e, key, None)
            if isinstance(v, str):
                sub = getattr(e, "sub", "")
                if (v + ":" + sub if key == "name" and sub and not v.endswith(":" + sub) else v) == rid:
                    return getattr(e, "name", "") or ""
                break
    return ""


def _row_texts(page, i):
    t = page.table
    return [t.item(i, c).text() for c in range(t.columnCount()) if t.item(i, c)]


def shown_in(kit, coll, rid):
    """(where, texts) of the first tab / block that shows the record, or None."""
    if coll == "statuses":
        st = kit.win.blocks["statuses"]
        st.set_mode("all")
        return ("statuses block", k.widget_texts(st)) if rid in st.rows else None
    if coll == "pools":
        res = kit.win.blocks["resources"]
        for key, r in res.rows.items():
            texts = k.widget_texts(r)
            if key.endswith(":" + rid) or any(rid in t for t in texts):
                return ("resources block", texts)
    for tid in TABS.get(coll, ()):
        page = kit.tab(tid)
        if page is None:
            continue
        for i, r in enumerate(page.rows):
            if r and (r[0] == rid or rid in [str(x) for x in r]):
                return (tid, _row_texts(page, i))
        for i, r in enumerate(getattr(page, "cat_rows", ()) or ()):
            if r and r[0] == rid:
                t = page.catalog
                return (tid, [t.item(i, c).text() for c in range(t.columnCount()) if t.item(i, c)])
    for tid in ("race", "narrative", "feats"):        # fallback: the record's text anywhere on a likely tab
        page = kit.tab(tid)
        texts = k.widget_texts(page) if page is not None else []
        if any(rid in t for t in texts):
            return (tid + " (text)", [t for t in texts if rid in t])
    texts = k.widget_texts(kit.win)
    if any(rid in t for t in texts):
        return ("main window (text)", [t for t in texts if rid in t])
    return None


def ru_bad(kit, new):
    bad = []
    for coll, rid in new:
        got = shown_in(kit, coll, rid)
        if got is not None:
            bad += k.ru_problems([t for t in got[1] if t])
    return sorted(set(bad))[:4]


def _gone(kit, coll, rid):
    return rid not in (_ids(state(kit.char()).get(coll)) or [])


def remove(kit, coll, rid):
    """Remove one record with the window's Remove button (editor mode). True when it is gone."""
    if _gone(kit, coll, rid):
        return True
    if coll == "statuses":
        st = kit.win.blocks["statuses"]
        st.set_mode("all")
        row = st.rows.get(rid)
        w = row["box"].menu().acts.get("remove") if row else None      # package 72: the menu of the box
        if w is None:
            return False
        w.trigger()
        k.pump()
        return _gone(kit, coll, rid)
    for tid in TABS.get(coll, ()):
        page = kit.tab(tid)
        b = None if page is None else page.buttons.get("remove_taken")
        if b is None:
            continue
        cat = getattr(page, "catalog", None)
        if tid == "training" and cat is not None:
            for i, r in enumerate(getattr(page, "cat_rows", ()) or ()):
                if r and r[0] == rid:
                    cat.setCurrentCell(i, 0)
                    k.pump()
                    break
        else:
            for i in range(len(page.rows)):
                page.select(i)
                k.pump()
                if page.removable() == (coll, rid):
                    break
            else:
                continue
        if page.removable() != (coll, rid) or not b.isEnabled() or b.isHidden():
            continue
        b.click()
        k.pump()
        if _gone(kit, coll, rid):
            return True
    return False


def show_kind(cat, kind):
    from wp.app import ui_data
    cat.show_packs(kind == "packs")
    if kind != "packs":
        cat.types.setCurrentIndex(ui_data.catalog_kinds().index(kind) + 1)
    k.pump()


def mechanics_back(kit, cat, base):
    """Catalog > Mechanics: Add the start rule set again (the way back). True when the state equals the start."""
    mid = base["mechanics"]["mid"]
    if not kit.cat_select(cat, "mechanics", mid):
        return False
    kit.win.answer = True
    kit.editor(True)                 # changing a chosen rule set needs the editor mode (the window says so)
    cat.buttons["add"].click()
    k.pump()
    kit.editor(False)
    now, was = state(kit.char())["mechanics"], base["mechanics"]
    # the rule set (id and effects); Add also marks it chosen and stores its name (no way back to "not chosen")
    return (now.get("mid"), now.get("effects")) == (was.get("mid"), was.get("effects"))


def saved_equal(kit, name, base):
    """Character > Save, then the file read back equals the start state (id counters aside)."""
    from wp.storage import character_io as cio
    kit.win.files.save()
    k.pump()
    paths = [p for p in glob.glob(os.path.join(kit.chars, "*.json")) if os.path.basename(p).startswith(name[:4])]
    if not paths:
        return "no file found"
    got = state(cio.load(paths[0]))
    d = diff(base, got)
    return "yes" if not d else "no: " + ", ".join(d)[:160]
