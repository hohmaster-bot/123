"""The version of the program (package 80): the date of the build, from this ONE place. Every file the program writes
says it in the field "app"; a file of a newer version is never written over (ARCH/compat.md). The build tool
(Wp_claude/tools/build_exe.py) writes its own date into the copy it builds."""

VERSION = "2026.12.23.1"


def key(text):
    """The order of two versions: the numbers of "2026.12.23" or "2026.12.23.1"; what is not such a text = ()."""
    try:
        return tuple(int(x) for x in str(text).split("."))
    except ValueError:
        return ()


def newer(app):
    """Was this written by a newer program? A file without "app" (made before the release) never is."""
    return bool(app) and key(app) > key(VERSION)
