"""Package 57 Part 4: import the psionic powers of the System Reference Document v3.5 (Open Game Content, Open Game
License 1.0a; its Product Identity list names no psionic power) as catalog spells.
    python Wp_claude/tools/build_psionics.py              (download the four SRD power pages)
    python Wp_claude/tools/build_psionics.py --dir PATH   (local copies psionicPowersAtoC.html ... QtoW.html)
Source: the HTML SRD v3.5 (wp/catalog/data/spells/SOURCE.md names the mirror and the date). Output:
wp/catalog/data/spells/psionic.json (kind spells, module psionics, English texts; Russian later).
- school = the DISCIPLINE line of the power ("Telepathy [Mind-Affecting]"); the field discipline = its first word
  (clairsentience, metacreativity, psychokinesis, psychometabolism, psychoportation, telepathy);
- levels = the Level line ("Psion/wilder 3, psychic warrior 3"; a specialist "Telepath 2" = the psion of that
  discipline); circle = the lowest level of the line (assumption Q413);
- mana_cost empty = the circle table of RULES/classes_magic.md "Spell cost" (0, 1, 3, 5 ... 17: the same numbers as
  the SRD power points of a power level); the SRD power points stay as the field power_points (Q414);
- the texts are copied as they are; nothing is rolled or computed. The status blocks come from the audit tables (queue task 40) and survive a rebuild.
"""
import argparse
import html
import io
import json
import os
import re
import sys
import urllib.request

BASE = "https://ics.upjs.sk/~novotnyr/adnd/srd/"
PAGES = ("psionicPowersAtoC.html", "psionicPowersDtoF.html", "psionicPowersGtoP.html", "psionicPowersQtoW.html")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "wp", "catalog", "data", "spells", "psionic.json")
SPECIALISTS = {"seer": "clairsentience", "shaper": "metacreativity", "kineticist": "psychokinesis",
               "egoist": "psychometabolism", "nomad": "psychoportation", "telepath": "telepathy"}
DISCIPLINES = tuple(SPECIALISTS.values())
FIELDS = (("Level", "levels"), ("Display", "display"), ("Manifesting Time", "casting_time"), ("Range", "range"),
          ("Target", "target"), ("Targets", "target"), ("Area", "area"), ("Effect", "effect"),
          ("Duration", "duration"), ("Saving Throw", "save"), ("Power Resistance", "sr"),
          ("Power Points", "power_points"))


def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read().decode("latin-1")


def text_of(fragment):
    t = re.sub(r"\s+", " ", fragment)              # the HTML lines are hard-wrapped: one paragraph = one line
    t = re.sub(r"<br\s*/?>", "\n", t)
    t = re.sub(r"</p>|</li>|</tr>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    lines = [re.sub(r"\s+", " ", x).strip() for x in t.split("\n")]
    return "\n".join(x for x in lines if x)


def powers_of(page):
    """[(name, raw html of the block)] of one SRD page: every power starts with <h6><a name=...></a>Name</h6>."""
    parts = re.split(r"<h6>\s*<a name=\"[^\"]*\">\s*</a>", page)
    out = []
    for p in parts[1:]:
        m = re.match(r"(.*?)</h6>(.*)", p, re.S)
        if m:
            out.append((text_of(m.group(1)), m.group(2)))
    return out


def circle_of(levels):
    nums = [int(x) for x in re.findall(r"(\d+)", levels)]
    return min(nums) if nums else None


def classes_of(levels):
    out = []
    for part in levels.split(","):
        name = re.sub(r"\s*\d+\s*$", "", part.strip()).lower()
        for c in name.split("/"):
            c = c.strip()
            if c and c not in out:
                out.append(c)
    return out


def entry(name, block, taken):
    body = block.split("<h6", 1)[0]
    m = re.match(r"\s*(?:<span[^>]*>(.*?)</span>|([^<]+)<br)", body, re.S)
    school = text_of(m.group(1) or m.group(2)) if m else ""
    first = school.split(" ")[0].lower() if school else ""
    e = {"name": name, "module": "psionics", "school": school,
         "discipline": next((d for d in DISCIPLINES if d[:9] == first[:9]), first)}   # "Psychokinetic" (SRD typo)
    for label, key in FIELDS:
        f = re.search(r"<(?:b|span style=\"font-weight: bold;\")>\s*%s:\s*</(?:b|span)>(.*?)<br" % re.escape(label),
                      body, re.S)
        if f and key not in e:
            e[key] = text_of(f.group(1))
    levels = e.get("levels", "")
    circle = circle_of(levels)
    if circle is None:
        return None
    paras = re.findall(r"<p[^>]*>(.*?)</p>", body, re.S)
    e.update(circle=circle, mana_cost=None, classes=classes_of(levels),
             description="\n".join(text_of(p) for p in paras), book="SRD 3.5 Psionics", components="")
    if e.get("effect") and not e.get("area"):
        e["area"] = e.pop("effect")
    e.pop("effect", None)
    base = "psi_" + (re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "power")
    sid, n = base, 2
    while sid in taken:
        sid, n = "%s_%d" % (base, n), n + 1
    taken.add(sid)
    return dict({"id": sid}, **e)


def kept_blocks():
    """{power id: status_block} of the current file (queue task 40): a rebuild keeps the statuses, as build_spells.py does."""
    if not os.path.exists(OUT):
        return {}
    with io.open(OUT, encoding="utf-8") as f:
        return {e["id"]: e["status_block"] for e in json.load(f).get("entries", []) if e.get("status_block")}


def build(pages):
    taken, out, blocks = set(), [], kept_blocks()
    for page in pages:
        for name, block in powers_of(page):
            e = entry(name, block, taken)
            if e is not None:
                if e["id"] in blocks:
                    e["status_block"] = blocks[e["id"]]
                out.append(e)
    return out


def write(entries):
    data = {"kind": "spells", "format": 1, "title": "Psionic powers (SRD 3.5)", "counter": 0, "retired": [],
            "meta": {"source_url": BASE, "pages": list(PAGES),
                     "licence": "Open Game License 1.0a (System Reference Document v3.5, Open Game Content)"},
            "source": {"id": "psionics", "name": "Psionics (SRD 3.5)", "name_i18n": {"en": "Psionics (SRD 3.5)"}},
            "entries": entries}
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="", help="a folder with local copies of the four SRD power pages")
    a = ap.parse_args(argv)
    pages = []
    for name in PAGES:
        if a.dir:
            with io.open(os.path.join(a.dir, name), encoding="latin-1") as f:
                pages.append(f.read())
        else:
            try:
                pages.append(fetch(BASE + name))
            except OSError as e:
                print("download failed (%s): save the pages and run with --dir PATH" % e)
                return 1
    entries = build(pages)
    write(entries)
    by = {}
    for e in entries:
        by[e["discipline"]] = by.get(e["discipline"], 0) + 1
    print("powers %d -> %s; by discipline %s" % (len(entries), OUT, json.dumps(by, sort_keys=True)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
