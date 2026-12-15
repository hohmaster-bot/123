"""How much room one block of the layout spec needs (package 65): heights and minimal widths from the DATA of the
character. Pure arithmetic for wp/ui/layout_spec.py; measure(text, px) gives the width of a text (the wireframe tool
passes the real font, the default is an estimate). No Qt."""
MEAN = 0.58                    # the estimate: one letter is about this part of the font size wide

PARTS = ("left", "middle", "right")   # the AC and Parameters blocks are 3 x 3
SHEET = "\u041b\u0438\u0441\u0442 \u043f\u0435\u0440\u0441\u043e\u043d\u0430\u0436\u0430"     # the sheet button


def estimate(text, px):
    return int(len(text) * px * MEAN) + 1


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


def header_fixed(p):
    """The header without the ability cells: portrait, name (at least), experience, the sheet button, gaps, edges."""
    s = p.s
    button = p.measure(SHEET, s["body"]) + 2 * s["pad"]
    return 2 * s["head"] + s["name_min"] + s["xp_w"] + button + (len(PARTS) + 1) * s["gap"] + 2 * s["pad"]


def name_width(width, p):
    """The room of the character's name in the header: everything the other parts leave."""
    inner = header_fixed(p) - p.s["name_min"] + stats_width(stats_mode(width, p), p)
    return max(p.s["name_min"], width - inner)


def name_height(width, p):
    """The name wraps (never cut), the class / level / race line stands under it."""
    n = lines(p.facts["name"], p.s["label"], name_width(width, p), p.measure)
    return n * p.s["name_line"] + p.s["line"]


def stats_mode(width, p):
    """six (one row) -> three (3 + 3) -> numbers: never 5 + 1 (section 10.7). The breakpoint gives the allowed ones."""
    for mode in p.bp["stats"]:
        if header_fixed(p) + stats_width(mode, p) <= width:
            return mode
    return "numbers"


def min_width(bid, p):
    s = p.s
    if bid in ("ac", "params"):
        return len(PARTS) * (s["cell_w"] + s["inner"]) - s["inner"] + 2 * s["pad"]
    if bid == "header":
        return header_fixed(p) + stats_width("numbers", p)
    if bid == "quick":                       # the first eight cells stay in one row (a ring has eight places too)
        n = min(s["quick_row"], max(1, int(p.facts["quick"])))
        return n * (s["quick"] + s["inner"]) - s["inner"] + 2 * s["pad"]
    return 0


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


def status_height(name, w, p):
    """One status row: the name (wrapped), the rounds, the buttons."""
    room = w - 2 * p.s["pad"] - p.s["status_tail"]
    return p.s["row"] + p.s["line"] * (lines(name, p.s["body"], room, p.measure) - 1)


# ------------------------------------------------------------------ the combat actions
def action_items(facts, spec, fold):
    """The rows of the actions panel as ((kind, key or text), ...): the round, then the actions with the attacks."""
    out = []
    for row in spec["action_rows"]:
        items = []
        for kind, what in row:
            items += [("square", "")] * int(facts[what]) if kind == "square" else [(kind, what)]
        out.append(items)
    if facts["attacks"]:
        out.append([("attacks", str(len(facts["attacks"])))] if "attacks" in fold
                   else [("attack", a) for a in facts["attacks"]])
    return [out[0], [i for row in out[1:] for i in row]]


def action_text(kind, what, p):
    tr = p.facts.get("tr") or (lambda key, **kw: key.rsplit(".", 1)[-1])
    if kind == "attack":
        name, hit = what
        return "%s %+d" % (name or tr("attack.unarmed"), int(hit or 0))
    if kind == "attacks":
        return tr("layout.act.attacks", n=what)
    return tr(what) if what else ""


def action_flow(w, p):
    """((x, y, w, h, kind, text), ...) inside the panel (its own origin) and the height: every button is placed, a row
    that does not fit goes on in the next line."""
    s = p.s
    room, out = w - 2 * s["pad"], []
    y = s["pad"]
    for row in action_items(p.facts, p.spec, p.squeeze["fold"]):
        x = 0
        for kind, what in row:
            text = action_text(kind, what, p)
            iw = s["square"] if kind == "square" else p.measure(text, s["body"]) + (
                0 if kind == "label" else 2 * s["inner"] + s["frame"])
            if x and x + iw > room:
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
    if bid in ("ac", "params"):
        return 2 * s["pad"] + s["head"] + s["inner"] + len(PARTS) * (s["cell_h"] + s["inner"]) - s["inner"]
    if bid == "resources":
        rows = sum(resource_row_height(r, p) + s["inner"] for r in resource_rows(f, p.spec))
        pools = min((pool_height(n, w, p) for n, _c, _m in f["pools"]), default=0)
        return 2 * s["pad"] + s["head"] + rows + pools
    if bid == "statuses":
        first = min((status_height(n, w, p) for n, _on in f["statuses"]), default=s["empty_row"])
        return 2 * s["pad"] + s["row"] + s["inner"] + first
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


def scroll(heights, room):
    """How many rows of a list are fully visible in this room; the rest scrolls inside the list (section 7)."""
    n = used = 0
    for h in heights:
        if used + h > room:
            break
        n, used = n + 1, used + h
    return n
