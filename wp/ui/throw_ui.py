"""A press of an ability or a spell that throws (package 87A2): the price and the roll to hit in one press, the damage as a
throw of its own like after an attack; without a roll to hit the damage of an ability goes with the press, a spell gets its
button (package 91). The program rolls no dice."""
from wp.app import roll_line as rl
from wp.app import roll_read as rr
from wp.app import roll_text as rt
from wp.app import strikes as st
from wp.ui import read_ui
from wp.ui import roll_copy as rc


def press(win, run, command, params, moment, both=False):
    """run(command, **params), and the text of its throw; moment = the press as an attack (None = it throws nothing);
    both (package 87B) = the damage in the same text."""
    spell = command == st.SPELL
    if moment is None or win is None:
        return run(command, **params)
    tr, session, row = win.tr, win.session, moment.hits[0].row
    before, combat = session.character, session.view("combat")["in_combat"]
    with rl.noted() as notes:
        text, what, hurt, sids = _texts(tr, session, moment, spell, both)
    gives = read_ui.gives(win, moment) if not row["hit"] and text else ""
    r = run(command, **params)
    if r is None or not r.ok:
        return r
    text = rt.NL.join(x for x in (text, hurt) if x)
    if row["hit"] or spell:
        rc.made(session, command, params, before, combat)
    if text:
        kind = rr.ATTACK if row["hit"] else rr.GIVES if gives else rr.PLAIN
        rc.put(win, text, what, rr.Press(kind, (rr.ATTACK, moment.oid), tuple(notes), name=row["name"], more=(gives, session.step_mark(), "")), combat)
    if hurt:
        if sids and st.pay(session, sids):             # what the damage itself costs, as when it is thrown apart
            rc._run(win)("throw_damage", name=row["name"], sids=sids)
    if hurt or spell and both:
        st.thrown(tr, session)
    if (row["hit"] or spell) and not combat:
        rc.shown_again(win)
    return r


def _texts(tr, session, moment, spell, both):
    """(the text of the press, its words, the damage thrown with it, the switches in that damage)."""
    row = moment.hits[0].row
    if row["hit"]:
        n = len(moment.hits)               # package 91: every ray has a roll to hit of its own
        rows = [row] if n == 1 else [dict(row, name="%s %d/%d" % (row["name"], i + 1, n), **(st.later_hit(tr, moment) if i else {})) for i in range(n)]
        text, what = rt.attack(tr, rows, rc.fmt(session), rc.attack_parts(session, both)), rc.short(row["name"], row["to_hit"])
    elif spell and not both:
        text, what = "", ""
    else:
        text = st.damage(tr, session, moment)[0]
        what = "%s: %s" % (row["name"], st.button_text(tr, session, moment))
    hurt, sids = st.damage(tr, session, moment) if both and row["hit"] else ("", ())
    return text, what, hurt, sids
