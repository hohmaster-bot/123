# Package 81 part I: one start of the INSTALLED program. With -New a character of that name is made through the menu
# (real mouse and keys); without it nothing is pressed: the title of the window says who is open. Then it is closed.
#   powershell -ExecutionPolicy Bypass -File p81_character.ps1 -Exe <WipeFinder.exe> -Home <a test home folder>
#     -Name <name> [-New] [-IdleSeconds 120]
param([string]$Exe, [string]$TestHome, [string]$Name, [switch]$New, [int]$IdleSeconds = 120, [int]$WaitMinutes = 20)

Add-Type @"
using System; using System.Runtime.InteropServices;
public class Quiet { [StructLayout(LayoutKind.Sequential)] public struct L { public uint s; public uint t; }
  [DllImport("user32.dll")] public static extern bool GetLastInputInfo(ref L l);
  public static int Seconds() { var l = new L(); l.s = 8; GetLastInputInfo(ref l); return (Environment.TickCount - (int)l.t) / 1000; } }
"@
if ($New) {
  $wait = [Diagnostics.Stopwatch]::StartNew()
  while ([Quiet]::Seconds() -lt $IdleSeconds) {
    if ($wait.Elapsed.TotalMinutes -ge $WaitMinutes) { "NOT RUN: the computer was in use for $WaitMinutes minutes"; exit 2 }
    Start-Sleep -Seconds 10
  }
}
New-Item -ItemType Directory -Force $TestHome | Out-Null
$was = $env:USERPROFILE; $env:USERPROFILE = $TestHome
$p = Start-Process $Exe -PassThru
$env:USERPROFILE = $was
. (Join-Path $PSScriptRoot "ui_hands.ps1") -Id $p.Id
$file = Join-Path (Split-Path $Exe) "data\characters\$Name.json"
$null = Wait-For "*WipeFinder*" "Window" -like -ms 30000
Start-Sleep 2
if ($New) {
  if (@(Find-All (T 'hint.understood') 'Button').Count) { Click (T 'hint.understood') 'Button' }
  Click (T 'menu.character') 'MenuItem'; Click (T 'menu.new_character') 'MenuItem'
  Type-Keys "$Name{ENTER}"
  Start-Sleep 2
  Click (T 'menu.character') 'MenuItem'; Click (T 'menu.save') 'MenuItem'
  Start-Sleep 2
}
$p.Refresh()
"title: $($p.MainWindowTitle)"
"file: $(Test-Path -LiteralPath $file)"
$null = $p.CloseMainWindow()
if (-not $p.WaitForExit(20000)) { Stop-Process -Id $p.Id -Force; "had to stop the program" }
