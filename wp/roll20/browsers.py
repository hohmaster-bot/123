"""The browsers of this computer that can throw into Roll20 (package 86 R): the known folders and "App Paths" of the
registry, read only."""
import os
from collections import namedtuple

from wp.roll20.links import CHROMIUM, FIREFOX

Browser = namedtuple("Browser", "bid name path family")
# id, the name shown, the end of the known path, the family
KNOWN = (("opera_gx", "Opera GX", ("Opera GX", "opera.exe"), CHROMIUM),
         ("opera", "Opera", ("Opera", "opera.exe"), CHROMIUM),
         ("chrome", "Chrome", ("Google", "Chrome", "Application", "chrome.exe"), CHROMIUM),
         ("edge", "Edge", ("Microsoft", "Edge", "Application", "msedge.exe"), CHROMIUM),
         ("firefox", "Firefox", ("Mozilla Firefox", "firefox.exe"), FIREFOX))
APP_PATHS = "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\App Paths\\"


def app_paths(exe):
    """The paths the registry knows for this program (HKCU, then HKLM)."""
    try:
        import winreg
    except ImportError:
        return []
    out = []
    for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        try:
            value = winreg.QueryValue(hive, APP_PATHS + exe)
        except OSError:
            continue
        if value:
            out.append(value.strip('"'))
    return out


def roots(env):
    local = env.get("LOCALAPPDATA", "")
    found = [os.path.join(local, "Programs") if local else "", env.get("ProgramFiles", ""),
             env.get("ProgramFiles(x86)", ""), local]
    return [r for r in found if r]


def _is(bid, path):
    """A path of the registry: "opera.exe" is Opera or Opera GX by its folder."""
    gx = "opera gx" in path.lower()
    return gx if bid == "opera_gx" else not gx


def find(env=None, registry=app_paths, exists=os.path.isfile):
    env = os.environ if env is None else env
    out = []
    for bid, name, tail, family in KNOWN:
        paths = [os.path.join(r, *tail) for r in roots(env)]
        paths += [p for p in registry(tail[-1]) if _is(bid, p)]
        path = next((p for p in paths if exists(p)), None)
        if path:
            out.append(Browser(bid, name, path, family))
    return out
