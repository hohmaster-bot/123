"""Where the program keeps its data (package 80 part A), Qt-free. EVERYTHING of the installed program is inside its own
folder: <folder of the exe>/data/ with characters/, settings/ and log/. From the source: --data DIR, else the folder
under the home folder as before, so the development folder keeps working."""
import io
import os
import shutil
import sys

DATA_ARG = "--data"
INSTALLED = "data"                     # beside the exe
ANSWER = "old_data.txt"                # the question about the data of an earlier version was answered
SKIP = ("*.lock", "*.tmp")
# a data folder longer than this is used in the "\\?\" form: a file in it (a backup of a backup) would pass the old limit of
# 260 signs of Windows, which is still on by default
LONG = 150
PREFIX = "\\\\?\\"                     # \\?\


def installed():
    """Is this the built program (PyInstaller sets sys.frozen)?"""
    return bool(getattr(sys, "frozen", False))


def program_dir():
    """The folder of the exe; from the source: the folder that holds wp/."""
    if installed():
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def home_data(name, home=None):
    return os.path.join(home or os.path.expanduser("~"), name)


def long_form(path):
    """The path as Windows takes it when it is long (else as it is)."""
    if os.name != "nt" or path.startswith(PREFIX):
        return path
    full = os.path.abspath(path)
    if len(full) <= LONG:
        return path
    return PREFIX + ("UNC" + full[1:] if full.startswith("\\\\") else full)


def data_base(argv, name, home=None):
    """The data folder of this start; name = the folder under the home folder of a start from the source."""
    if DATA_ARG in argv[:-1]:
        return long_form(argv[argv.index(DATA_ARG) + 1])
    if installed():
        return long_form(os.path.join(program_dir(), INSTALLED))
    return home_data(name, home)


def writable(folder):
    """Can the program make and write files there? Nothing is left behind."""
    probe = os.path.join(folder, "write_test.tmp")
    try:
        os.makedirs(folder, exist_ok=True)
        with io.open(probe, "w", encoding="ascii") as f:
            f.write("x")
        os.remove(probe)
    except OSError:
        return False
    return True


def _characters(folder):
    try:
        return any(n.endswith(".json") for n in os.listdir(folder))
    except OSError:
        return False


def old_data(base, old, characters):
    """The data folder of an earlier version (old) when the question is due: this one has no characters yet, the old one
    has, and it was never answered."""
    if os.path.exists(os.path.join(base, ANSWER)) or os.path.normcase(os.path.abspath(base)) == os.path.normcase(
            os.path.abspath(old)):
        return ""
    if _characters(os.path.join(base, characters)) or not _characters(os.path.join(old, characters)):
        return ""
    return old


def answer_old(base, old, parts, yes):
    """yes: a plain copy of the folders `parts` of old into base (nothing is converted, old stays as it is). Either way
    the question is not asked again. A copy that fails raises OSError and is asked again the next time."""
    os.makedirs(base, exist_ok=True)
    if yes:
        for part in parts:
            src = os.path.join(old, part)
            if os.path.isdir(src):
                shutil.copytree(src, os.path.join(base, part), ignore=shutil.ignore_patterns(*SKIP),
                                dirs_exist_ok=True)
    with io.open(os.path.join(base, ANSWER), "w", encoding="ascii", newline="\n") as f:
        f.write("copied\n" if yes else "not copied\n")
