"""What a press on a filled cell of the quick panel does (package 74): press(panel, i, cell) by the kind of the cell. No
mechanics here: every kind goes the way its page or block goes (run_action.py, the resources block, Session.run_quick)."""
from wp.app import quick_cells as qc
from wp.app import quick_more as qm
from wp.ui import arms_menu
from wp.ui import moving_menu
from wp.ui import roll_copy as rc
from wp.ui import run_action as act
from wp.ui import stance_pick
from wp.ui import xp_window

RESOURCES, HP, BALANCE = "resources", "hp", "balance"
WEAR = ("unequip", "equip", "hands")
TABS = "tabs"


def press(panel, i, cell):
    if not qc.known(cell):                     # package 83 A7: of a newer version, never pressed
        return panel.host.say(panel.tr(qc.RETIRED.get(cell.get("id"), "quick.unknown")))
    if panel.session.character is None and cell["kind"] not in (qc.COMMAND, qc.PAGE):
        return None
    return PRESS[cell["kind"]](panel, i, cell)


def gone(panel):
    return panel.host.say(panel.tr("quick.gone"))


def _command(panel, _i, cell):
    c, host, s = qc.COMMANDS.get(cell["id"]), panel.host, panel.session
    if c is None:
        return gone(panel)
    how = c["how"]
    if how == "session":
        return host.show_result(getattr(s, c["command"])())
    if how == "run":
        return host.run(c["command"], **c.get("params", {}))
    if s.character is None:
        return None
    if how == "xp":                            # package 87B B-1.3
        return xp_window.open_window(host.win)
    if how == "arms":                          # package 87B B-1.12
        return arms_menu.open_menu(host.win, host.run)
    if how == "damage":                        # package 87A M6
        return rc.last_damage(host.win, host.run)
    if how == "moving":                        # package 87A2 D1: a way of moving
        return moving_menu.press(host.run, panel.tr, c["way"])
    if how == "combat":
        return host.run("end_combat" if s.view("combat")["in_combat"] else "start_combat")
    if how == "page":
        from wp.ui import page_window, sheet_window
        return sheet_window.open_sheet(host.win) if c["page"] == "sheet" else page_window.open_page(host.win, c["page"])
    blocks = getattr(host, "blocks", None) or host.win.blocks          # the Lite plates have their own (package 75)
    block = blocks.get(RESOURCES)              # the damage window and the small dialogs belong to that block
    if block is None:
        return host.say(panel.tr("quick.needs_resources"))
    return block.press(BALANCE if how == BALANCE else HP, cell["id"])


def _macro(panel, _i, cell):
    return panel.host.show_result(panel.session.run_quick(cell["id"]))


def _status(panel, _i, cell):
    host = panel.host
    st = qc.find_status(panel.session, cell["id"])
    if st is not None:
        return act.switch_status(host.win, host.run, st.sid, st.name, st.active, st.duration, st.full_ticks)
    got = None if cell["id"].startswith(qc.SID) else qc.status_entry(panel.session, cell["id"])
    return gone(panel) if got is None else act.put_on(host.win, host.run, *got)


def _spell(panel, _i, cell):
    if not qc.knows(panel.session, cell["id"]):
        return gone(panel)
    return act.cast(panel.host.win, panel.session, panel.tr, panel.host.run, cell["id"])[1]


def _ability(panel, _i, cell):
    got, host = qc.ability(panel.session, cell["id"]), panel.host
    if got is None:
        return gone(panel)
    f, a, st = got
    if a is not None:
        r, text = act.use_active(host.win, host.run, f.fid, a.aid, qc.active_hover(panel.session, f, a), a.name)
        if text:
            host.say(text)
        return r
    if st is not None:
        return act.switch_status(host.win, host.run, st.sid, st.name, st.active, st.duration, st.full_ticks)
    if f.usage is None or not f.usage.charges_max:      # package 87B B-1.11: only a text: the press shows it
        return panel.show_hint(_i)
    return host.run("spend_charge", owner_kind=qc.FEAT, owner_id=f.fid)


def _item(panel, i, cell):
    """Use it; what is not used: switch it on / off, wear it / take it in the hands or off; a plain thing: its hint."""
    it, host = qc.item(panel.session, cell["id"]), panel.host
    if it is None:
        return gone(panel)
    fit = act.item_keys(panel.session, it)
    if "use" in fit:
        r = act.use_item(host.run, it, host.win)
        if r is not None and r.ok and it.text:          # package 87B B-1.11: what it does is told at the table
            panel.show_hint(i)
        return r
    if "activate" in fit:
        r, line = act.activate_item(host.win, panel.tr, host.run, it)
        if line:
            host.say(line)
        return r
    key = next((k for k in WEAR if k in fit), None)
    return panel.show_hint(i) if key is None else act.wear_item(panel.session, host.run, it, key, host.win)


def _number(panel, i, cell):
    """The bonus and its parts; a skill or a save also copies its roll (package 79b; initiative is not copied)."""
    hint = panel.show_hint(i)
    if cell["kind"] == qc.SKILL or cell["id"] in rc.SAVES:
        name = qc.state(panel.session, panel.tr, panel.session.setting("language"), cell).name
        rc.copy_check(panel.host.win, qc.number(cell), name)
    return hint


def _page(panel, _i, cell):
    """Lite: that page, the one before goes; the full window: the tab of the page."""
    from wp.ui import lite_mode
    if cell["id"].startswith(qm.TAB):          # package 80: a tab of the full window
        tabs = panel.host.win.blocks.get(TABS)
        if tabs is not None and tabs.select(cell["id"][len(qm.TAB):]):
            return True
        return panel.host.say(panel.tr("quick.no_tab"))
    host, page = panel.host, qm.page_of(panel.session, cell["id"])
    if page is None:
        return gone(panel)
    lite = lite_mode.of(host.win)
    if lite.on:
        return lite.page(page["id"])
    tabs = host.win.blocks.get(TABS)
    for tab in qm.tabs_of(page):
        if tabs is not None and tab in tabs.open_tabs():
            return tabs.select(tab)
    return host.say(panel.tr("quick.no_tab"))


def _attack(panel, _i, cell):
    """The button of the attack row: the series and the reactions count there, a refusal is said, the roll is copied."""
    if not any(r["id"] == cell["id"] for r in qm.attacks(panel.session)):
        return gone(panel)
    return rc.press_attack(panel.host.win, panel.host.run, cell["id"])


def _maneuver(panel, i, cell):
    if not any(r["id"] == cell["id"] for r in qm.maneuvers(panel.session)):
        return gone(panel)
    hint = panel.show_hint(i)
    rc.copy_maneuver(panel.host.win, cell["id"])
    return hint


def _standard(panel, i, cell):
    hint = panel.show_hint(i)
    rc.copy_standard(panel.host.win, cell["id"])
    return hint


def _stance(panel, _i, cell):
    s = next((s for s in qm.stances(panel.session) if s.fid == cell["id"]), None)
    if s is None:
        return gone(panel)
    return stance_pick.take(panel.host.win, panel.host.run, None if s.active else s.fid)


def _set(panel, _i, cell):
    """Package 87B B-1.12: the hands become the set."""
    return panel.host.run("take_hands", hid=cell["id"]) if panel.session.character.hand_sets else gone(panel)


def _creature(panel, _i, cell):
    """Package 89A A6: open its card, its attack, its damage, damage to it, call it."""
    from wp.app import creature_cells as cc
    from wp.ui import creature_play as play
    host, (what, oid, i) = panel.host, cc.parts(cell["id"])
    if cc.state(panel.session, panel.tr, cell) is None:
        return gone(panel)
    if what == cc.CALL:
        return play.call_row(host.win, host.run, cc.entry_of(panel.session, oid))
    if what == cc.OPEN:
        return host.win.creatures.apart(oid)
    if what == cc.HURT:
        return play.hurt_it(host.win, host.run, oid)
    return {cc.ATTACK: play.attack, cc.FREE: play.free_attack}.get(what, play.damage)(host.win, host.run, oid, i)


def _pool(panel, _i, cell):
    """Package 88 B1: one more, one less, an action of the resource."""
    got, host = qm.pool_of(panel.session, cell), panel.host
    if got is None:
        return gone(panel)
    p, what = got
    if what in (qm.PLUS, qm.MINUS):
        return host.run("adjust_value", resource="pool:" + p.pid, delta=1 if what == qm.PLUS else -1)
    return host.run("pool_action", pid=p.pid, action=what)


PRESS = {qc.POOL: _pool, qc.CREATURE: _creature, qc.SET: _set, qc.COMMAND: _command, qc.MACRO: _macro, qc.STATUS: _status, qc.SPELL: _spell, qc.ABILITY: _ability,
         qc.ITEM: _item, qc.SKILL: _number, qc.BONUS: _number, qc.PAGE: _page, qc.ATTACK: _attack,
         qc.MANEUVER: _maneuver, qc.STANCE: _stance, qc.STANDARD: _standard}
