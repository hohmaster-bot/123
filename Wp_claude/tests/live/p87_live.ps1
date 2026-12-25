# Package 87A: a combat with F2 held and the real mouse in the BUILT program, on a data folder of its own.
#   python p87_live_setup.py <empty folder>;  . .\p87_live.ps1 -Exe <WipeFinder.exe> -Data <that folder>
# Then the functions below, one after another. Every step prints what the clipboard got. ASCII only.
param([string]$Exe, [string]$Data, [int]$Id = 0)
. (Join-Path $PSScriptRoot "p85_live.ps1") -Id $Id
$script:Wheel = Get-Content -Encoding UTF8 -Raw (Join-Path $Data "wheel.json") | ConvertFrom-Json
$script:At = @(700, 500)

function Start-Live {
  $was = $env:USERPROFILE; $env:USERPROFILE = $Data                # never the owner's folder
  $p = Start-Process $Exe -ArgumentList @("--data", "`"$Data`"") -PassThru
  $env:USERPROFILE = $was
  $script:Pid_ = $p.Id
  $p.Id
}

function Move-To([string]$place) {
  $v = $script:Wheel.$place
  if (-not $v) { throw "no place $place" }
  [void][Hands]::SetCursorPos($script:At[0] + $v[0], $script:At[1] + $v[1])
  Start-Sleep -Milliseconds 120
}

function Press-Mouse {
  if (-not (In-Front)) { throw "another program is in front" }
  [Hands]::mouse_event(2, 0, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 40
  [Hands]::mouse_event(4, 0, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 350
}

function Said { $t = Get-Clipboard -Raw; if ($t) { ($t.Trim() -replace "`r?`n", " | ") } else { "(empty)" } }

# F2 down, then the steps: "cell0.hit" = go there and click; "~cell0.both" = only go there; "!name" = a picture; F2 up
function Hold([string[]]$steps, [string]$picture = "") {
  if (-not (In-Front)) { Front }
  if (-not (In-Front)) { throw "the program is not in front" }
  [void][Hands]::SetCursorPos($script:At[0], $script:At[1]); Start-Sleep -Milliseconds 80
  Set-Clipboard -Value "-"
  [Hands]::keybd_event(0x71, 0x3C, 0, [UIntPtr]::Zero)
  try {
    Start-Sleep -Milliseconds 450
    foreach ($s in $steps) {
      if ($s.StartsWith("!")) { Shot (Join-Path $Data ($s.Substring(1) + ".png")); continue }
      $go = $s.TrimStart("~")
      if ($go.StartsWith("ring")) { Move-To ("cell" + $go.Split(".")[0].Substring(4) + ".both") }
      Move-To $go
      if (-not $s.StartsWith("~")) { Set-Clipboard -Value "-"; Press-Mouse; "  click $s -> $(Said)" }
    }
    Set-Clipboard -Value "-"
  } finally { [Hands]::keybd_event(0x71, 0x3C, 2, [UIntPtr]::Zero) }
  Start-Sleep -Milliseconds 450
  "  F2 up -> $(Said)"
}
