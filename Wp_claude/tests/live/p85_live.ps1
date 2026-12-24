# Package 85: the real mouse on a RUNNING installed program, step by step (dot-source in every call).
#   . .\p85_live.ps1 -Id <process id>        -> the hands of ui_hands.ps1, a picture of the program's windows only
# Start it: Start-Program <WipeFinder.exe> <a test home folder>. ASCII only.
param([int]$Id = 0)
. (Join-Path $PSScriptRoot "ui_hands.ps1") -Id $Id

Add-Type @"
using System; using System.Runtime.InteropServices;
public class Quiet85 { [StructLayout(LayoutKind.Sequential)] public struct L { public uint s; public uint t; }
  [DllImport("user32.dll")] public static extern bool GetLastInputInfo(ref L l);
  public static int Seconds() { var l = new L(); l.s = 8; GetLastInputInfo(ref l); return (Environment.TickCount - (int)l.t) / 1000; } }
"@

function Wait-Quiet([int]$seconds, [int]$minutes) {
  $sw = [Diagnostics.Stopwatch]::StartNew()
  while ([Quiet85]::Seconds() -lt $seconds) {
    if ($sw.Elapsed.TotalMinutes -ge $minutes) { return $false }
    Start-Sleep -Seconds 5
  }
  return $true
}

function Start-Program([string]$exe, [string]$testHome) {
  New-Item -ItemType Directory -Force $testHome | Out-Null
  $was = $env:USERPROFILE; $env:USERPROFILE = $testHome
  $p = Start-Process $exe -PassThru
  $env:USERPROFILE = $was
  $script:Pid_ = $p.Id
  $p.Id
}

# only the windows of the program go into a picture: nothing else of the user's screen
function Shot([string]$path) {
  $box = $null
  foreach ($w in (Windows-Of)) {
    $r = $w.Current.BoundingRectangle
    if ($r.Width -le 0 -or [double]::IsInfinity($r.Width)) { continue }
    $rect = New-Object System.Drawing.Rectangle([int]$r.X, [int]$r.Y, [int]$r.Width, [int]$r.Height)
    $box = if ($box) { [System.Drawing.Rectangle]::Union($box, $rect) } else { $rect }
  }
  if (-not $box) { return }
  $box.Intersect([System.Windows.Forms.Screen]::PrimaryScreen.Bounds)
  $bmp = New-Object System.Drawing.Bitmap($box.Width, $box.Height)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen($box.X, $box.Y, 0, 0, $bmp.Size)
  $bmp.Save($path)
  $g.Dispose(); $bmp.Dispose()
  "picture $path at $($box.X),$($box.Y) $($box.Width)x$($box.Height)"
}
