"""Break registry: package 43 (P2 the mechanisms reference links and template; P4 the qualification abilities; later
parts add their entries)."""
DL = ("storage/test_doc_links.py",)
REF = "Wp_claude/ARCH/mechanisms.md"

ENTRIES = [
    # ------------------------------------------------------------ P2 the reference: links resolve, one template
    dict(id="p43-doc-anchor", file=REF, old="## Rerolls\n", new="## Reroll charges\n", suites=DL,
         rule="D43: a link to mechanisms.md#rerolls (RULES/buffs.md) must resolve"),
    dict(id="p43-doc-template", file=REF, old="- Limits: none known.\n\n## Rerolls", new="\n## Rerolls", suites=DL,
         rule="owner decision 1: every mechanism in the same template"),
]
