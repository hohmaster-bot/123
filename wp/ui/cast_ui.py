"""Casting a spell (package 95 N3; drawing ux2_cast.html): "Cast" = always on the hero himself, the small button = the others. THE one
function is cast(win, run, spid, who): the row, the card, the cells, the wheels go through it; one cast = one price = one undo.

The list of the others: "To another" (key 0), then the own creatures (1-9) with their HP; a press casts at once. A spell for many has ticks:
"You" and every creature, one button "Cast: 4". A press in the first moment after opening does not count (the second half of a double click);
Esc or a press beside = nothing is paid."""
import time

from wp.app import spell_reach as sr
from wp.app import spell_throws as spt
from wp.i18n import numbers as num
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import read_ui
from wp.ui import run_action

TEMP = "temp_hp"
KEYS = 9                               # the digits of the keyboard
DEAF_S = 0.25                          # presses so soon after the opening are the end of the press that opened it


def spell_of(win, spid):
    return next((x for x in win.session.character.spells if x.spid == spid), None)


def cast(win, run, spid, who=(sr.HERO,), **more):
    """The result of the command."""
    sp = spell_of(win, spid)
    r = run_action.cast(win, win.session, win.tr, run, spid, who=tuple(who), **more)[1]
    if r is not None and r.ok and sr.HERO not in who and sr.OTHER in who:
        from wp.ui import roll_copy as rc
        rc.say(win, win.tr("cast.for_other", name=sp.name))
    if r is not None and r.ok:
        temp_hp(win, sp, who)
    return r


def temp_hp(win, sp, who=(sr.HERO,)):
    """Temporary HP by dice (Aid): nobody reads the throw = a small window for the number, the same step of the undo; Esc keeps the cast.
    Q698 (package 96): an own creature gets them too: a field for each one the spell went to; the reading of Roll20 fills in only the hero's."""
    session, tr = win.session, win.tr
    found = next((g for g in spt.groups(session.character, sp)[:1] if spt.what(g) == TEMP), None)
    beasts = {cid: name for cid, name, _have, _most in sr.creatures(session) if cid in who}
    people = ([] if sr.HERO not in who or read_ui.possible(win) else [(sr.HERO, tr("cast.you"))]) + list(beasts.items())
    if found is None or not people:
        return None
    step = session.step_mark()
    have = {c.cid: c.temp_hp for c in session.character.creatures}

    def fill(card):
        def put():
            typed = {k: f.text().strip() for k, f in fields.items()}
            if not any(t.isdigit() for t in typed.values()):
                return next(iter(fields.values())).setFocus()
            r, mark = None, step
            for k, text in typed.items():
                if not text.isdigit():
                    continue
                if k == sr.HERO:
                    r = session.into_step(mark, "set_temp_hp", value=max(session.character.temp_hp, int(text)))
                else:
                    r = session.into_step(mark, "creature_temp_hp", cid=k, value=max(have[k], int(text)))
                mark = session.step_mark()
            win.character_changed()
            card.close()
            return r
        card.head(tr("spell_what.temp_hp"), spt.dice(found))
        fields = {}
        for i, (k, name) in enumerate(people):
            fields[k] = card.field("n" if i == 0 else "n:" + k, enter=put)
            card.outer.addWidget(fields[k]) if len(people) == 1 else card.named(name, fields[k])
        card.line(("put", tr("cast.temp_put"), lambda: None, {"kind": "primary"}), ("skip", tr("cast.temp_skip"), lambda: None))
        card.buttons["put"].clicked.disconnect()
        card.buttons["put"].clicked.connect(lambda _=False: put())
        next(iter(fields.values())).setFocus()
    return nc.show(win, fill, None)


def others(win, run, spid, at, **more):
    """The small button: the card with the list; no creatures = to another at once."""
    sp, beasts = spell_of(win, spid), sr.creatures(win.session)
    if not beasts:
        return cast(win, run, spid, (sr.OTHER,), **more)
    return _many(win, run, sp, beasts, at, more) if sr.many(sp) else _one(win, run, sp, beasts, at, more)


def _deaf(do):
    """do, but not within the first moment."""
    born = time.monotonic()
    return lambda: do() if time.monotonic() - born >= DEAF_S else None


def _row(card, key, text, tail, do, digit, checked=None):
    b = card._button(key, "%s  %s" % (digit, text) if digit != "" else text, lambda: None, checked=checked)
    b.clicked.disconnect()
    b.clicked.connect(lambda _=False: do())
    b.tail = tail
    nk.paint(b, "left", True)
    return b


def _hp(have, most):
    return num.of(int(have), int(most)) if most else ""


def _one(win, run, sp, beasts, at, more):
    tr = win.tr

    def fill(card):
        def go(who):
            def do():
                card.close()
                return cast(win, run, sp.spid, (who,), **more)
            return _live(win, card, do)
        rows = [_row(card, "other", tr("cast.other"), "", go(sr.OTHER), 0)]
        rows += [_row(card, cid, name, _hp(have, most), go(cid), i + 1 if i + 1 <= KEYS else "") for i, (cid, name, have, most) in enumerate(beasts)]
        card.choices(rows)
    return nc.show(win, fill, at)


def _live(win, card, do):
    return do if win.quiet else _deaf(do)


def _many(win, run, sp, beasts, at, more):
    tr, hero = win.tr, win.session.character

    def fill(card):
        ticks = {}

        def chosen():
            return tuple(k for k, b in ticks.items() if b.isChecked())

        def do():
            who = chosen()
            card.close()
            return cast(win, run, sp.spid, who or (sr.OTHER,), **more)

        def count():
            n = len(chosen())
            main.setText(tr("cast.many", n=n) if n else tr("cast.only_others"))
        main = card.button("cast", "", lambda: None, kind="primary")
        main.clicked.disconnect()
        main.clicked.connect(lambda _=False, f=_live(win, card, do): f())
        main.setDefault(True)
        people = [(sr.HERO, tr("cast.you"), hero.hp_current, win.session.view("resources")["hp"]["max"])] + list(beasts)
        for i, (key, name, have, most) in enumerate(people):
            ticks[key] = _row(card, key, name, _hp(have, most), count, i if i <= KEYS else "", checked=True)
        card.enter = do
        card.choices(list(ticks.values()))
        count()
    return nc.show(win, fill, at)
