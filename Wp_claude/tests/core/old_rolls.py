"""Package 95R: the look with labels is the default of a copied roll. A suite that asks for the exact old lines ("/r 1d20+3 \\ Saw") imports
this module: its players have chosen the old look, which stays a choice. The new look: tests/ui/test_p95r_look.py."""
import _runner  # noqa: F401  the path of the program
from wp.settings import schema

schema.KEYS["roll_format"] = dict(schema.KEYS["roll_format"], default="rolls")
