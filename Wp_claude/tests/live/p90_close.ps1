# Package 90, point 3: the BUILT program is closed at a bad moment: with a window open, in the middle of quick presses, with a wheel held, killed
# in the middle of presses. After each time it has to open again with the same hero. -Data = a folder of p90_live_setup.py. ASCII only.
param([string]$Exe, [string]$Data, [int]$Seed = 1, [int]$Times = 4)
. (Join-Path $PSScriptRoot "p85_live.ps1")
function Open-It {
  $was = $env:USERPROFILE; $env:USERPROFILE = $Data
  $p = Start-Process $Exe -ArgumentList @("--data", "`"$Data`"") -PassThru; $env:USERPROFILE = $was
  $script:Pid_ = $p.Id
  for ($i = 0; $i -lt 60 -and @(Windows-Of).Count -eq 0 -and -not $p.HasExited; $i++) { Start-Sleep -Milliseconds 500 }
  Start-Sleep 2; $p.Refresh(); $p
}
function K([byte]$k, [byte]$with = 0) { if ($with) { [Hands]::keybd_event($with, 0, 0, [UIntPtr]::Zero) }; [Hands]::keybd_event($k, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 20; [Hands]::keybd_event($k, 0, 2, [UIntPtr]::Zero); if ($with) { [Hands]::keybd_event($with, 0, 2, [UIntPtr]::Zero) } }
$ways = [ordered]@{
  "a window is open"          = { param($p) K 0x53 0x11; try { Click "+ *" "Button" } catch {}; [Hands]::keybd_event(0x70, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 300; [Hands]::keybd_event(0x70, 0, 2, [UIntPtr]::Zero); [void]$p.CloseMainWindow() }
  "a wheel is held"           = { param($p) [Hands]::keybd_event(0x71, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 250; [void]$p.CloseMainWindow(); Start-Sleep -Milliseconds 300; [Hands]::keybd_event(0x71, 0, 2, [UIntPtr]::Zero) }
  "quick undo and saving"     = { param($p) for ($i = 0; $i -lt 25; $i++) { K 0x5A 0x11; K 0x53 0x11 }; [void]$p.CloseMainWindow() }
  "killed while it saves"     = { param($p) for ($i = 0; $i -lt 12; $i++) { K 0x53 0x11; K 0x59 0x11 }; $p.Kill() }
}
$r = New-Object Random $Seed
foreach ($w in $ways.Keys) {
  for ($n = 1; $n -le $Times; $n++) {
    $p = Open-It
    if ($p.HasExited) { "$w, $n -> DID NOT OPEN, code $($p.ExitCode)"; continue }
    $title = $p.MainWindowTitle; Front; Start-Sleep -Milliseconds (100 + $r.Next(700))
    & $ways[$w] $p
    for ($i = 0; $i -lt 20 -and -not $p.HasExited; $i++) { Start-Sleep -Milliseconds 500; if ($i -eq 8 -or $i -eq 14) { K 0x1B; [void]$p.CloseMainWindow() } }
    $how = if ($p.HasExited) { "closed, code $($p.ExitCode)" } else { $p.Kill(); "DID NOT CLOSE in 10 s" }
    "$w, $n -> opened as '$title'; $how"
  }
}
$p = Open-It; "in the end it opens: $(-not $p.HasExited), '$($p.MainWindowTitle)'"; [void]$p.CloseMainWindow(); Start-Sleep 3; if (-not $p.HasExited) { $p.Kill() }
$log = Get-ChildItem "$Data\log" -Filter *.log | Select-String -Pattern "Traceback|Error:|Exception" ; "errors in the log: $(@($log).Count)"
