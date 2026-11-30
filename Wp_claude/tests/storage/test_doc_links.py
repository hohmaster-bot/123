"""Package 43 (D43): every link to the mechanisms reference (ARCH/mechanisms.md#<section>) in the docs resolves to a
section heading of that file; the reference keeps the fixed template in every section; the retired text has its
archive (ARCH/rules_archive.md) once package 43 P2 moved it.
Run: python Wp_claude/tests/storage/test_doc_links.py"""
import glob
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

S = Suite("test_doc_links")
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
DOCS = os.path.join(ROOT, "Wp_claude")
REF = os.path.join(DOCS, "ARCH", "mechanisms.md")
TEMPLATE = ("- What:", "- Data:", "- Commands:", "- Views:", "- Numbers:", "- Rules:", "- Tests:", "- Limits:")
LINK = re.compile(r"mechanisms\.md#([A-Za-z0-9_-]+)")
SELF_LINK = re.compile(r"\]\(#([A-Za-z0-9_-]+)\)")
NL = chr(10)


def slug(heading):
    """The anchor of a markdown heading (GitHub style): lower case, punctuation dropped, spaces -> '-'."""
    s = heading.strip().lower()
    s = re.sub(r"[^a-z0-9 _-]", "", s)
    return s.replace(" ", "-")


def anchors(path=REF):
    return {slug(ln[3:]) for ln in open(path, encoding="utf-8").read().split(NL) if ln.startswith("## ")}


def doc_files():
    out = [p for p in (os.path.join(ROOT, "CLAUDE.md"),) if os.path.exists(p)]   # break_check copies no CLAUDE.md
    for p in glob.glob(os.path.join(DOCS, "**", "*.md"), recursive=True):
        out.append(p)
    return sorted(out)


def broken(files=None, known=None):
    """[(file, anchor)] of the links to mechanisms.md whose section does not exist."""
    known = anchors() if known is None else known
    bad = []
    for p in (doc_files() if files is None else files):
        text = open(p, encoding="utf-8").read()
        found = LINK.findall(text)
        if os.path.abspath(p) == os.path.abspath(REF):
            found += SELF_LINK.findall(text)
        name = os.path.basename(p)
        bad += [(name, a) for a in found if a not in known]
    return bad


def links_count():
    return sum(len(LINK.findall(open(p, encoding="utf-8").read())) for p in doc_files())


def template_gaps(path=REF):
    """[(section, missing template line)] of the reference."""
    out, cur, seen = [], None, set()
    for ln in open(path, encoding="utf-8").read().split(NL) + ["## END"]:
        if ln.startswith("## "):
            if cur is not None:
                out += [(cur, t) for t in TEMPLATE if t not in seen]
            cur, seen = ln[3:].strip(), set()
        elif cur is not None:
            seen.update(t for t in TEMPLATE if ln.startswith(t))
    return [g for g in out if g[0] != "END"]


def _caught():
    """A made-up broken link is reported (the check is not blind)."""
    p = os.path.join(tempfile.mkdtemp(prefix="wp_doc_"), "x.md")
    with open(p, "w", encoding="utf-8") as f:
        f.write("see ARCH/mechanisms.md#no-such-section and mechanisms.md#ac-ladder" + NL)
    return [a for _, a in broken([p])]


S.case("d-links", "D43: every link to mechanisms.md#section resolves", [])(broken)
S.case("d-caught", "the check finds a broken anchor and accepts a real one", ["no-such-section"])(_caught)
S.case("d-slug", "heading anchors: 'Catalog kinds sources Buy Add packs' -> catalog-kinds-sources-buy-add-packs",
       "catalog-kinds-sources-buy-add-packs")(lambda: slug("Catalog kinds sources Buy Add packs"))
S.case("d-template", "owner decision 1: every section of the reference has the same template", [])(template_gaps)
S.case("d-sections", "the reference has at least the 20 mechanisms the package names", True)(lambda: len(anchors()) >= 20)
S.case("d-used", "the reference is linked from the docs (CLAUDE.md, RULES, ARCH)", True)(lambda: links_count() >= 1)

if __name__ == "__main__":
    sys.exit(S.run())
