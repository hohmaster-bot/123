"""What a press does with a spell, an ability, an item or a status: one path for the pages and for the cells of the quick
panel (package 74). win = the main window; run(command, **params) = the caller's way to the Session, which also shows a
refusal and the warnings (Page.run, Block.run)."""
from wp.app import gear_data as gd
from wp.app import quick_cells as qc
from wp.app import quick_more as qm
from wp.app import roll_read as rr
from wp.app import roll_text as rt
from wp.app import typed_ask
from wp.app import spell_reach as sreach
from wp.app import spell_self
from wp.app import temp_given
from wp.app import status_end as se
from wp.app import steps
from wp.app import strikes as st
from wp.app import throw_rows as tw
from wp.app import ui_data
from wp.ui import gear_logic as gl
from wp.ui import tab_logic as tl
from wp.ui import press_ask
from wp.ui import read_ui
from wp.ui import roll_copy as rc
from wp.ui import throw_ui

NEWLINE = "\n"
NAME = "name"                          # ClassActive.choose: a word the player types


# ------------------------------------------------------------------ spells
def cast(win, session, tr, run, spid="", circle=0, metamagic="", up=None, rows=None, how=None, name="",
         actions=None, both=False, stored="", who=None, calls=None):
    """(the offer, the result) of a cast through the core (one command: journal, undo); the result shows the core numbers
    and the warnings. Package 54: metamagic = a metamagic feat (the raised circle and cost); not enough mana = refused.
    Package 75 (owner): the buffs of the spell start in the same command; a spell that can go to somebody else asks
    "On myself?" (no = only the cost). rows / how: the statuses and their end chosen already ("+ Status": no question); package 95 N3 (the owner, 28 Dec): a cast is on the hero himself and asks nothing; who = (ids: spell_reach.HERO,
    OTHER = somebody of another player, a creature); both = the roll to hit and the damage in one text."""
    if win is not None and spid and calls is None and not stored:
        from wp.ui import call_ui
        if call_ui.ask(win, run, spid, dict(metamagic=metamagic, up=up, actions=actions)):
            return ui_data.cast_offer(session, spid=spid), None              # the card asks which one and casts itself
    if win is not None and spid and rows is None:                 # queue task 40: Resist Energy: which energy; closed = nothing is paid
        found = spell_self.picks(next((x for x in session.character.spells if x.spid == spid), None))
        if found:
            i = win.ask_pick(name, found)
            if i is None:
                return ui_data.cast_offer(session, spid=spid), None
            rows = buffs(session, spid) + (i,)
    ticks = () if stored else tw.ticks_of(session)         # package 87A2: "for this spell", then they are off again
    keeps = tw.keeps(session.character, ticks)             # package 91: the spell goes into a thing: nothing starts, nothing is thrown
    o = ui_data.cast_offer(session, spid=spid, circle=circle, metamagic=metamagic, metamagic_up=up, ticks=ticks, stored=stored)
    params = {"spid": spid} if spid else {"circle": int(circle)}
    if metamagic:
        params.update(metamagic=metamagic, metamagic_up=up)
    if actions is not None:            # package 83 B2: the actions of this one cast, typed by the player
        params["actions"] = int(actions)
    name = name or o["name"] or tr("tabs_page.spells.cantrip_name")
    failed = False
    if o.get("refusal") is None:
        if win is not None and o.get("failure_applies") and o.get("failure_pct"):
            failed = win.ask(tr("cast.failure_ask", pct=o["failure_pct"]))     # the player's roll, before the record
        if not failed or o["failure_mode"] == spell_self.ZERO_BALANCE:                    # there the spell works all the same
            mine = who is None or sreach.HERO in who
            on = () if keeps or not mine else buffs(session, spid) if rows is None else rows
            params.update(dict(on_self=on, **(how or {})) if on else {})
            beasts = tuple(c for c in who or () if c not in (sreach.HERO, sreach.OTHER))
            if beasts and not keeps:
                params.update(on_creatures=beasts, rows=buffs(session, spid) if rows is None else rows)
    before = session.character
    if ticks:
        params["ticks"] = ticks
    if stored:
        params["stored"] = stored
    if calls:
        params["calls"] = calls
    moment = st.spell(tr, session.character, spid, ticks, metamagic) if spid and not keeps else None
    row = moment.hits[0].row if moment is not None else {}
    throws = bool(row) and (bool(row["hit"]) or row["at_once"])         # package 91: "every round" is thrown by its button
    both = both or throws and not row["hit"] and not st.apart(session)
    session.cast_for = (spid, tuple(who) if who is not None else (sreach.HERO,))
    with temp_given.silent(session, win is not None and read_ui.possible(win)       # queue task 40: the number is read from the throw
                           and temp_given.throw_of(session.character, next((x for x in session.character.spells if x.spid == spid), None)) is not None):
        r = throw_ui.press(win, run, "cast_spell", params, moment if throws else None, both)
    if win is not None and r is not None and r.ok and spid and not keeps and not throws:
        rc.say_cast(win, before, next(x for x in before.spells if x.spid == spid), name)
    if r is not None and r.ok and ticks:
        session.cast_ticks = ()
        win is None or win.character_changed()
    if r is None or not r.ok or win is None:
        return o, r
    left = ui_data.cast_offer(session, circle=o["circle"]).get("cantrips")    # package 90: what is left AFTER this cast
    lines = tl.cast_lines(tr, dict(o, cantrips=left)) + tick_lines(tr, session, r, ticks) + ui_data.warning_texts(
        session, tr, dict(r.info).get("warnings", ()))
    win.info(tr("cast.title", name=name), NEWLINE.join(lines))
    if failed:
        r2 = run("resolve_spell_failure", failed=True)
        if r2 is not None and r2.ok:
            win.info(tr("cast.title", name=name), tr("cast.failed." + o["failure_mode"]))
    return o, r


def tick_lines(tr, session, r, ticks):
    more = dict(r.info).get("dc_more", 0)
    said = [tr("cast_tick.dc", n="%+d" % more)] if more else []
    return ([tr("cast_tick.with", list=r.info["with"])] if ticks else []) + said + list(tw.notes(session.character, ticks, 0 if r.info.get("kept") else r.info.get("circle", 0)))


def buffs(session, spid):
    """The rows of the spell that start on the caster (a debuff is on the enemies: the button "Statuses" of the row)."""
    sp = next((x for x in session.character.spells if x.spid == spid), None)
    return spell_self.on_cast(sp)


# ------------------------------------------------------------------ abilities
def use_active(win, run, fid, aid, hover, name):
    """(the result, the line of the asked number or ""): an active that depends on an enemy-side number asks it first
    (package 55, owner, Dozhd' magii: a number, default 0; closing the prompt cancels: (None, ""))."""
    from wp.ui.status_blocks import ask_label
    params = {"fid": fid, "aid": aid}
    session = win.session if win is not None else None
    f, a = tw.active(session, fid, aid) if session is not None else (None, None)
    if a is not None and a.at_cast:            # package 87A2: a tick of the next cast, nothing is paid now
        on = tw.toggle(session, fid, aid)
        win.character_changed()
        return None, win.tr("cast_tick.on" if on else "cast_tick.off", name=a.name)
    if a is not None and a.lets_out and hover.get("spid"):      # package 91: the spell kept in a thing, free
        return cast(win, session, win.tr, run, spid=hover["spid"], stored=a.lets_out)[1], ""
    if a is not None and a.choose == NAME:     # package 89B: whom the drone guards
        who = win.ask_text(a.name, win.tr("actives.name_ask"), "") if win is not None else ""
        if not who:
            return None, ""
        params.update(label=who.strip())
    if a is not None and a.choose == steps.HIT:         # package 87C: which damage of this round goes back
        rows = press_ask.hits(win)
        lid = rows[0][0] if len(rows) == 1 else win.ask_choice(win.tr("press_ask.hit"), rows) if rows else ""
        if not rows:
            return run("use_active", **params), ""          # the refusal says why
        if not lid:
            return None, ""
        r = session.take_back(lid, **params)
        return r, win.tr("press_ask.hit_back", text=dict(rows)[lid]) if r.ok else ""
    if a is not None and a.choose == steps.DEBUFFS and hover.get("choices"):
        picked = press_ask.ticks(win, win.tr("press_ask.debuffs"), hover["choices"])
        if not picked:
            return None, ""
        params["choice"] = ",".join(picked)
    elif a is not None and hover.get("choices"):
        choice = pick(win, a, hover["choices"])
        if choice is None:
            return None, ""
        params.update(choice=choice[0], label=choice[1])
    ask = hover.get("ask")
    if ask:
        top = hover.get("ask_max")             # package 89B: a number that is paid starts with 1
        n = None if win is None else win.ask_int(name, ask_label(win.tr, hover), 0 if top is None else 1, lo=0 if top is None else 1,
                                                 hi=None if top is None else max(1, top))
        if n is None:
            return None, ""
        params["asked"] = n
    moment = st.ability(win.tr, session.character, fid, aid, params.get("choice", ""),
                        asked=params.get("asked")) if a is not None and not hover.get("on") else None
    r = throw_ui.press(win, run, "use_active", params, moment)
    info = getattr(r, "info", None) or {}
    if r is not None and r.ok and a is not None and a.rolls and win is not None:       # package 88: a check of the ability
        rc.put(win, rt.number_check(win.tr, session.character, f, a, rc.fmt(session)), a.name)
        return r, ""
    if r is not None and r.ok and a is not None and (a.ask_pool or a.tells or a.once_pool and info.get("back")):
        return r, told(win.tr, f, a, info)
    if r.ok and ask and "asked" in info:
        base, typed, total = info["asked"]
        return r, win.tr("actives.asked." + ask, base=base, asked=typed, total=total)
    return r, ""


def pick(win, a, choices):
    """(id, its word) of what the press is for: a weapon in the hands, an element ...; None = closed."""
    tr = win.tr
    named = [(key, words if a.choose != "list" else tr("damage_type." + key) + (": " + words if words else ""))
             for key, words in choices]
    shown = qm.numbered(tr, named)
    if len(named) == 1:
        got = named[0][0]
    else:
        got = win.ask_choice("\n\n".join(x for x in (a.name, a.text) if x), shown)
    word = next((w for k, w in named if k == got), None)
    return None if word is None else (got, word if a.choose != "list" else tr("damage_type." + got))


def told(tr, f, a, info):
    """What the press says: what came back or went, or the text of the ability (the player and the GM tell the rest)."""
    if info.get("back"):
        return tr("actives.back", name=info["back"][0], n=info["back"][1])
    if info.get("took"):
        name, took, left = info["took"]
        text = tr("actives.took", name=name, n=took, left=left)
        return text + (" " + tr("actives.over", name=info["over"]) if info.get("over") else "")
    return f.text.split(NEWLINE + NEWLINE, 1)[-1]


# ------------------------------------------------------------------ items
def use_item(run, it, win=None):
    """win (package 91) = who gets the text of what the thing throws ("1d6 cold", "healing 1d8+2")."""
    how = gl.usable(it)
    rows = tw.of_thing(win.tr, win.session.character, it) if how and win is not None else ()
    if len(rows) == 1 and sum(1 for o in it.on_use if o.dice) == 1 and read_ui.possible(win):
        return _used_and_read(run, it, how, win, rows[0])
    r = _used(run, it, how)
    if rows and r is not None and r.ok:
        rc.put(win, "\n".join(rt.damage(win.tr, row, texts=row["said"], fmt=rc.fmt(win.session)) for row in rows),
               "%s: %s" % (it.name, rt.damage_formula(win.tr, rows[0])))
    return r


def _used_and_read(run, it, how, win, row):
    """Package 95R C1: the thing throws "healing 1d8+2" into the chat, so nobody is asked "how many on 1d8": the note of the command waits
    for the number that is read (not read = it stays among the reminders with its button, package 73)."""
    session, before, asks = win.session, win.session.character, win.session.ask_typed
    session.ask_typed = None
    try:
        r = _used(run, it, how)
    finally:
        session.ask_typed = asks
    if r is None or not r.ok:
        return r
    notes = typed_ask.waiting(before, session.character)
    press = rr.Press(rr.GIVES, name=it.name, more=(read_ui.NOTE, session.step_mark(), notes[0].nid)) if len(notes) == 1 else rr.Press(name=it.name)
    rc.put(win, rt.damage(win.tr, row, texts=row["said"], fmt=rc.fmt(session)), "%s: %s" % (it.name, rt.damage_formula(win.tr, row)), press, True)
    return r


def _used(run, it, how):
    if how == "consumable":
        return run("use_consumable", iid=it.iid)
    if how == "charge":
        return run("spend_charge", owner_kind="item", owner_id=it.iid)
    return None


def activate_item(win, tr, run, it):
    """(the result, the line to show or "")."""
    if it.activated:
        return run("deactivate_item", iid=it.iid), ""
    if it.activation_day > 0 and it.activation_decade > 0:
        day = win is None or win.ask(tr("gear.activate_day_ask", name=it.name))
        return run("activate_item", iid=it.iid, kind="day" if day else "decade"), ""
    r = run("activate_item", iid=it.iid)
    refused = r is not None and r.ok and (r.info or {}).get("refused")
    return r, tr("gear.no_activation_price") if refused else ""


def item_keys(session, it):
    """The actions of the card that fit the item where it lies now, and "unequip" for a worn / held one."""
    gear = session.view("items")["gear"]
    view = next(v for v in session.view("items")["items"] if v.iid == it.iid)
    return gl.applicable(it, gear, view) | ({"unequip"} if gear["places"][it.iid] in (gd.DOLL, gd.HANDS) else set())


def wear_item(session, run, it, key, win=None):
    """key: "equip" (the doll), "hands" or "unequip" (from the one or the other); win = who asks for the style of a weapon."""
    if key == "unequip":
        held = session.view("items")["gear"]["places"][it.iid] == gd.HANDS
        return run("unequip_hands" if held else "unequip_item", iid=it.iid)
    return run("equip_item", iid=it.iid, swap=True) if key == "equip" else take_arm(win, run, it.iid)


def take_arm(win, run, iid, **where):
    """Package 87B: a thing into the hand, then its style when there is a choice; where: slot = that hand of the doll."""
    r = run("equip_to_slot", iid=iid, swap=True, **where) if where else run("arm", iid=iid)
    if win is not None and r is not None and r.ok:
        rc.ask_style(win, run, iid)
    return r


# ------------------------------------------------------------------ statuses
def switch_status(win, run, sid, name, active, duration, full_ticks):
    """A status of the sheet on / off, at once (undo brings it back); its rounds are asked when it has none of its own."""
    if active:
        return run("remove_status", sid=sid)
    by = qc.button_of(win.session, sid) if win is not None else None
    if by is not None:                         # package 88: the button of an ability switches it: what comes with the press comes too
        return run("use_active", fid=by[0], aid=by[1])
    if duration == se.TICKS and not full_ticks:
        from wp.ui.end_field import ask_end
        how = ask_end(win, name)
        if how is None:
            return None
        r = run("edit_entry", collection="statuses", oid=sid, **how)
        return r if not r.ok else run("activate_status", sid=sid)
    return run("activate_status", sid=sid)


def put_on(win, run, entry, source, cid=""):
    """A ready status on the character or on a creature of his (cid): its own end, or the end asked once when it has no rounds of its own."""
    from wp.ui.end_field import ask_end, params
    how = {}
    if str(entry.get("duration") or "") == se.TICKS and not int(entry.get("full_ticks") or 0):
        stored = ask_end(win, entry["name"])
        if stored is None:
            return None
        how = params(stored)
    if cid:
        return run("creature_apply_status", cid=cid, entry=entry, source=source, **how)
    return run("apply_status", entry=entry, source=source, **how)
