# Package 81 part I: the six shipped wheels and the hover of a side of the AC in the INSTALLED program, through real mouse
# and keyboard.
#   powershell -ExecutionPolicy Bypass -File p81_live.ps1 -Exe <WipeFinder.exe> -Home <a test home folder>
#     -Out <folder for pictures> -Sample <a character with maneuvers, spells and a stance> [-IdleSeconds 120]
# It starts only when nobody has touched the mouse or the keyboard for IdleSeconds (it takes both). ASCII only.
param([string]$Exe, [string]$TestHome, [string]$Out, [string]$Sample, [int]$IdleSeconds = 120, [int]$WaitMinutes = 20)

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
$chars = Join-Path (Split-Path $Exe) "data\characters"
New-Item -ItemType Directory -Force $chars | Out-Null
Copy-Item -LiteralPath $Sample (Join-Path $chars "Rich.json")
$was = $env:USERPROFILE; $env:USERPROFILE = $TestHome
$p = Start-Process $Exe -PassThru
$env:USERPROFILE = $was
. (Join-Path $PSScriptRoot "ui_hands.ps1") -Id $p.Id
$failed = 0

function Said([string]$name, [bool]$ok, [string]$what = "") {
  if (-not $ok) { $script:failed++ }
  "{0} {1} {2}" -f $(if ($ok) { "OK  " } else { "FAIL" }), $name, $what
}

$null = Wait-For "*WipeFinder*" "Window" -like -ms 30000
Start-Sleep 2
if (@(Find-All (T 'hint.understood') 'Button').Count) { Click (T 'hint.understood') 'Button' }
Click (T 'menu.character') 'MenuItem'; Click (T 'menu.open') 'MenuItem'
Start-Sleep 2
Type-Keys "Rich.json{ENTER}"
Start-Sleep 2
$p.Refresh()
Said "open" ($p.MainWindowTitle -like "*1.0*") $p.MainWindowTitle
Shot (Join-Path $Out "main.png")

# ---------------------------------------------------------------- the hover of a side of the AC
$mark = T 'ladder.layer.vulnerable'
$title = @(Find-All (T 'panel.ac_block')) | Select-Object -First 1
$tip = ""
if ($title) {
  $r = $title.Current.BoundingRectangle
  Front
  :probe foreach ($dy in 50, 80, 110, 140, 170, 200) {
    foreach ($dx in 20, 70, 130, 190, 250) {
      $x = [int]($r.X + $dx); $y = [int]($r.Y + $dy)
      if (-not (Ours $x $y)) { continue }
      [void][Hands]::SetCursorPos($x, $y); Start-Sleep -Milliseconds 100
      [void][Hands]::SetCursorPos($x + 2, $y + 1); Start-Sleep -Milliseconds 900
      $got = @(All-Elements | Where-Object { $_.Current.Name -like "*$mark*" }) | Select-Object -First 1
      if ($got) { $tip = $got.Current.Name; Shot (Join-Path $Out "ac_hover.png"); break probe }
    }
  }
}
Said "AC hover" ($tip -ne "") ($tip -replace "`r?`n", " / ")
[void][Hands]::SetCursorPos(5, 5); Start-Sleep -Milliseconds 500

# ---------------------------------------------------------------- the six wheels in Lite, F1 ... F6 held
Press-Keys ([byte[]](0x11, 0x10, 0x57))                 # Ctrl+Shift+W: Lite
Start-Sleep 3
Shot (Join-Path $Out "lite.png")
$screen = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
foreach ($k in 1..6) {
  $vk = [byte](0x6F + $k)
  [void][Hands]::SetCursorPos([int]($screen.Width / 2), [int]($screen.Height / 2))
  [Hands]::keybd_event($vk, 0, 0, [UIntPtr]::Zero)
  try {
    Start-Sleep -Milliseconds 1100
    $menu = @(All-Elements | Where-Object { $_.Current.ClassName -like "*RadialMenu*" })
    Shot (Join-Path $Out "wheel_F$k.png")
  } finally { [Hands]::keybd_event($vk, 0, 2, [UIntPtr]::Zero) }
  Start-Sleep -Milliseconds 800
  Said "wheel F$k" ($menu.Count -gt 0) $(if ($menu.Count) { "$($menu[0].Current.BoundingRectangle)" } else { "no menu" })
}
Press-Keys ([byte[]](0x11, 0x10, 0x57))
Start-Sleep 2
$p.Refresh(); $null = $p.CloseMainWindow()
if (-not $p.WaitForExit(20000)) { Stop-Process -Id $p.Id -Force; "had to stop the program" }
"$failed failed"
