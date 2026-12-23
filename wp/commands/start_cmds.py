"""The strip of the start of a combat (package 83 D3): its cross and the mark of a pressed button."""
from dataclasses import replace

from wp.commands.base import command, commit


@command
def close_start_strip(ch):
    return commit(replace(ch, start_strip=False, start_used=()), "close_start_strip", "start strip closed")


@command
def mark_start(ch, key=""):
    """A button of the strip was pressed: it stays marked while the strip is open."""
    used = ch.start_used if key in ch.start_used else ch.start_used + (str(key),)
    return commit(replace(ch, start_used=used), "mark_start", "start strip: %s used" % key)
