"""The script that runs in the tab of the game (package 86 R) and the data file of the page. The script reads nothing
but counts of the signs below: no chat text, no name, no cookie. What the player was typing is kept in the page and put
back. Everything that goes in goes as JSON."""
import io
import json
import os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "page.json")
# a script goes only into a tab whose address begins with this; the browser is started at START
GAME = "https://app.roll20.net/editor"
START = "https://app.roll20.net/campaigns/search"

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


def data():
    with io.open(DATA, encoding="ascii") as f:
        return json.load(f)


def lines_of(text):
    """The lines of a copied roll: a chat takes them one by one; empty ones are not sent."""
    return [line for line in str(text).splitlines() if line.strip()]


def script(lines, prefix, page, look=False):
    args = {"lines": list(lines), "prefix": prefix, "selectors": page["selectors"],
            "pause": page["times"]["pause_ms"], "look": page["times"]["look_ms"] if look else 0}
    return SCRIPT % json.dumps(args)
