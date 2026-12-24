# The built program and its installer (package 80)

## Where data is (wp/app/paths.py)
- Built program (`sys.frozen`): `<folder of the exe>\data\` with `characters\`, `settings\` (app_settings.json,
  themes.json, images\, catalogs\), `log\`, `version.txt`, `backup-before-<version>\` (last 3).
- From the source: `--data DIR`, else `<home>\WipeFinder` as before.
- A data folder longer than 150 signs is used in the `\\?\` form (Windows' 260-sign limit is on by default).
- First start of the built program with no characters: offers to copy `<home>\WipeFinder` once (`data\old_data.txt`).
- Nothing is written outside the program folder; `sys.dont_write_bytecode` in the built program.

## Log (wp/app/report_log.py)
`data\log\WipeFinder-<date>.log`: written at closing and at once at an unexpected error; folder names are scrubbed;
the newest 10 stay. Help > Open the program folder leads there.

## Build (Wp_claude/tools/build_exe.py)
- `python Wp_claude/tools/build_exe.py [--installer] [--version X]`; venv in build/, versions pinned in requirements.txt.
- PyInstaller one folder: `WipeFinder.exe` + `_internal\` (Python, Qt) + `app\wp\` (our code as .pyc and data, plain
  files). PyInstaller does not see app\, so every import of wp/ is given as a hidden import.
- `_internal\runtime.id` = hash of the Python / Qt part and the hidden imports.
- A NEW third-party or stdlib import changes runtime.id: the update installer then refuses (full installer needed).
  Except the names in `INSIDE` of build_exe.py: modules that are in python312.dll itself (`faulthandler`, package 87A2).
- The Qt network part, extra platform plugins and translations are removed (`slim`).

## Installer (Wp_claude/tools/installer/wipefinder.iss, Russian texts in wipefinder_ru.isl)
- AppId `{7B0A6E2C-9D3F-4C7E-A4B1-5E0F2D8C9A31}`: NEVER change it (updates and removing find the program by it).
- Per user (no administrator), the folder always ends in `WipeFinder`, at most 200 signs, must be writable.
- `/DUpdate` = the update: only `app\` and the exe; refuses when not installed or runtime.id differs.
- Removing: a page "What to keep?" (characters, interface, own catalog); silent keeps all; `/KEEP=chars,ui,cat|none`
  for scripts. What is which file: tests/storage/test_p80_installer.py.
- The program holds the mutex `WipeFinderAppMutex` so the installer asks to close it.

## Checking a build
`WipeFinder.exe --selftest report.txt` (wp/ui/selftest.py, exit 0 = good). Live steps with mouse and keyboard:
`Wp_claude/tests/live/installed_story.ps1` (takes the mouse; waits until the computer is idle).
