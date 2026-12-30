"""The names of the abilities of a race without the race (package 102, A7 [OWNER]): "Ragmal: speed" -> "Speed", where the heading says the race;
the data keep the whole name. The words of an entry that only gives numbers: wp/app/data/race_facts.json {entry id: text}."""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "race_facts.json")
_FACTS = {}


def facts():
    if not _FACTS:
        with open(PATH, encoding="utf-8") as f:
            _FACTS.update(json.load(f))
    return _FACTS


def short(name, race):
    """The name without "<race>: " at its head."""
    name, head = str(name), str(race) + ":"
    if not race or not name.casefold().startswith(head.casefold()):
        return name
    rest = name[len(head):].strip()
    return rest[:1].upper() + rest[1:] if rest else name


def text_of(entry):
    return str(entry.get("text") or entry.get("description") or facts().get(entry.get("id"), ""))
