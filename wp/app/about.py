"""Package 78 part E: what the window "About and authors" shows, read from the files of wp/legal/: the name
(build.json; the date is the version of wp/version.py, package 80), the authors (authors.json, edited by the owner) and the license texts. Qt-free; a missing or
broken file gives an empty text, never an error."""
import json
import os

from wp import version

FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "legal")
# (tab id, file): the texts in the order of the tabs
TEXTS = (("data", "DATA.txt"), ("ogl", "OGL.txt"), ("third_party", "THIRD_PARTY.txt"), ("cc_by", "CC-BY-3.0.txt"), ("lgpl", "LGPL-3.0.txt"), ("gpl", "GPL-3.0.txt"),
         ("psf", "PSF.txt"))


def read(name, folder=FOLDER):
    try:
        with open(os.path.join(folder, name), encoding="utf-8-sig") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return ""


def _data(name, folder):
    try:
        out = json.loads(read(name, folder))
    except ValueError:
        return {}
    return out if isinstance(out, dict) else {}


def release(folder=FOLDER):
    """(name of the release, the same for file names) of build.json; ("", "") = the program shows only its date."""
    build = _data("build.json", folder)
    name = str(build.get("release") or "").strip()
    return (name, str(build.get("release_file") or "").strip()) if name else ("", "")


def app_name(folder=FOLDER):
    """"WipeFinder 1.0 ..." for the title of the window, "About" and the log."""
    return " ".join(x for x in ("WipeFinder", release(folder)[0]) if x)


def facts(folder=FOLDER):
    """{"name", "date", "authors": (lines), "texts": ((tab id, text), ...)}."""
    build = _data("build.json", folder)
    lines = _data("authors.json", folder).get("lines")
    return {"name": " ".join(x for x in (str(build.get("name") or ""), release(folder)[0]) if x), "date": version.VERSION,
            "authors": tuple(str(x) for x in lines) if isinstance(lines, list) else (),
            "texts": tuple((key, read(file_, folder)) for key, file_ in TEXTS)}
