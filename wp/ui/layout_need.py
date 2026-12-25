"""How much room one block of the layout spec needs (packages 65 and 66): heights and minimal widths from the DATA of the
character. Pure arithmetic for wp/ui/layout_spec.py; measure(text, px) gives the width of a text (the wireframe tool
passes the real font, the default is an estimate). No Qt."""
EDGE = 4                       # px round a text so that it is not cut at the border of its box
MEAN = 0.58                    # the estimate: one letter is about this part of the font size wide

PARTS = ("left", "middle", "right")   # the AC and Parameters blocks are 3 x 3
MARKS = {True: "\u25cf ", False: "\u25cb "}                # a status that is on / off
SHEET = "\u041b\u0438\u0441\u0442 \u043f\u0435\u0440\u0441\u043e\u043d\u0430\u0436\u0430"     # the sheet button


def estimate(text, px):
    return int(len(text) * px * MEAN) + 1


def words(p):
    """The translation of the plan (the facts carry it); without one the last word of the key."""
    return p.facts.get("tr") or (lambda key, **kw: key.rsplit(".", 1)[-1])


def lines(text, px, width, measure):
    """How many lines a text takes in this width when it wraps by words (a long name is never cut)."""
    n, line = 1, ""
    for word in str(text).split():
        longer = line + " " + word if line else word
        if line and measure(longer, px) > width:
            n, line = n + 1, word
        else:
            line = longer
    return n


# ------------------------------------------------------------------ the header
def stat_cell(p):
    """The width of one "11 (+0)" cell of the header."""
    return p.measure("00 (+0)", p.s["number"]) + p.s["inner"]


def stats_width(mode, p):
    gap = p.s["inner"] // 2
    n = len(p.facts["abilities"])
    if mode == "six":
        return n * (stat_cell(p) + gap) - gap
    if mode == "three":
        return n // 2 * (stat_cell(p) + p.measure("\u0421\u0438\u043b", p.s["caption"]) + gap) - gap
    return p.measure("00 00 00 00 00 00", p.s["number"]) + p.s["inner"]


def state_texts(p):
    """The texts of the state line (OT, pain, morale, load): under the name, else the bottom strip (package 66)."""
    tr = words(p)
    return tuple("%s %s" % (tr(k), p.facts["numbers"][k]) for k in p.spec["state_cells"])


def state_widths(p):
    return tuple(max(p.s["press"], p.measure(t, p.s["body"]) + EDGE) for t in state_texts(p))


def state_width(p):
    ws = state_widths(p)
    return sum(ws) + p.s["inner"] * (len(ws) - 1)


def name_least(state, p):
    """The least width of the name block: the name may wrap, the state line under it may not."""
    return max(p.s["name_min"], state_width(p)) if state == "header" else p.s["name_min"]


def sheet_button(p):
    return p.measure(SHEET, p.s["body"]) + 2 * p.s["pad"]


def xp_button(p):
    """The small button "+ experience" beside the bar (package 87B)."""
    return p.measure(words(p)("xp.add"), p.s["body"]) + 2 * p.s["pad"] + p.s["gap"]


def header_fixed(p, state="header"):
    """The header without the ability cells: portrait, the name block (at least), experience, the sheet button, gaps,
    edges."""
    s = p.s
    return 2 * s["head"] + name_least(state, p) + s["xp_w"] + sheet_button(p) + xp_button(p) + (len(PARTS) + 1) * s["gap"] + 2 * s["pad"]


def header_plan(width, p):
    """(form of the abilities, place of the state line): six (one row) -> three (3 + 3) -> numbers, never 5 + 1
    (section 10.7); the state line stands in the header while even the plain numbers leave it room, else the strip."""
    modes = tuple(p.bp["stats"]) + (("numbers",) if "numbers" not in p.bp["stats"] else ())
    for state in ("header", "strip"):
        for mode in modes:
            if header_fixed(p, state) + stats_width(mode, p) <= width:
                return mode, state
    return "numbers", "strip"


def who(p):
    """The line under the name: class, level, race (an empty one is not there)."""
    f = p.facts
    return " \u00b7 ".join(x for x in (f["class"], "%s %s" % (words(p)("layout.level_word"), f["level"]), f["race"]) if x)


def name_width(width, p):
    """The name block takes what its texts need; the abilities stand right after it, the experience bar takes the rest
    of the header (package 66: no hole between the name and the abilities)."""
    least = name_least(p.state, p)
    room = least + width - header_fixed(p, p.state) - stats_width(p.stats, p)
    text = max(p.measure(p.facts["name"], p.s["label"]), p.measure(who(p), p.s["caption"])) + EDGE
    return max(least, min(text, room))


def name_height(width, p):
    """The name wraps (never cut), the class / level / race line and the state line stand under it."""
    nw = name_width(width, p)
    n = lines(p.facts["name"], p.s["label"], nw, p.measure)
    low = lines(who(p), p.s["caption"], nw, p.measure)
    return n * p.s["name_line"] + low * p.s["line"] + (p.s["press"] if p.state == "header" else 0)


def min_width(bid, p):
    s = p.s
    if bid in ("ac", "params"):
        return len(PARTS) * (s["cell_w"] + s["inner"]) - s["inner"] + 2 * s["pad"]
    if bid == "header":
        return header_fixed(p, "strip") + stats_width("numbers", p)
    if bid == "quick":                       # the first eight cells stay in one row (a ring has eight places too)
        n = min(s["quick_row"], max(1, int(p.facts["quick"])))
        return n * (s["quick"] + s["inner"]) - s["inner"] + 2 * s["pad"]
    return 0


# ------------------------------------------------------------------ the row of tabs
def tab_width(tid, p):
    return p.measure(words(p)("tab." + tid), p.s["body"]) + 2 * p.s["tab_pad"]


def more_width(p):
    return p.measure(words(p)("layout.block.more") + " \u25be", p.s["body"]) + 2 * p.s["tab_pad"]


def tab_row(ids, w, p):
    """(tabs in the row, tabs under "More"): every tab when their widths fit; "More" exists only when they do not
    (package 66, the owner)."""
    room = w - 2 * p.s["frame"]
    used = [tab_width(t, p) + p.s["tab_gap"] for t in ids]
    if sum(used) - p.s["tab_gap"] <= room:
        return tuple(ids), ()
    room -= more_width(p)
    n = scroll(used, room)
    return tuple(ids[:n]), tuple(ids[n:])


def fit_tabs(widths, room, gap, more, current=-1):
    """Package 70 (the real tab bar): (the tabs in the row, the tabs under "More") by their places. Every tab when they
    fit; else as many as fit beside the button "More" (its width), and the open tab is always one of them."""
    every = tuple(range(len(widths)))
    if sum(widths) + gap * max(0, len(widths) - 1) <= room:
        return every, ()
    room -= more
    n = scroll([w + gap for w in widths], room)
    row = list(every[:n])
    if 0 <= current < len(widths) and current not in row:
        while row and sum(widths[i] + gap for i in row) + widths[current] + gap > room:
            row.pop()
        row.append(current)
    return tuple(row), tuple(i for i in every if i not in row)


# ------------------------------------------------------------------ rows of the resource column
def resource_rows(facts, spec):
    """The resource rows this character has: no mana -> no mana row (principle 10)."""
    return tuple(r for r in spec["resource_rows"] if not r.get("show") or facts.get(r["show"]))


def resource_row_height(row, p):
    return row["height"]


def pool_height(name, w, p):
    """A class pool: the name (wrapped, never cut) beside the numbers, the flask with the -1 / +1 buttons."""
    room = w - 2 * p.s["pad"] - p.s["pool_tail"]
    return p.spec["pool_row"] + p.s["line"] * (lines(name, p.s["label"], room, p.measure) - 1)


def flow(widths, room, step, gap):
    """((x, y), ...) of boxes that stand one after another and go on in the next line (step lower) when the row is
    full, and the number of lines."""
    out, x, row = [], 0, 0
    for w in widths:
        if x and x + w > room:
            x, row = 0, row + 1
        out.append((x, row * step))
        x += w + gap
    return tuple(out), row + 1


def account(w, p):
    """The second group of the column (the owner, Q464): ((x, y, w, text, kind), ...) and its height. Plain
    numbers: comfort, training, attention, then the player's own counters (one example box in the wireframe). Folded at
    the last squeeze step: one button with its name that opens the list."""
    s, f, spec, tr = p.s, p.facts, p.spec["account"], words(p)
    if "account" in p.squeeze["fold"]:
        text = tr(spec["title"]) + " \u25be"
        return ((0, s["sep"] + s["inner"], p.measure(text, s["body"]) + 2 * s["inner"], text, "button"),), (
            s["sep"] + s["inner"] + s["press"])
    texts = ["%s (%s)" % (tr("resource." + r), f["account"][r]) for r in spec["rows"]]
    texts.append(tr(spec["own"], n=len(PARTS)))
    ws = [p.measure(t, s["body"]) + s["inner"] for t in texts]
    at, n = flow(ws, w - 2 * s["pad"], s["press"], s["inner"])
    top = s["sep"] + s["inner"] + s["line"] + 2
    kinds = ["text"] * len(spec["rows"]) + ["example"]
    return tuple((x, top + y, iw, t, k) for (x, y), iw, t, k in zip(at, ws, texts, kinds)), top + n * s["press"]


def status_head(w, p):
    """The title line of the statuses: ((x, y, w, kind, text), ...) and its height. Where the filters do not fit one
    line they become one button with a list (principle 3), the folded blocks become counters; nothing is cut."""
    s, f, fold, tr = p.s, p.facts, p.squeeze["fold"], words(p)
    texts = [("title", tr("layout.block.statuses"))] + [("button", tr(k)) for k in p.spec["status_filters"]]
    for short in (False, True):
        if short:
            texts = [("button", tr("layout.status.short", n=len(f["statuses"]))), texts[-1]]
            texts += [("button", "%s %d" % (tr("layout.short." + k), n)) for k, n in (
                ("favorites", len(f["favorites"])), ("reminders", f["reminders"])) if n and k in fold]
        ws = [p.measure(t, s["label"]) + s["inner"] if kind == "title" else max(s["press"], p.measure(t, s["body"])
                                                                                + 2 * s["inner"]) for kind, t in texts]
        at, n = flow(ws, w - 2 * s["pad"], s["row"] + s["frame"], s["frame"])
        if n == 1 and "filters" not in fold:
            break
    return tuple((x, y, iw, kind, t) for (x, y), iw, (kind, t) in zip(at, ws, texts)), n * (s["row"] + s["frame"])


def status_height(name, w, p):
    """One status row: the mark and the name (wrapped), the rounds, the buttons."""
    room = w - 2 * p.s["pad"] - p.s["status_tail"]
    return p.s["row"] + p.s["line"] * (lines(MARKS[True] + name, p.s["body"], room, p.measure) - 1)


# ------------------------------------------------------------------ the combat actions
HITS = ("resources.button.take_damage", "resources.button.heal")


def action_items(facts, spec, fold):
    """The rows of the actions panel as ((kind, key or text), ...): the round, then the actions with the attacks."""
    out = []
    for row in spec["action_rows"]:
        items = []
        for kind, what in row:
            if what in HITS and "hits" in fold:       # package 87A: the smallest window has them once, under the HP
                continue
            items += [("square", "")] * int(facts[what]) if kind == "square" else [(kind, what)]
        out.append(items)
    if facts["attacks"]:
        out.append([("attacks", str(len(facts["attacks"])))] if "attacks" in fold
                   else [("attack", a) for a in facts["attacks"]])
    return [out[0], [i for row in out[1:] for i in row]]


def action_text(kind, what, p):
    tr = words(p)
    if kind == "attack":
        name, hit = what
        return "%s %+d" % (name or tr("attack.unarmed"), int(hit or 0))
    if kind == "attacks":
        return tr("layout.act.attacks", n=what)
    return tr(what) if what else ""


def action_flow(w, p):
    """((x, y, w, h, kind, text), ...) inside the panel (its own origin) and the height: every button is placed, a row
    that does not fit goes on in the next line (also the squares: as many as the maximum); a word stays with the first
    square after it."""
    s = p.s
    room, out = w - 2 * s["pad"], []
    y = s["pad"]
    for row in action_items(p.facts, p.spec, p.squeeze["fold"]):
        x = 0
        for kind, what in row:
            text = action_text(kind, what, p)
            iw = s["square"] if kind == "square" else p.measure(text, s["body"]) + (
                0 if kind == "label" else 2 * s["inner"] + s["frame"])
            if x and x + iw + (s["inner"] + s["square"] if kind == "label" else 0) > room:
                x, y = 0, y + s["main"] + s["inner"]
            out.append((s["pad"] + x, y, min(iw, room), s["main"], kind, text))
            x += iw + s["inner"]
        y += s["main"] + s["inner"]
    return tuple(out), y - s["inner"] + s["pad"]


def quick_grid(w, p):
    """(columns, rows) of the quick-access cells at this width (all of them)."""
    s = p.s
    n = max(1, int(p.facts["quick"]))
    cols = min(n, max(1, (w - 2 * s["pad"] + s["inner"]) // (s["quick"] + s["inner"])))
    return cols, (n + cols - 1) // cols


# ------------------------------------------------------------------ heights
def height(bid, w, p):
    """The least height of a block at this width."""
    s, f = p.s, p.facts
    if bid == "header":
        return max(2 * s["head"] + s["inner"], name_height(w, p)) + 2 * (s["pad"] // 2)
    if bid == "strip":
        return s["row"]
    if bid == "hint":                      # the first-run line: the text and its button "Understood!" (Q462)
        return max(s["button"], lines(words(p)(f["hint"]), s["body"], w - hint_button(p), p.measure) * s["line"]) + s["inner"]
    if bid in ("ac", "params"):
        return 2 * s["pad"] + s["head"] + s["inner"] + len(PARTS) * (s["cell_h"] + s["inner"]) - s["inner"]
    if bid == "resources":
        rows = sum(resource_row_height(r, p) + s["inner"] for r in resource_rows(f, p.spec))
        pools = min((pool_height(n, w, p) for n, _c, _m in f["pools"]), default=0)
        return 2 * s["pad"] + s["head"] + s["inner"] // 2 + rows + pools + (s["line"] if len(f["pools"]) > 1 else 0) + (
            account(w, p)[1])
    if bid == "statuses":
        first = min((status_height(n, w, p) for n, _on in f["statuses"]), default=s["empty_row"])
        more = s["line"] if len(f["statuses"]) > 1 and "filters" not in p.squeeze["fold"] else 0     # the counter line
        return 2 * s["pad"] + status_head(w, p)[1] + s["inner"] + first + more
    if bid == "quick":
        rows = 1 if "quick" in p.squeeze.get("one_row", ()) else quick_grid(w, p)[1]       # the rest scrolls
        return 2 * s["pad"] + rows * (s["quick"] + s["inner"]) - s["inner"]
    if bid in ("favorites", "reminders"):
        return s["row"]
    if bid == "tabs":
        return s["tab"] + p.spec["blocks"]["tabs"]["min_work"]
    if bid == "actions":
        return action_flow(w, p)[1]
    return 0


def wanted(bid, w, p):
    """The height of a block when nothing in it scrolls: the statuses with all their rows, the quick cells with all
    theirs; the other blocks want no more than they need."""
    s, f = p.s, p.facts
    if bid == "statuses":
        rows = sum(status_height(n, w, p) for n, _on in f["statuses"]) or s["empty_row"]
        return 2 * s["pad"] + status_head(w, p)[1] + s["inner"] + rows
    if bid == "quick":
        return 2 * s["pad"] + quick_grid(w, p)[1] * (s["quick"] + s["inner"]) - s["inner"]
    return height(bid, w, p)


def hint_button(p):
    return p.measure(words(p)("hint.understood"), p.s["body"]) + 2 * p.s["inner"] + 2 * p.s["pad"] + p.s["gap"]


def scroll(heights, room):
    """How many rows of a list are fully visible in this room; the rest scrolls inside the list (section 7)."""
    n = used = 0
    for h in heights:
        if used + h > room:
            break
        n, used = n + 1, used + h
    return n
