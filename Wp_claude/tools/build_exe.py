"""Package 80 part B: the program as one folder, from a clean clone with one command:

  python Wp_claude/tools/build_exe.py                  -> dist/WipeFinder/WipeFinder.exe
  python Wp_claude/tools/build_exe.py --installer      -> also dist/WipeFinder-Setup-<date>.exe and -Update- (and .zip)
  python Wp_claude/tools/build_exe.py --version 2026.12.24 --dist dist_test   (a test build with another version)

It makes build/venv with the pinned versions of requirements.txt and runs PyInstaller: ONE FOLDER, windowed, no UPX,
no one-file mode, no administrator manifest. The layout:
  WipeFinder.exe, _internal/     Python and Qt (only the full installer replaces them)
  app/wp/                        our code (compiled) and data as plain files: the update installer replaces only them
_internal/runtime.id names the Python / Qt part; an update built for another one refuses (needs the full installer)."""
import argparse
import ast
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "..", "tests", "core"))
import wp_tmp  # noqa: E402  the temporary folders and the caches of the build
BUILD = os.path.join(ROOT, "build")
VENV = os.path.join(BUILD, "venv")
REQUIREMENTS = os.path.join(ROOT, "requirements.txt")
NAME = "WipeFinder"
COMPANY = "WipeFinder Team"
README_AS = "\u0418\u043d\u0441\u0442\u0440\u0443\u043a\u0446\u0438\u044f.txt"   # the same text as README.md
# not needed by the widgets: the software OpenGL of Qt, its network part and the translations of other languages
DROP_FILES = ("opengl32sw.dll", "qdirect2d.dll", "qtuiotouchplugin.dll", "Qt6Network.dll", "QtNetwork.pyd",
              "libcrypto-3-x64.dll", "libssl-3-x64.dll")
DROP_DIRS = ("tls", "networkinformation")
KEEP_WORDS = ("qtbase_ru.qm", "qtbase_en.qm")
BOOT = '''import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(sys.executable)), "app"))

from wp.ui.app import main

sys.exit(main())
'''
EXCLUDED = ("wp", "PySide6.QtNetwork", "tkinter", "unittest", "pydoc", "doctest", "pdb", "lib2to3", "setuptools", "pip")


def run(args, **kw):
    print(">", " ".join(os.path.basename(a) if os.path.isabs(a) else a for a in args[:6]), "...")
    subprocess.run(args, check=True, **kw)


def read(path):
    with io.open(path, encoding="utf-8") as f:
        return f.read()


def venv_python():
    """build/venv with exactly the pinned versions (made again when requirements.txt changes)."""
    python = os.path.join(VENV, "Scripts", "python.exe")
    mark = os.path.join(VENV, "requirements.sha")
    want = hashlib.sha256(read(REQUIREMENTS).encode("utf-8")).hexdigest()
    if os.path.exists(python) and os.path.exists(mark) and read(mark).strip() == want:
        return python
    shutil.rmtree(VENV, ignore_errors=True)
    run([sys.executable, "-m", "venv", VENV])
    run([python, "-m", "pip", "install", "--disable-pip-version-check", "-r", REQUIREMENTS])
    with io.open(mark, "w", encoding="ascii") as f:
        f.write(want + "\n")
    return python


def stage(version):
    """A copy of wp/ (nothing else of the repository) with the version of this build written into it."""
    out = os.path.join(BUILD, "stage")
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(os.path.join(ROOT, "wp"), os.path.join(out, "app", "wp"),
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    path = os.path.join(out, "app", "wp", "version.py")
    text = read(path)
    start = text.index('\nVERSION = "') + len('\nVERSION = "')
    text = text[:start] + version + text[text.index('"', start):]
    with io.open(path, "w", encoding="ascii", newline="\n") as f:
        f.write(text)
    os.makedirs(os.path.join(out, "boot"))
    with io.open(os.path.join(out, "boot", "boot.py"), "w", encoding="ascii", newline="\n") as f:
        f.write(BOOT)
    return out


def current_version():
    sys.path.insert(0, ROOT)
    from wp import version
    return version.VERSION


INSIDE = ("faulthandler",)              # package 87A2: it is in python312.dll itself, nothing is packed for it, so the
                                       # Python / Qt part (runtime.id) stays the same


def imported(wp_folder):
    """Every module outside wp/ that the code of wp/ imports: PyInstaller does not see our plain files, so these are
    given to it by name."""
    out = set()
    for folder, _dirs, files in os.walk(wp_folder):
        for name in files:
            if not name.endswith(".py"):
                continue
            tree = ast.parse(read(os.path.join(folder, name)))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    out.update(a.name for a in node.names)
                elif isinstance(node, ast.ImportFrom) and not node.level and node.module:
                    out.add(node.module)
                    out.update(node.module + "." + a.name for a in node.names)
    return sorted(m for m in out if m.split(".")[0] != "wp" and m not in INSIDE)


def modules_of(python, names):
    """Of `names` those that are modules (not functions or classes of a module)."""
    code = ("import importlib.util, json, sys\n"
            "out = []\n"
            "for n in json.loads(sys.stdin.read()):\n"
            "    try:\n"
            "        if importlib.util.find_spec(n) is not None:\n"
            "            out.append(n)\n"
            "    except (ImportError, AttributeError, ValueError):\n"
            "        pass\n"
            "print(json.dumps(out))\n")
    r = subprocess.run([python, "-c", code], input=json.dumps(names), capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def compile_code(python, app_folder):
    """The .py files become .pyc beside their data (a faster start); tracebacks name them as wp/..."""
    wp_folder = os.path.join(app_folder, "wp")
    run([python, "-c", "import compileall, sys; sys.exit(0 if compileall.compile_dir(sys.argv[1], legacy=True, "
         "ddir='wp', quiet=1) else 1)", wp_folder])
    for folder, _dirs, files in os.walk(wp_folder):
        for name in files:
            if name.endswith(".py"):
                os.remove(os.path.join(folder, name))


def version_file(version):
    nums = ([int(x) for x in version.split(".")] + [0, 0, 0, 0])[:4]
    strings = (("CompanyName", COMPANY), ("FileDescription", NAME), ("FileVersion", version), ("InternalName", NAME),
               ("OriginalFilename", NAME + ".exe"), ("ProductName", NAME), ("ProductVersion", version))
    body = ", ".join("StringStruct(%r, %r)" % s for s in strings)
    text = ("VSVersionInfo(ffi=FixedFileInfo(filevers=%s, prodvers=%s, mask=0x3f, flags=0x0, OS=0x40004, "
            "fileType=0x1, subtype=0x0, date=(0, 0)),\n kids=[StringFileInfo([StringTable('040904B0', [%s])]),\n"
            "       VarFileInfo([VarStruct('Translation', [1033, 1200])])])\n" % (tuple(nums), tuple(nums), body))
    path = os.path.join(BUILD, "version_info.txt")
    with io.open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def runtime_id(python, hidden):
    """What the Python / Qt part is made of: the interpreter, the pinned versions and the modules packed for our code."""
    r = subprocess.run([python, "-c", "import sys; print(sys.version)"], capture_output=True, text=True, check=True)
    text = r.stdout.strip() + "\n" + read(REQUIREMENTS) + "\n" + "\n".join(hidden) + BOOT
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def slim(internal):
    for folder, dirs, files in os.walk(internal):
        for name in [d for d in dirs if d in DROP_DIRS]:
            shutil.rmtree(os.path.join(folder, name))
            dirs.remove(name)
        for name in files:
            translation = name.endswith(".qm") and os.path.basename(folder) == "translations" and name not in KEEP_WORDS
            if name in DROP_FILES or translation:
                os.remove(os.path.join(folder, name))


def size_of(folder):
    return sum(os.path.getsize(os.path.join(d, f)) for d, _x, files in os.walk(folder) for f in files)


def iscc():
    """The compiler of Inno Setup 6."""
    for base in (os.environ.get("LOCALAPPDATA", ""), os.environ.get("ProgramFiles(x86)", ""),
                 os.environ.get("ProgramFiles", "")):
        for sub in ("Programs\\Inno Setup 6", "Inno Setup 6"):
            path = os.path.join(base, sub, "ISCC.exe")
            if base and os.path.exists(path):
                return path
    found = shutil.which("ISCC.exe")
    if found:
        return found
    raise SystemExit("Inno Setup 6 is not installed: winget install --id JRSoftware.InnoSetup --scope user")


def installers(out, dist, version):
    """WipeFinder-<release>-Setup-<version>.exe and -Update- in dist, each also in a .zip; the release name is read from
    wp/legal/build.json, an empty one leaves only the date."""
    with io.open(os.path.join(out, "_internal", "runtime.id"), encoding="ascii") as f:
        rid = f.read().strip()
    full = size_of(out) - size_of(os.path.join(out, "data"))
    script = os.path.join(HERE, "installer", "wipefinder.iss")
    made = []
    with io.open(os.path.join(ROOT, "wp", "legal", "build.json"), encoding="utf-8-sig") as f:
        legal = json.load(f)
    release, mark = legal.get("release") or "", legal.get("release_file") or ""
    named = ["/DRelease=" + release, "/DFileRelease=" + mark] if release else []
    for name, extra in (("Setup", []), ("Update", ["/DUpdate"])):
        run([iscc(), "/Qp", "/DSource=" + out, "/DVersion=" + version, "/DRuntimeId=" + rid, "/DFullSize=%d" % full,
             "/DIcon=" + os.path.join(BUILD, "wipefinder.ico"), "/DOutput=" + dist] + named + extra + [script])
        path = os.path.join(dist, "-".join([NAME] + ([mark] if release else []) + [name, version]) + ".exe")
        with zipfile.ZipFile(path[:-4] + ".zip", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            z.write(path, os.path.basename(path))
        made.append(path)
        print("%s: %.1f MB" % (os.path.basename(path), os.path.getsize(path) / 1e6))
    return made


def build(version="", dist=os.path.join(ROOT, "dist"), venv=True):
    version = version or current_version()
    wp_tmp.caches()
    python = venv_python() if venv else sys.executable
    staged = stage(version)
    app_folder = os.path.join(staged, "app")
    hidden = modules_of(python, imported(os.path.join(app_folder, "wp")))
    compile_code(python, app_folder)
    icon = os.path.join(BUILD, "wipefinder.ico")
    run([python, os.path.join(HERE, "make_icon.py"), icon])
    shutil.copy(icon, os.path.join(app_folder, "wp", "ui", "data", "wipefinder.ico"))     # the icon of the windows
    pyi = os.path.join(BUILD, "pyinstaller")
    args = [python, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed", "--noupx", "--name", NAME,
            "--icon", icon, "--version-file", version_file(version), "--distpath", os.path.join(pyi, "dist"),
            "--workpath", os.path.join(pyi, "work"), "--specpath", pyi, "--log-level", "WARN"]
    for m in EXCLUDED:
        args += ["--exclude-module", m]
    for m in hidden:
        args += ["--hidden-import", m]
    run(args + [os.path.join(staged, "boot", "boot.py")], cwd=os.path.join(staged, "boot"))
    out = os.path.join(dist, NAME)
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(os.path.join(pyi, "dist", NAME), out)
    shutil.copytree(app_folder, os.path.join(out, "app"))
    internal = os.path.join(out, "_internal")
    slim(internal)
    with io.open(os.path.join(internal, "runtime.id"), "w", encoding="ascii", newline="\n") as f:
        f.write(runtime_id(python, hidden) + "\n")
    readme = os.path.join(ROOT, "README.md")
    if os.path.exists(readme):
        with io.open(os.path.join(out, README_AS), "w", encoding="utf-8-sig", newline="\r\n") as f:
            f.write(read(readme))
    print("built %s %s: %.1f MB, our part %.1f MB" % (NAME, version, size_of(out) / 1e6,
                                                     size_of(os.path.join(out, "app")) / 1e6))
    return out, version


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", default="", help="the version of this build (default: wp/version.py)")
    ap.add_argument("--dist", default=os.path.join(ROOT, "dist"))
    ap.add_argument("--installer", action="store_true", help="also the installer and the update (needs Inno Setup 6)")
    ap.add_argument("--no-venv", action="store_true", help="use this Python and its packages (for debugging)")
    args = ap.parse_args(argv)
    dist = os.path.abspath(args.dist)
    out, version = build(args.version, dist, not args.no_venv)
    if args.installer:
        installers(out, dist, version)
    return 0


if __name__ == "__main__":
    sys.exit(main())
