"""The content tabs of the right column without Qt (package 35 P4; UI_WISHES "Classic screen v2" point 9). Pure
functions over the views: each gives the rows of one tab's table (tuples of texts / numbers) and its summary values.
No game number is computed here: every number comes from a view (the core); the tables only arrange them.
Game-module neutrality (package 35): no class, race, weapon group or country name is written here; catalogs are
listed by their data.
"""
# UI_WISHES 9: an "expand to full screen" button; package 79: also every tab that takes the whole window by itself
HEAVY = ("skills", "inventory", "pouch", "doll", "base", "training", "downtime", "catalogs",
         "class", "race", "feats", "abilities", "narrative", "drives", "journal")


def injury_rows(view):
    """(id, name, severity, heal rating, permanent, charges "cur/max")."""
    return [(j.jid, j.name, j.severity, j.heal_rating, j.permanent, "%d/%d" % (j.charges.current, j.charges.max))
            for j in view["injuries"]]


def drive_rows(view):
    """(id, name, type, level, principle, quest state, comfort received, reminder flags)."""
    return [(d["did"], d["name"], d["type"], d["level"], d["principle"], d["quest_state"], d["comfort_received"],
             d["principle_missing"] or d["quest_missing"]) for d in view["drives"]]


def drive_summary(view):
    s = view["drive_summary"]
    return s["distributed"], s["start_points"], tuple(s["reminders"])


def item_rows(ch_items, views):
    """(id, name, weight L, quantity, worn, in hands, state) of every item: the record from the character, the
    state from the items view (dv.item_view)."""
    by_id = {v.iid: v for v in views}
    return [(it.iid, by_id[it.iid].title or it.name, it.weight_l, by_id[it.iid].quantity, it.equipped, it.in_hands, by_id[it.iid].state)
            for it in ch_items]


def training_summary(view):
    """(training points, level, base slots, reactions, comfort "cur/max", attention)."""
    c = view["comfort"]
    return (view["training"], view["level"], view["base_slots"], view["reactions"],
            "%d/%d" % (c["current"], c["max"]), view["attention"])


def qualification_rows(ch_items, views):
    """(id, name, top level, level bought) of the items with a qualification (gear.md "Qualification N", 50 training
    per level; package 43 P4: the top is N or the highest qualification ability level), from the items view."""
    by_id = {v.iid: v for v in views}
    return [(it.iid, it.name, by_id[it.iid].qualification_top, by_id[it.iid].qualification_level) for it in ch_items
            if by_id[it.iid].qualification_top]


def qualification_lines(abilities, have, tr):
    """((text, active), ...) of the qualification abilities of an item view (package 43 P4, owner decision 3): the text
    is always shown; an inactive one says why: "needs qualification N" (level not bought) or "not in a slot"."""
    out = []
    for _aid, text, active, level in abilities:
        line = tr("qualification.ability", level=level, text=text)
        why = "" if active else tr("qualification.need", level=level) if have < level else tr("qualification.not_worn")
        out.append(("%s (%s)" % (line, why) if why else line, bool(active)))
    return tuple(out)


def rest_rows(view):
    """(option id, BP cost) of the short rest options that have something to restore."""
    return [(o, int(c)) for o, c in view["options"]]


def label(tr, key, fallback):
    """tr(key), or the fallback when the locale has no such key (tr gives the key back)."""
    text = tr(key)
    return fallback if text == key else text


def skill_name(tr, name):
    """Package 50 (GP63): a catalog skill by its locale name ("skill.<id>"); a family skill "<id>:<sub>" as
    "<family name>: <sub>"; an own skill (a typed name) as it is."""
    family, _, sub = name.partition(":")
    base = label(tr, "skill." + family, family)
    return base + ": " + sub if sub else label(tr, "skill." + name, name)


def skill_rows(view):
    """(name, tier, ranks, bonus)."""
    return [(n, t, r, b) for n, t, r, b in view]


def spell_rows(spells):
    """Package 42 P5: the spells grouped by circle: a title row ("", circle, "", (), (), "") before the spells of each
    circle (circle order, then the order taken), then (spid, circle, name, classes, ((upgrade, slots), ...), text)."""
    out = []
    for c in sorted({int(s.circle) for s in spells}):
        out.append(("", c, "", (), (), ""))
        out += [(s.spid, c, s.name, tuple(s.classes), tuple((u.name, int(u.slots)) for u in s.upgrades), s.text)
                for s in spells if int(s.circle) == c]
    return out


def time_lines(tr, price):
    """What the cast takes of a round of the fight (queue task 40)."""
    if price is None:
        return []
    if price.long:
        return [tr("cast.time_long")]
    if price.reactions:
        return [tr("cast.time_reactions", n=price.reactions)]
    if price.now:
        return [tr("cast.time_split", n=price.actions, now=price.now)]
    return [tr("cast.time_actions", n=price.actions)] + ([tr("warning.cast_rounds", values=(price.rounds,))] if price.rounds > 1 else [])


def peace(key, o):
    """Outside a fight a cast adds no overload, so its price does not name it (the owner, 29 Dec 2026)."""
    return key if o.get("overload") is not None else key + "_peace"


def cast_lines(tr, o):
    """Package 51 (G4): the hover / result lines of a cast offer (ui_data.cast_offer): only its numbers, no rule here."""
    lines = [tr("cast.circle", n=o["circle"])]
    if o.get("spell_dc") is not None:
        lines.append(tr("cast.spell_dc", n=o["spell_dc"]))
    if o.get("cantrips") is not None and int(o["circle"]) == 0:
        lines.append(tr("cast.cantrips", cur=o["cantrips"][0], max=o["cantrips"][1]))
    if o.get("refusal") is not None:
        return lines
    lines.append(tr(peace("cast.cost", o), mana=o["mana"], balance=o["balance"], overload=o["overload"]))
    lines += time_lines(tr, o.get("price"))
    if o.get("slot") is not None:
        lines.append(tr("cast.slot", n=o["slot"]))
    if o.get("mana_penalty"):
        lines.append(tr("cast.penalty", n=o["mana_penalty"]))
    if o.get("ot"):
        lines.append(tr("cast.short", ot=o["ot"], pain=o["pain"], dc=o["concentration_dc"]))
    else:
        lines.append(tr("cast.no_concentration"))
    if o.get("failure_applies"):
        lines.append(tr("cast.failure", pct=o["failure_pct"], mode=tr("cast.mode." + o["failure_mode"])))
    return lines


def feat_rows(sheet):
    """(id, title, charges, cooldown) of the character's feats; the cooldown in words "left / rounds", "" = it has none
    (package 87B: every row said "(0, 0)")."""
    return [(fid, title, ch, "%d / %d" % tuple(cd) if cd is not None and any(cd) else "")
            for fid, title, ch, cd in sheet["feats"]]


def narrative_rows(ch, kind):
    """(id, name, state, text) of the quests / courts / stories / quirks (RULES/narrative.md); state: quests open /
    done, quirks active / burned, courts "level x tier y"; a court quest names its court (the giver)."""
    if kind == "quest":
        courts = {c.cid: c.name for c in ch.courts}
        return [(q.qid, q.name + ((" (" + courts.get(q.giver, q.giver) + ")") if q.giver else ""),
                 "done" if q.done else "open", q.text) for q in ch.quests]
    if kind == "court":
        return [(c.cid, c.label(), "", c.note) for c in ch.courts]
    if kind == "story":
        return [(x.stid, x.name, "", x.text) for x in ch.stories]
    if kind == "quirk":
        return [(k.kid, k.name, "burned" if k.burned else "active", k.text) for k in ch.quirks]
    if kind == "lens":                     # package 77: "New World 11/15", red at 0, green at the max (narrative.md "Lens")
        return [(x.lid, "%s %d/%d" % (x.name, x.value, x.max), lens_state(x), x.text) for x in ch.lenses]
    return []


def lens_state(lens):
    return "lens_red" if lens.value <= 0 else "lens_green" if lens.value >= lens.max else ""


MANUAL = "manual:"


def manual_conditions(records):
    """The texts of the manual conditions of the records' effects (package 36, decision 7), in order."""
    out = []
    for r in records:
        for e in r.effects:
            if e.condition.startswith(MANUAL) and e.condition[len(MANUAL):] not in out:
                out.append(e.condition[len(MANUAL):])
    return out


def manual_triggers(records, fid):
    """The trigger ids of the manual triggers of one record (feat id)."""
    return [t.tid for r in records if r.fid == fid for t in r.triggers if t.event == "manual"]


def link_lines(links, ref, tr):
    """Package 37 (owner decision 5): the link of one carrier both ways: ((text, lost), ...): "held by: X" (lost =
    the holder is gone: shown red "not backed: X") and "holds: A, B"."""
    v = dict(links or {}).get(ref)
    if not v:
        return ()
    out = []
    if v["held_by"]:
        holder = dict(links).get(v["held_by"], {}).get("name") or v["held_by"]
        out.append((tr("links.not_backed", holder=holder) if not v["backed"] else tr("links.held_by", holder=holder),
                    not v["backed"]))
    if v["holds"]:
        out.append((tr("links.holds", names=", ".join(n for _c, _o, n in v["holds"])), False))
    return tuple(out)


def link_tooltip(links, ref, tr, danger, base=""):
    """A rich-text tooltip: the base text and the link lines (a lost holder in the danger colour)."""
    parts = [base] if base else []
    for text, lost in link_lines(links, ref, tr):
        parts.append('<span style="color:%s">%s</span>' % (danger, text) if lost else text)
    return "<br>".join(parts)


def nested(rows, links, ref_of):
    """Rows ordered so that every dependent follows its holder (the Feats tab: children under the parent ability);
    -> ((row, depth), ...)."""
    by_ref = {ref_of(r): r for r in rows}
    children, top = {}, []
    for r in rows:
        holder = dict(links or {}).get(ref_of(r), {}).get("held_by", "")
        if holder in by_ref and holder != ref_of(r):
            children.setdefault(holder, []).append(r)
        else:
            top.append(r)
    out = []

    def walk(r, depth, seen):
        out.append((r, depth))
        for c in children.get(ref_of(r), ()):
            if ref_of(c) not in seen:
                walk(c, depth + 1, seen | {ref_of(c)})
    for r in top:
        walk(r, 0, {ref_of(r)})
    shown = {ref_of(r) for r, _d in out}
    out += [(r, 0) for r in rows if ref_of(r) not in shown]     # a link cycle: still listed
    return tuple(out)


def name_found(name, text):
    """Package 52: a case-insensitive part of the name ("" finds everything)."""
    return str(text or "").strip().casefold() in str(name or "").casefold()


SHORT_EDIT = ("own_edit", "edit_spell")     # the short form of play; the editor mode has the full one under the same word


def editor_buttons(page, keys, edit):
    """The buttons of the editor mode come and go with it. Package 90: one row, one button "Edit"."""
    on = bool(getattr(page.session, "editor_mode", False))
    for k in keys:
        if k in page.buttons:
            page.buttons[k].setVisible(on)
    for k in SHORT_EDIT:
        if on and edit in page.buttons and k in page.buttons:
            page.buttons[k].setVisible(False)


def empty_key(page):
    """The words under an empty table: a search with nothing found is not an empty list (package 90)."""
    search = getattr(page, "search", None)
    if search is not None and search.text().strip():
        return "tabs_page.nothing_found"
    return "tabs_page.%s.empty" % page.TAB
