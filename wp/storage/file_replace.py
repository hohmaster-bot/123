"""os.replace for the atomic saves (package 74). On Windows another program (the antivirus, the indexer) may hold a file it
has just seen for a moment: the replace is refused with PermissionError and the change of the player was lost (measured:
1 of 1400 writes). A few short tries more; the last refusal is raised as before (the old file is kept)."""
import os
import time

TRIES = 10
WAIT = 0.03                            # seconds between the tries


def replace(tmp, path):
    for _ in range(TRIES - 1):
        try:
            return os.replace(tmp, path)
        except PermissionError:
            time.sleep(WAIT)
    return os.replace(tmp, path)
