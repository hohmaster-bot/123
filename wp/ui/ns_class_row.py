"""The row of the class mechanism and the row "how I strike" of the block of the attacks (package 94B, ux4 V1 / V2, ux5 K8 / K9).
The cells come from wp/app/class_row.py; the presses are the commands of before. More than four: three cells and "N more"."""
from PySide6.QtWidgets import QHBoxLayout, QWidget

from wp.app import class_row as cr
from wp.app import main_rows as mr
from wp.app import press_data as pd
from wp.app import ui_data
from wp.ui import hero_memory as hm
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_parts as np
from wp.ui import ns_techniques as nt

MORE = "screen_more"
COLUMNS = cr.COLUMNS
MANY = 3                               # names of a switch from which a press opens the list
SIGNS = {pd.AIMED: lk.TARGET, pd.AGGRESSIVE: lk.CHEVRONS}
NL = "\n"


# ------------------------------------------------------------------ which cells stand where
def extras(block):
    """The extra damage and the marked buttons: lamps after the cells of the class."""
    kinds = {s.sid for mine in cr.kind_statuses(block.session.character).values() for s in mine}
    return [cr.Cell(m.key, cr.LAMP, m.name, m.name, on=m.on, why="" if m.on else m.why, tip=m.tip, mech=m) for m in mr.attack_row(block.session, block._tr)
            if m.sid not in kinds]


def split(block):
    """(the cells of the row, the cells behind "more")."""
    found = [c for c in list(cr.cells(block.session, block._tr)) + extras(block) if not block.hidden("mech:" + c.key)]
    away = set(hm.get(block.session, MORE, ()) or ())
    stay, rest = [c for c in found if c.key not in away], [c for c in found if c.key in away]
    most = COLUMNS - 1 if rest or len(stay) > COLUMNS else COLUMNS
    return stay[:most], stay[most:] + rest


def fill(block, grid):
    row, rest = split(block)
    if any(c.kind == cr.KINDS for c in row):               # the switch and its strip fill the row, the others go behind "more"
        c = next(c for c in row if c.kind == cr.KINDS)
        _kinds(block, c, grid, [x for x in row if x is not c] + rest)
        return True
    free = COLUMNS - len(row) - bool(rest)
    for c in row:
        wide = c.wide and free >= 1
        grid.put(widget(block, c), 2 if wide else 1)
        free -= wide
    if rest:
        b = block.mechs["more"] = nk.Button(block.tr("ns.more_n", n=len(rest)), "b", look=lk.OPEN)
        b.sign = lk.RIGHT
        nk.paint(b, "on", any(c.on for c in rest))
        b.setToolTip(NL.join(c.name + (", " + lk.INK["on"] if c.on else "") for c in rest))
        b.clicked.connect(lambda _=False: more_card(block, b))
        grid.put(b, place=COLUMNS - 1)
    return bool(row or rest)


def more_card(block, at):
    """The same cells in a list under the button."""
    def fill_(card):
        for c in split(block)[1]:
            w = widget(block, c, card)
            if hasattr(w, "set_scale"):
                w.set_scale(card.scale)
            card.outer.addWidget(w)
            card.buttons[c.key] = w
    return nc.show(block.win, fill_, at)


def move(block, key, away):
    r = hm.turned(block.win, MORE, key, away)
    block.show_rows(block._tr, block.session)
    block.changed()
    return r


def moving(block, c):
    """The entry of a card that puts a cell behind "more" or back into the row."""
    away = c.key in (hm.get(block.session, MORE, ()) or ())
    return ("more", block.tr("class.from_more" if away else "class.to_more"), lambda: move(block, c.key, not away))


# ------------------------------------------------------------------ one cell
def widget(block, c, card=None):
    made = {cr.COUNT: _count, cr.LAMP: _lamp, cr.ACT: _act, cr.OPEN: _open, cr.BEAST: _beast}[c.kind](block, c)
    if card is not None:                       # in the list of "more": it is filled anew after a press
        made.pressed_in = card
    block.mechs[c.key] = made
    return made


KIND_MEMORY = "screen_kinds"


def _kinds(block, c, grid, others):
    """"Sneak 3d6" (a lamp) and the strip of its kinds: a press on a kind switches it on, the lamp switches all off; the kind is remembered."""
    kept = [x for x in hm.get(block.session, KIND_MEMORY, ()) or () if x in c.sids]
    last = c.pool or (kept[0] if kept else c.sids[0])

    def turn(sid):
        off = tuple(s for s in c.sids if s != sid and any(x.sid == s and x.active for x in block.session.character.statuses))
        if sid and list(hm.get(block.session, KIND_MEMORY, ()) or ()) != [sid]:
            hm.put(block.win, KIND_MEMORY, [sid])
        return block.run("switch_one", off=off, sid=sid) if sid else block.run("switch_one", off=off)
    b = block.mechs[c.key] = lamp(c.short, c.on)
    b.clicked.connect(lambda _=False: turn("" if c.on else last))
    b.asked.connect(lambda: _card(block, c, b))
    grid.put(b)
    most = COLUMNS if not others and len(c.options) <= COLUMNS else COLUMNS - 1
    shown = [o for o in c.options][:most]
    if last not in [o[0] for o in shown]:
        shown[-1] = next(o for o in c.options if o[0] == last)
    strip = block.strip_kinds = np.Strip(turn)
    strip.put([(sid, name) for sid, name, _w in shown], last)
    for sid, name, words in shown:
        strip.parts[sid].setToolTip(_tips(name, words))
    strip.set_scale(block.scaled)
    if most == COLUMNS:
        grid.put(strip, COLUMNS - 1)
        return
    grid.put(strip, COLUMNS - 2)
    more = block.mechs["more"] = nk.Button(block.tr("layout.block.more"), "b", look=lk.OPEN)

    def fill_(card):
        for sid, name, words in c.options:
            if sid not in [o[0] for o in shown]:
                card.button("kind:" + sid, name, lambda s=sid: turn(s), tip=words)
        for x in others:
            w = widget(block, x, card)
            card.outer.addWidget(w)
            card.buttons[x.key] = w
    more.clicked.connect(lambda _=False: nc.show(block.win, fill_, more))
    grid.put(more)


def _tips(*words):
    return NL.join(x for x in words if x)


def _count(block, c):
    command, params = c.step

    def step(n):
        block.session.join_next("cell:" + c.key)
        return block.run(command, **dict(params, delta=n))
    w = np.Counter(step, lambda _button: count_card(block, c, w))
    w.name.short = c.tight
    w.put(c.short, c.value, c.value <= 0, c.most is not None and c.value >= c.most)
    w.set_scale(block.scaled)
    w.setToolTip(_tips(c.name if c.name != c.short else "", c.tip))
    return w


def count_card(block, c, at):
    """A pool = the card of the resource; the overload = its number by hand, the way of the cell."""
    res = block.win.blocks.get("resources")
    if c.pool and res is not None:
        return res.open_card("pool:" + c.pool, at, more=lambda card: card.button(moving(block, c)[0], *moving(block, c)[1:]))
    tr = block.tr

    def fill_(card):
        now = int(block.session.character.overload)
        card.head(c.name, now)

        def put():
            text = card.fields["amount"].text().strip()
            if not text.isdigit():
                return card.say(tr("card.not_a_number", text=text))
            return block.run(c.step[0], **dict(c.step[1], delta=int(text) - now)) if int(text) != now else None
        card.outer.addWidget(card.field("amount", "", lambda: card.answer(put()), str(now)))
        card.button("set", tr("card.set"), put, keep=True)
        if now:
            card.note(tr("tip.overload", n=now))
        card.rule()
        card.button(moving(block, c)[0], *moving(block, c)[1:])
    return nc.show(block.win, fill_, at)


def lamp(text, on, why="", sign=""):
    b = nk.Button(text, "b", look=lk.LAMP)
    b.sign = sign
    b.setCheckable(True)
    b.setChecked(on)
    b.setEnabled(not why or on)
    return b


def names(block, m):
    """The members of a switch whose name the player has chosen (V2.2); a family without names shows every member."""
    ch = block.session.character
    feats = {f.fid: f for f in ch.feats}
    return [o for o in m.options if o.key and not (getattr(feats.get(o.fid), "names_choice", "") and not feats[o.fid].choice)]


def _lamp(block, c):
    m = c.mech
    if m is not None and m.kind == mr.FAMILY:
        return _family(block, c)
    b = lamp(c.short, c.on, c.why)
    b.short = c.tight
    b.setToolTip(_tips(c.name if c.name != c.short else "", c.tip, c.why if c.why not in c.tip else ""))

    def press():
        if m is not None:
            return block.press_mech(m, b)
        on = [s for s in c.sids if any(x.sid == s and x.active for x in block.session.character.statuses)]
        r = block.run("switch_one", off=tuple(on)) if on else block.run("activate_status", sid=c.sids[0])
        if not r.ok:
            b.setChecked(c.on)
        return r
    b.clicked.connect(lambda _=False: press())
    b.asked.connect(lambda: _card(block, c, b))
    return b


def _family(block, c):
    """"Enemy: Undead": one or two names = a press goes on to the next one; three = the list (V2)."""
    m, tr = c.mech, block.tr
    mine = names(block, m)
    word = tr("main.switch." + m.key)
    now = next((o for o in mine if o.on), None)
    if now is None:
        text = "%s: %s" % (word, mr.DASH)
    else:
        text = now.name if m.key == "land" else "%s: %s" % (word, now.name)
    b = lamp(text, now is not None, sign=lk.DOWN if len(mine) >= MANY else "")
    b.short = now.name if now is not None else "%s: %s" % (tr("main.switch.%s.tight" % m.key), mr.DASH) if m.key != "foe" else ""
    ring = [None] + mine
    to = ring[(ring.index(now) + 1) % len(ring)]
    b.setToolTip(_tips(text, m.tip, tr("class.next", name=to.name if to is not None else mr.DASH) if 0 < len(mine) < MANY else "",
                       tr("class.no_choice") if not mine else ""))

    def press():
        b.setChecked(now is not None)
        if not mine:
            from wp.ui.dialogs import open_choices
            return open_choices(block.win, next((o.fid for o in m.options if o.fid), ""))
        if len(mine) >= MANY:
            return nt.options_card(block, m._replace(options=(m.options[0],) + tuple(mine)), b)
        block.session.join_next("cell:" + c.key)
        return block.choose(m, to if to is not None else m.options[0])
    b.clicked.connect(lambda _=False: press())
    b.asked.connect(lambda: nt.options_card(block, m._replace(options=(m.options[0],) + tuple(mine)), b, moving(block, c)))
    return b


def _act(block, c):
    b = nk.Button(c.short, "b")
    b.setEnabled(not c.why)
    nk.paint(b, "idle", bool(c.idle))
    b.setToolTip(_tips(c.name if c.name != c.short else "", c.idle, c.tip, c.why if c.why not in c.tip else ""))

    def go():
        return block.press_mech(c.mech) if c.mech is not None else block.run(c.step[0], **c.step[1])

    def press():
        if not c.idle:
            return go()
        return nc.actions(block.win, b, c.name, [("anyway", block.tr("class.anyway"), go)], c.idle)
    b.clicked.connect(lambda _=False: press())
    b.asked.connect(lambda: _card(block, c, b))
    return b


def _open(block, c):
    b = nk.Button(c.short, "b", look=lk.OPEN)
    b.setToolTip(_tips(c.name if c.name != c.short else "", c.tip))
    b.clicked.connect(lambda _=False: count_card(block, c, b))
    b.asked.connect(lambda: _card(block, c, b))
    return b


def _card(block, c, at):
    if c.mech is not None:
        return nt.mech_card(block, c.mech, at, moving(block, c))
    return nc.actions(block.win, at, c.name, (moving(block, c),), c.tip)


def _beast(block, c):
    """The first press asks for a template; it is remembered; the right button = another one."""
    b = nk.Button(c.short, "b")
    b.setToolTip(_tips(c.name, c.tip))

    def templates(call):
        tr, win = block.tr, block.win
        rows = [(e["id"], e.get("name", e["id"]), e) for e in ui_data.catalog_all(block.session, "summon_templates") if not e.get("called_by")]

        def pick(entry):
            r = block.run("choose_beast", entry=entry)
            return block.run("call_beast", entry=entry) if call else r

        def fill_(card):
            card.head(tr("class.beast_choose"))
            for eid, name, e in rows:
                card._rows().addWidget(card._button("template:" + eid, name, lambda x=eid: pick(ui_data.catalog_entry(block.session, "summon_templates", x))))
            card.button("none", tr("class.beast_none"), lambda: pick({}))
            card.rule()
            card.button("now", tr("class.beast_now"), lambda: block.run("call_beast"))
            card.button(moving(block, c)[0], *moving(block, c)[1:])
        return nc.show(win, fill_, b)
    b.clicked.connect(lambda _=False: block.run("call_beast") if hm.get(block.session, "screen_beast", "") else templates(True))
    b.asked.connect(lambda: templates(False))
    return b


# ------------------------------------------------------------------ how I strike: the stance and the modes
def stance_lamp(block, m):
    """"Stance: Defensive": one = on / off, several = the list."""
    one = nt.only(m)
    many = len([o for o in m.options if o.key]) > 1
    now = next((o.name for o in m.options if o.on and o.key), "")
    first = lamp(m.name, bool(now), sign=lk.DOWN if many else "")
    first.short = now
    first.setToolTip(m.tip)

    def press():
        first.setChecked(bool(now))
        return block.choose(m, one) if one is not None and not many else nt.options_card(block, m, first)
    first.clicked.connect(lambda _=False: press())
    first.asked.connect(lambda: nt.mech_card(block, m, first))
    block.mechs[m.key] = first
    return first


def strike_row(block, modes):
    """Column 1 = the stance (a lamp) or the words "next attack", columns 2-4 = the strip of the modes."""
    tr, w = block.tr, QWidget()
    w.setObjectName("list_inner")
    lay = QHBoxLayout(w)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(nk.px(block.scaled, "between_x"))
    m = mr.stance(block.session, tr)
    if m is not None and not block.hidden("mech:" + m.key):
        first = stance_lamp(block, m)
    else:
        first = nk.Elided("", "word")
        first.short = tr("way.next_tight")
        first.put(tr("way.next_attack"))
    lay.addWidget(block._size(first, "col"))
    parts = [k for k in modes if not block.hidden(k)]
    if len(parts) > 1:
        strip = block.strip_modes = np.Strip(block.pick)
        n = pd.aimed_number(block.session.character)
        drop = pd.aggressive_drop(block.session.character)
        texts = {modes[0]: tr("way.usual"), modes[1]: "%s \u2212%d" % (tr("way.aimed.short"), n), modes[2]: tr("way.aggressive.short")}
        tips = {modes[0]: tr("way.usual.tip"), modes[1]: tr("way.aimed.tip", n=n), modes[2]: tr("way.aggressive.tip", n=drop)}
        strip.put([(k, texts[k]) for k in parts], block.chosen)
        for k, b in strip.parts.items():
            b.lead = SIGNS.get(k.partition(":")[2], "")
            b.setToolTip(tips[k])
            b.short = tr("way.aggressive.tight") if k == modes[2] else ""
            block.techniques[k] = b
            if k != modes[0]:
                b.asked.connect(lambda x=k, at=b: nt.common_card(block, x, texts[x], None, at))
        strip.set_scale(block.scaled)
        lay.addWidget(block._size(strip, "modes%d" % len(parts)))
    lay.addStretch(1)
    return w


def mode_words(block, chosen, shown):
    """What the row of a weapon says of the chosen mode: (the sign, the words)."""
    way = chosen.partition(":")[2]
    if way == pd.AIMED:
        return lk.TARGET, block.tr("way.lucky", n=max(pd.least_lucky(block.session.character), int(shown["lucky"])))
    if way == pd.AGGRESSIVE:
        return lk.CHEVRONS, block.tr("way.ac", n=pd.aggressive_drop(block.session.character))
    return "", ""

