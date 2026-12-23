# Package 80 part E: the 12 most important steps of the story in the INSTALLED program through real mouse and keyboard.
#   powershell -ExecutionPolicy Bypass -File installed_story.ps1 -Exe <WipeFinder.exe> -Home <a test home folder>
#     -Out <folder for pictures> -Mage <Mag.json: a caster for the step "cast"> [-IdleSeconds 180] [-WaitMinutes 30]
# It starts only when nobody has touched the mouse or the keyboard for IdleSeconds (it takes both). The test home keeps
# the program from seeing the real one. ASCII only: the words come from wp/i18n/ru.json and the catalog.
param([string]$Exe, [string]$TestHome, [string]$Out, [int]$IdleSeconds = 180, [int]$WaitMinutes = 30,
      [string]$Spell = "Mage Hand", [string]$Character = "Proba", [string]$Item = "Verevka", [string]$Mage = "")

Add-Type @"
using System; using System.Runtime.InteropServices;
public class Quiet { [StructLayout(LayoutKind.Sequential)] public struct L { public uint s; public uint t; }
  [DllImport("user32.dll")] public static extern bool GetLastInputInfo(ref L l);
  public static int Seconds() { var l = new L(); l.s = 8; GetLastInputInfo(ref l); return (Environment.TickCount - (int)l.t) / 1000; } }
"@
$wait = [Diagnostics.Stopwatch]::StartNew()
while ([Quiet]::Seconds() -lt $IdleSeconds) {
  if ($wait.Elapsed.TotalMinutes -ge $WaitMinutes) { "NOT RUN: the computer was in use for $WaitMinutes minutes"; exit 2 }
  Start-Sleep -Seconds 10
}
"starting after $([int]$wait.Elapsed.TotalSeconds) s of waiting"

New-Item -ItemType Directory -Force $TestHome, $Out | Out-Null
# a new character is not a caster: the step "cast" opens a ready one
if ($Mage) {
  $chars = Join-Path (Split-Path $Exe) "data\characters"
  New-Item -ItemType Directory -Force $chars | Out-Null
  Copy-Item -LiteralPath $Mage $chars
}
# the file is read after every step: the program must save at once (its default is every two minutes)
$set = Join-Path (Split-Path $Exe) "data\settings\app_settings.json"
if (Test-Path -LiteralPath $set) {
  $text = [IO.File]::ReadAllText($set)
  if ($text -notmatch '"autosave_mode"') {
    [IO.File]::WriteAllText($set, ($text -replace '"values":\s*\{', '"values": {"autosave_mode": "every_command",')) }
} else {
  New-Item -ItemType Directory -Force (Split-Path $set) | Out-Null
  [IO.File]::WriteAllText($set, '{"kind": "app_settings", "format": 1, "values": {"autosave_mode": "every_command"}, "profiles": {}}')
}
$was = $env:USERPROFILE; $env:USERPROFILE = $TestHome
$p = Start-Process $Exe -PassThru
$env:USERPROFILE = $was
. (Join-Path $PSScriptRoot "ui_hands.ps1") -Id $p.Id
$data = Join-Path (Split-Path $Exe) "data"
$file = Join-Path $data "characters\$Character.json"
$n = 0; $failed = 0

function Sheet { (Get-Content -LiteralPath $file -Encoding UTF8 -Raw | ConvertFrom-Json).character }
function Step([string]$name, [scriptblock]$do, [scriptblock]$check) {
  $script:n++
  try {
    & $do
    Start-Sleep -Milliseconds 800
    $got = & $check
    if (-not $got) { throw "the check did not pass" }
    "{0,2} OK   {1}: {2}" -f $script:n, $name, $got
  } catch {
    $script:failed++
    "{0,2} FAIL {1}: {2}" -f $script:n, $name, $_.Exception.Message
    Names | Select-Object -First 60 | ForEach-Object { "      $_" }
    Picture ("{0:D2}-failed" -f $script:n)
    try { Type-Keys "{ESC}"; Type-Keys "{ESC}" } catch { }   # a window left open must not spoil the next step
  }
  Picture ("{0:D2}" -f $script:n)
}
# only the windows of the program, never the whole screen
function Picture([string]$tag) {
  foreach ($w in (Windows-Of)) {
    $r = $w.Current.BoundingRectangle
    if ($r.Width -le 0) { continue }
    $bmp = New-Object System.Drawing.Bitmap([int]$r.Width, [int]$r.Height)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen([int]$r.X, [int]$r.Y, 0, 0, $bmp.Size)
    $bmp.Save((Join-Path $Out "$tag.png")); $g.Dispose(); $bmp.Dispose()
    break
  }
}
# the Windows dialog "Open": it starts in the folder of the characters, the name is enough
function Open-Character([string]$name) {
  Menu 'menu.character' 'menu.open'
  Start-Sleep 2
  Type-Keys "$name.json{ENTER}"
  Start-Sleep 1
}
function Menu([string]$top, [string]$item) {
  Click (T $top) 'MenuItem'
  Click (T $item) 'MenuItem'
}
function Hold([byte]$vk, [int]$ms, [scriptblock]$while) {
  [Hands]::keybd_event($vk, 0, 0, [UIntPtr]::Zero)
  try { Start-Sleep -Milliseconds $ms; & $while } finally { [Hands]::keybd_event($vk, 0, 2, [UIntPtr]::Zero) }
}

Step "start" { $null = Wait-For "*WipeFinder*" "Window" -like -ms 30000
  if (@(Find-All (T 'hint.understood') 'Button').Count) { Click (T 'hint.understood') 'Button' } } {
  $p.Refresh(); $p.MainWindowTitle }

Step "new character" { Menu 'menu.character' 'menu.new_character'; Type-Keys "$Character{ENTER}" } {
  $p.Refresh(); if ((Test-Path -LiteralPath $file) -and $p.MainWindowTitle -like "*$Character*") { $p.MainWindowTitle } }

$script:hp = 0
Step "damage" { $script:hp = [int](Sheet).hp_current
  Click (T 'resources.button.take_damage') 'Button'; Type-Keys "3"; Click (T 'hit.apply') 'Button'; Click (T 'hit.close') 'Button' } {
  $now = [int](Sheet).hp_current; if ($now -lt $script:hp) { "hp $($script:hp) -> $now" } }

Step "heal" { $script:hp = [int](Sheet).hp_current
  Click (T 'resources.button.heal') 'Button'; Type-Keys "1{ENTER}" } {
  $now = [int](Sheet).hp_current; if ($now -gt $script:hp) { "hp $($script:hp) -> $now" } }

Step "cast" {
  Open-Character 'Mag'
  Menu 'menu.view' 'menu.editor'
  Click (T 'tab.spells') 'CheckBox'
  Choose (T 'tabs_page.spells.mode.known') (T 'tabs_page.spells.mode.all')
  $box = @(Of-Type 'Edit')[0]
  if (-not $box) { throw "no search field" }
  Click-El $box; Type-Keys $Spell
  Start-Sleep 2
  Click-El (Wait-For $Spell 'DataItem')
  Click (T 'tabs_page.spells.add') 'Button'
  Type-Keys "{ENTER}"                                   # which circle
  Menu 'menu.view' 'menu.editor'
  Choose (T 'tabs_page.spells.mode.all') (T 'tabs_page.spells.mode.known')
  Click (T 'tabs_page.spells.cast') 'Button'           # the button in the row of the one spell
  Start-Sleep 1
  if (@(Windows-Of)[0].FindAll([System.Windows.Automation.TreeScope]::Children,
        (New-Object System.Windows.Automation.PropertyCondition($AE::ControlTypeProperty,
          [System.Windows.Automation.ControlType]::Window))).Count) { Type-Keys "{ENTER}" }
} { $m = Get-Content -LiteralPath (Join-Path $data "characters\Mag.json") -Encoding UTF8 -Raw | ConvertFrom-Json
  $log = @($m.character.log | Where-Object { $_.command -eq "cast_spell" }); if ($log.Count) { "cast $Spell" } }
Open-Character $Character

Step "status" { Click (T 'layout.status.add') 'Button'
  Start-Sleep 1
  $first = @(Of-Type 'ListItem')
  if (-not $first.Count) { throw "no status to choose" }
  Click-El $first[0]; Click (T 'status_end.start') 'Button' } {
  $all = @((Sheet).statuses); if ($all.Count) { "statuses: $($all.Count) ($($all[0].name))" } }

Step "rest" { Click (T 'panel.rest') 'Button'; Click (T 'tabs_page.rest.short') 'Button'; Type-Keys "{ENTER}"
  $w = @(Of-Type 'Window' | Where-Object { $_.Current.Name -ceq (T 'panel.rest') })[0]   # the page of the rest: close it
  if ($w) { $r = $w.Current.BoundingRectangle; Click-At ([int]($r.X + 80)) ([int]($r.Y + 14)); Type-Keys "{ESC}" } } {
  $log = @((Sheet).log | Where-Object { $_.command -like "*rest*" }); if ($log.Count) { $log[-1].command } }

Step "item" { Click (T 'tab.inventory') 'CheckBox'; Click (T 'tabs_page.inventory.new_item') 'Button'
  Start-Sleep 1
  Click (T 'create.type.thing') 'Button'
  Start-Sleep 1
  Type-Keys $Item
  Click (T 'create.save') 'Button' } {
  $it = @((Sheet).items | Where-Object { $_.name -eq $Item }); if ($it.Count) { "item $Item" } }

Step "attack" { Click (T 'combat.start') 'Button'
  $b = Wait-For ((-join [char[]](0x0411, 0x0435, 0x0437, 0x043E, 0x0440)) + "*") 'Button' -like
  Click-El $b
  Click (T 'combat.end') 'Button' } {
  $log = @((Sheet).log | Where-Object { $_.command -like "*attack*" }); if ($log.Count) { $log[-1].command } }

$toLite = [byte[]](0x11, 0x10, 0x57)                   # Ctrl+Shift+W
Step "Lite" { Press-Keys $toLite; Start-Sleep 2 } {
  $names = (Windows-Of | ForEach-Object { $_.Current.Name }) -join " | "
  if (@(Find-All (T 'lite.menu') 'Button').Count) { "Lite on screen: $names" } }

$script:menu = ""
Step "radial menu" {
  $r = @(Windows-Of)[0].Current.BoundingRectangle      # the menu opens at the cursor
  [void][Hands]::SetCursorPos([int]($r.X + $r.Width / 2), [int]($r.Y + $r.Height / 2))
  Hold 0x70 900 {
    $script:menu = @(All-Elements | Where-Object { $_.Current.ClassName -like "*RadialMenu*" } |
                     ForEach-Object { "$($_.Current.ClassName) $($_.Current.BoundingRectangle)" }) -join " | "
    Picture "radial" } } { if ($script:menu) { $script:menu } }   # released in the middle: the menu closes itself

Step "save" { Press-Keys $toLite; Start-Sleep 2; Menu 'menu.character' 'menu.save' } {
  $s = Sheet; if ($s.name -eq $Character -and @($s.items | Where-Object { $_.name -eq $Item }).Count) {
    "saved: $($s.name), level $($s.level), items $(@($s.items).Count), statuses $(@($s.statuses).Count)" } }

$p.Refresh(); $null = $p.CloseMainWindow()
if (-not $p.WaitForExit(20000)) { Stop-Process -Id $p.Id -Force; "had to stop the program" }
"$n steps, $failed failed"
