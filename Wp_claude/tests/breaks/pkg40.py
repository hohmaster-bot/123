"""Break registry: package 40 (P1 comfort row; later parts add their entries below)."""
UI1 = ("ui/test_p40a.py",)
RES = "wp/ui/data/resources.json"

ENTRIES = [
    # ------------------------------------------------------------ P1 comfort in the resources block (decision 7)
    dict(id="p40-comfort-row", file=RES,
         old='"order": ["hp", "balance", "spirit", "mana", "comfort"]',
         new='"order": ["hp", "balance", "spirit", "mana"]', suites=UI1,
         rule="decision 7: the comfort row in the resources block of the default profile"),
    dict(id="p40-comfort-buttons", file=RES,
         old='"comfort": ["minus", "plus"], "pool"', new='"pool"', suites=UI1,
         rule="decision 7: comfort -1 / +1 like the other resources"),
]
