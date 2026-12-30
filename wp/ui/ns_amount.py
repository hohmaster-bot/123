"""The amount of a card (package 101, A1): one field and the buttons "take", "give", "set", the same in every card with an amount: HP, the
resources, comfort, the counters, the things with charges, the overload, the experience, the creatures, "Lite".

One rule: a sign decides ("+3" gives, "-3" takes); a bare number with Enter does what the card was opened for (want): "Heal" heals,
"Take damage" damages, a press on the number itself sets it. The button Enter presses is the filled one and follows the text, so it is
seen before. A press on a button does the word of the button, whatever sign was typed; only "set" reads the sign as a number below 0."""
from wp.i18n import numbers as num
from wp.ui import components as cp

LESS, MORE, SET = "less", "more", "set"
HOWS = (LESS, MORE, SET)


def read(text):
    """(the sign or "", the number) or None when it is no number."""
    text = num.read(text or "").replace(" ", "")
    sign, digits = (text[0], text[1:]) if text[:1] in ("+", "-") else ("", text)
    return (sign, int(digits)) if digits.isdigit() else None


def meant(text, want):
    """What Enter does with this text."""
    sign = num.read(text or "").strip()[:1]
    return MORE if sign == "+" else LESS if sign == "-" else want


def put(card, words, do, want=SET, hint="0", keys=None, stay=False):
    """The field "amount" and its buttons. words = {how: word} in this order; do(how, n) = the command (n without a sign, but for
    "set"); keys = {how: key of the button}. Done = the card closes (stay: it shows the new numbers), a refusal is said in it."""
    tr, keys = card.win.tr, dict(keys or {})

    def go(how):
        text = card.fields["amount"].text()
        got = read(text)
        if got is None:
            card.say(tr("card.not_a_number", text=text.strip()))
            return None
        sign, n = got
        r = do(how, -n if how == SET and sign == "-" else n)
        if not stay and (r is None or getattr(r, "ok", True)):
            card.close()
            return None
        return r

    def follow(text=""):
        now = meant(text, want)
        for how, b in made.items():
            cp.kind(b, cp.PRIMARY if how == now else "")
            b.setProperty("enter", how == now)
    field = card.field("amount", "", lambda: card.answer(go(meant(card.fields["amount"].text(), want))), hint)
    card.outer.addWidget(field)
    made = {how: card._button(keys.get(how, how), word, lambda h=how: go(h), keep=True) for how, word in words.items()}
    card.line(*made.values())
    field.textChanged.connect(follow)
    follow()
    if not card.win.quiet:
        field.setFocus()
    return field
