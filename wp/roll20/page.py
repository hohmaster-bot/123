"""The scripts that run in the tab of the game (package 86 R) and the data file of the page. Everything that goes in goes as JSON;
what the player was typing is kept in the page and put back.

SCRIPT sends lines. It reads nothing but counts of the signs below: no chat text, no name, no cookie.

READER (package 95R; only when the player switched "Read the result of my rolls" on) sends ONE line and then waits for the message it
became: a NEW message, later than the last one that stood there, marked as the player's own, with exactly as many rolls in it as were
sent. The messages of others are passed over, nothing is read in them. What leaves the page are numbers only: the total and the faces
of the dice of each roll of that one message, and counts of the signs. No text and no name ever leave the page. Not certain which
message is ours = nothing is given back ("why")."""
import io
import json
import os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "page.json")
# a script goes only into a tab whose address begins with this; the browser is started at START
GAME = "https://app.roll20.net/editor"
START = "https://app.roll20.net/campaigns/search"

ONE = "\u200b"                          # a text that begins with it is ONE message of several lines (package 95, 0b)

SCRIPT = """(async (a) => {
  if (!location.href.startsWith(a.prefix)) return JSON.stringify({result: 'foreign', facts: {}});
  const s = a.selectors;
  const has = (q) => document.querySelectorAll(q).length;
  const f = document.querySelector(s.field);
  const b = document.querySelector(s.button);
  const facts = {field: has(s.field), button: has(s.button), messages: has(s.message), frames: has('iframe'),
                 hidden: document.hidden};
  if (!f || !b) return JSON.stringify({result: 'no chat', facts});
  const seen = [...document.querySelectorAll(s.message)].pop();
  let sent = 0;
  for (const line of a.lines) {
    const typed = f.value;
    f.value = line;
    f.dispatchEvent(new Event('input', {bubbles: true}));
    b.click();
    f.value = typed;
    sent += 1;
    if (sent < a.lines.length) await new Promise(r => setTimeout(r, a.pause));
  }
  if (a.look) {
    await new Promise(r => setTimeout(r, a.look));
    const all = [...document.querySelectorAll(s.message)];
    const at = all.indexOf(seen);
    facts.after = facts.messages + (seen ? all.length - 1 - at : all.length);
  }
  return JSON.stringify({result: 'ok', sent, facts});
})(%s)"""


READER = """(async (a) => {
  const s = a.selectors;
  if (!location.href.startsWith(a.prefix)) return JSON.stringify({result: 'foreign', facts: {}});
  const has = (q) => document.querySelectorAll(q).length;
  const f = document.querySelector(s.field);
  const b = document.querySelector(s.button);
  const facts = {field: has(s.field), button: has(s.button), messages: has(s.message), frames: has('iframe'),
                 hidden: document.hidden};
  if (!f || !b) return JSON.stringify({result: 'no chat', facts});
  const before = new Set(document.querySelectorAll(s.message));
  const fits = (m) => m.classList.contains(s.own) && m.querySelectorAll(s.roll).length === a.count;
  const late = [...before].filter(fits).length - a.known;
  const owed = Math.max(0, a.owed - Math.max(0, late));
  const typed = f.value;
  f.value = a.line;
  f.dispatchEvent(new Event('input', {bubbles: true}));
  b.click();
  f.value = typed;
  const fresh = () => [...document.querySelectorAll(s.message)].filter(m => !before.has(m));
  const mine = () => fresh().filter(fits);
  const total = (r) => /^-?[0-9]+$/.test(r.textContent.trim()) ? parseInt(r.textContent.trim(), 10) : null;
  const dice = (r) => {
    const t = s.title.map(n => r.getAttribute(n)).find(x => x) || '';
    const page = new DOMParser().parseFromString(t, 'text/html');
    return [...page.querySelectorAll(s.die)].map(d => parseInt(d.textContent, 10)).filter(n => !isNaN(n));
  };
  const whole = (m) => [...m.querySelectorAll(s.roll)].every(r => total(r) !== null);
  const pause = () => new Promise(r => setTimeout(r, a.every));
  const end = Date.now() + a.most;
  let rolls = null, why = 'late', left = -1;
  while (Date.now() < end) {
    await pause();
    if (mine().filter(whole).length <= owed) continue;
    await pause();
    const found = mine();
    left = 0;
    if (found.length === owed + 1) {
      rolls = [...found[owed].querySelectorAll(s.roll)].map(r => [total(r), dice(r)]);
      why = '';
    } else {
      why = 'two';
    }
    break;
  }
  facts.fresh = fresh().length;
  facts.own = fresh().filter(m => m.classList.contains(s.own)).length;
  facts.fit = mine().length;
  facts.with_dice = rolls ? rolls.filter(r => r[1].length).length : 0;
  if (left < 0) left = Math.max(0, owed + 1 - mine().length);
  return JSON.stringify({result: 'ok', sent: 1, facts, rolls, why, left,
                         known: [...document.querySelectorAll(s.message)].filter(fits).length});
})(%s)"""


def data():
    with io.open(DATA, encoding="ascii") as f:
        return json.load(f)


def rolls_in(line):
    """How many inline rolls Roll20 makes of a line."""
    return line.count("[[")


def lines_of(text):
    """The messages of a copied roll: a text that begins with ONE is one message with its line breaks; of the other looks every line is a
    message, empty ones are not sent."""
    text = str(text)
    if text.startswith(ONE):
        return [text] if text.strip(ONE).strip() else []
    return [line for line in text.splitlines() if line.strip()]


def reader(line, count, prefix, page, owed=0, known=0):
    """count = the rolls in the line; owed = the lines like it sent before whose message had not come: theirs come first, in their order;
    known = how many own messages like it stood there when that was seen."""
    args = {"line": line, "count": int(count), "owed": int(owed), "known": int(known), "prefix": prefix, "selectors": page["selectors"],
            "every": page["times"]["read_every_ms"], "most": page["times"]["read_ms"]}
    return READER % json.dumps(args)


def script(lines, prefix, page, look=False):
    args = {"lines": list(lines), "prefix": prefix, "selectors": page["selectors"],
            "pause": page["times"]["pause_ms"], "look": page["times"]["look_ms"] if look else 0}
    return SCRIPT % json.dumps(args)
