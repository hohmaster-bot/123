"""The card "Call" of a summoning spell (package 95; the owner, 28 Dec 19:21: circle 1): only the creatures this spell calls, how many (the
dice are thrown by the player, the number is typed), the rounds = the caster level. The press casts: one price, one line, one undo."""
from wp.app import creature_view as cv
from wp.ui import cast_ui
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk

ONE = "1"


def ask(win, run, spid, more):
    """True = the spell calls creatures and the card is open."""
    sp = next((x for x in win.session.character.spells if x.spid == spid), None)
    found = cv.called(win.session, sp) if sp is not None else ()
    if found:
        open_card(win, run, sp, found, {k: v for k, v in more.items() if v not in (None, "")})
    return bool(found)


def open_card(win, run, sp, found, more):
    tr, session = win.tr, win.session
    level, hours = cv.lasting(session, sp)
    chosen = {"entry": found[0][0], "rounds": level}
    count = found[0][1]
    most = cv.most_called(count)

    def fill(card):
        def number():
            if count == ONE:
                return 1
            text = card.fields["count"].text().strip()
            return int(text) if text.isdigit() and 1 <= int(text) <= most else 0

        def words():
            card.buttons["go"].setText(tr("call.go", n=number() or count, name=chosen["entry"]["name"]))

        def pick(e):
            chosen["entry"] = e
            for eid, b in made.items():
                b.setChecked(eid == e["id"])
            words()

        def go():
            n = number()
            if not n:
                return card.say(tr("call.none", dice=count))
            card.close()
            return cast_ui.cast(win, run, sp.spid, calls={"entry": chosen["entry"], "count": n, "rounds": 0 if hours else chosen["rounds"]}, **more)

        def turn(n):
            chosen["rounds"] = max(1, chosen["rounds"] + n)
            rounds.put(chosen["rounds"])
        card.head(tr("call.title", name=sp.name))
        made = {}
        for e, _n in found:
            b = made[e["id"]] = card._button("creature:" + e["id"], e["name"], lambda: None, checked=e is chosen["entry"], tip=cv.template_words(e))
            b.clicked.disconnect()
            b.clicked.connect(lambda _=False, x=e: pick(x))
        card.choices(list(made.values()))
        if count != ONE:
            field = card.field("count", enter=go, hint=count)
            field.textChanged.connect(lambda _t: words())
            card.named(tr("call.count", dice=count), field)
        if hours:
            card.note(tr("call.hours", n=hours))
        else:
            rounds = nk.Stepper(turn, "line")
            rounds.put(chosen["rounds"])
            rounds.set_scale(card.scale, least=30)
            card.named(tr("call.rounds"), rounds)
        card.button("go", "", lambda: None, kind="primary")
        card.buttons["go"].clicked.disconnect()
        card.buttons["go"].clicked.connect(lambda _=False: go())
        card.enter = go
        words()
    return nc.show(win, fill, None)
