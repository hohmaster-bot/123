"""A press of an ability or a spell that throws (package 87A2): the price and the roll to hit in one press, the damage as a
throw of its own like after an attack; without a roll to hit the damage goes with the press. The program rolls no dice."""
from wp.app import roll_text as rt
from wp.app import strikes as st
from wp.ui import roll_copy as rc


def press(win, run, command, params, moment, both=False):
    """run(command, **params), and the text of its throw; moment = the press as an attack (None = it throws nothing);
    both (package 87B) = the damage in the same text."""
    if moment is None or win is None:
        return run(command, **params)
    tr, session, row = win.tr, win.session, moment.hits[0].row
    before, combat = session.character, session.view("combat")["in_combat"]
    if row["hit"]:
        text, what = rt.attack(tr, [row], rc.fmt(session), rc.attack_parts(session, both)), rc.short(row["name"], row["to_hit"])
    else:
        text = st.damage(tr, session, moment, crit=False)[0]
        what = "%s: %s" % (row["name"], st.button_text(tr, session, moment))
    hurt, sids = st.damage(tr, session, moment, crit=False) if both and row["hit"] else ("", ())
    r = run(command, **params)
    if r is None or not r.ok:
        return r
    text = rt.NL.join(x for x in (text, hurt) if x)
    if row["hit"]:
        rc.made(session, command, params, before, combat)
    if text:
        rc.put(win, text, what)
    if hurt:
        if sids and st.pay(session, sids):             # what the damage itself costs, as when it is thrown apart
            rc._run(win)("throw_damage", name=row["name"], sids=sids)
        st.thrown(tr, session)
    if row["hit"] and not combat:
        rc.shown_again(win)
    return r
