"""The presses of a creature card (package 89A A4): a throw goes THE way of all rolls (wp/ui/roll_copy.put: the clipboard,
Roll20), in combat it is a command too: its actions, its row of attacks, a line of the combat log under its name."""
from PySide6.QtWidgets import QInputDialog

from wp.app import creature_rolls as cr
from wp.app import creature_view as cv
from wp.app import roll_line as rl
from wp.app import roll_read as rr
from wp.app import roll_text as rt
from wp.ui import roll_copy

HP_MAX = 100000                        # the number field (UI, not a rule)


def throw(win, run, made, always=False, notes=()):
    """made = creature_rolls.Throw, written with the numbers BEFORE the count goes on; always = the command also out of
    combat (package 89B: the throw uses the thing up)."""
    r = None
    if always or win.session.view("combat")["in_combat"]:
        r = (run or roll_copy._run(win))(made.command, **made.params)
        if not r.ok:
            return r
    roll_copy.put(win, made.text, made.what, _pressed(win, made, notes), r is not None)
    return r


def _pressed(win, made, notes):
    """For the reading of the result (package 95R): whose throw it is."""
    kind = rr.ATTACK if any(n.kind == rl.HIT for n in notes) else rr.PLAIN
    who = _block(win, made.params["cid"])["head"]["name"]
    return rr.Press(kind, ("creature",) + tuple(str(v) for v in made.params.values()), tuple(notes), name=made.what.rpartition(" " + rt.die())[0] or made.what,
                    who=who)


def _struck(win, run, cid, index, **more):
    b = _block(win, cid)
    with rl.noted() as notes:
        made = cr.strike(win.tr, b, index, roll_copy.fmt(win.session), **more)
    return throw(win, run, made, b["attack"]["attacks"][index]["spends"], notes)


def _block(win, cid):
    return cv.card(win.session, cid)


def attack(win, run, cid, index, pieces=1):
    return _struck(win, run, cid, index, pieces=pieces)


def free_attack(win, run, cid, index):
    """Out of turn (package 93): the reaction of the creature, the roll without the penalty of its earlier attacks."""
    return _struck(win, run, cid, index, free=True)


def damage(win, run, cid, index, pieces=1, mods=rt.PLAIN):
    b = _block(win, cid)
    return throw(win, run, cr.hurt(win.tr, b, index, roll_copy.fmt(win.session), mods, pieces), b["attack"]["attacks"][index]["bursts"])


def save(win, run, cid, key):
    return throw(win, run, cr.save(win.tr, _block(win, cid), key, roll_copy.fmt(win.session)))


def skill(win, run, cid, index):
    return throw(win, run, cr.skill(win.tr, _block(win, cid), index, roll_copy.fmt(win.session)))


def cmb(win, run, cid):
    return throw(win, run, cr.cmb(win.tr, _block(win, cid), roll_copy.fmt(win.session)))


def set_hp(win, run, cid):
    """A press on the bar: the number itself."""
    h = _block(win, cid)["head"]
    n = win.ask_int(h["name"], win.tr("creature.ask_hp", most=h["hp_max"]), h["hp"], lo=-HP_MAX)
    return None if n is None else run("set_creature_hp", cid=cid, value=n)


def hurt_it(win, run, cid):
    """A key, a cell, an item of a wheel: "damage to it"."""
    h = _block(win, cid)["head"]
    n = win.ask_int(h["name"], win.tr("creature.ask_damage", name=h["name"]), 0)
    return run("creature_damage", cid=cid, amount=n) if n else None


def call(win, run):
    """Call...: a template or the card of an ability; None = closed."""
    rows = cv.templates(win.session)
    names = [("%s (%s)" % (e["name"], src) if src else e["name"]) for e, src in rows]
    if not rows:
        win.info(win.tr("creature.call"), win.tr("creature.no_templates"))
        return None
    if win.quiet:
        at = getattr(win, "answer_call", 0)
    else:
        text, ok = QInputDialog.getItem(win, win.tr("creature.call"), win.tr("creature.call_what"), names, 0, False)
        at = names.index(text) if ok and text in names else None
    return None if at is None else call_row(win, run, rows[at][0])


def press(win, run, cid, row):
    """A button of the owner's mode (package 89B): the price is his, so the command always runs, in combat or not."""
    from wp.app import quick_cells as qc
    from wp.app import throw_rows
    from wp.ui.status_blocks import ask_label
    s, asked = win.session, None
    f, a = throw_rows.active(s, row["fid"], row["aid"])
    hover = qc.active_hover(s, f, a)
    if hover.get("ask"):
        top = hover.get("ask_max")
        asked = win.ask_int(a.name, ask_label(win.tr, hover), 1, lo=0 if top is None else 1, hi=None if top is None else max(1, top))
        if asked is None:
            return None
    with rl.noted() as notes:
        made = cr.press(win.tr, s, _block(win, cid), row["fid"], row["aid"], asked, roll_copy.fmt(s))
    pressed = _pressed(win, made, notes)
    r = (run or roll_copy._run(win))(made.command, **made.params)
    if r.ok and made.text:
        roll_copy.put(win, made.text, made.what, pressed, True)
    return r


def worked(win, run, cid, index):
    """A thing that is used up without a throw: "It worked"."""
    return run("creature_attack", cid=cid, attack=index)


def give(win, run, cid):
    """A weapon or an armor of the owner goes to the creature."""
    rows = cv.givable(win.session)
    if not rows:
        win.info(win.tr("creature.give"), win.tr("creature.give_none"))
        return None
    names = ["%s" % n for _i, n in rows]
    if win.quiet:
        at = getattr(win, "answer_give", 0)
    else:
        text, ok = QInputDialog.getItem(win, win.tr("creature.give"), win.tr("creature.give_what"), names, 0, False)
        at = names.index(text) if ok and text in names else None
    return None if at is None else run("creature_give", cid=cid, iid=rows[at][0])


def call_row(win, run, entry):
    pressed = cv.call_of(win.session, entry["fid"], entry["key"]) if "fid" in entry else None
    if pressed is not None:                # package 89B: the card is called by its press, with its price
        from wp.app import quick_cells as qc
        from wp.ui import run_action
        f, a = pressed
        r, text = run_action.use_active(win, run, f.fid, a.aid, qc.active_hover(win.session, f, a), a.name)
        if text:
            win.status(text)
        return r
    if "fid" in entry:
        return run("summon_of_ability", fid=entry["fid"], key=entry["key"])
    return run("summon_from_template", entry=entry)


def pick_picture(win, run, cid):
    """The file is copied into the pictures of the program, the card keeps its id."""
    from wp.ui.item_dialogs import IMAGES
    path = win.ask_path(win.tr("creature.picture"), kinds=IMAGES)
    if not path:
        return None
    r = win.session_settings("image_add", source=path, name=_block(win, cid)["head"]["name"], kind="picture",
                             user_folder=win.session.user_dir)
    return run("edit_creature", cid=cid, fields={"picture": r.info["id"]}) if r.ok else r
