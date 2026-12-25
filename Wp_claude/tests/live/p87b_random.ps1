# Package 87B B-1.13: random steps with the REAL mouse and keyboard in the BUILT program, on a data folder of its own:
# the wheel of the attacks (press, change of the weapon, let go in the middle), the quick cells (weapons, a potion, the list of
# weapons), the squares of the actions, undo and redo. It stops when another program comes to the front.
#   python p87_live_setup.py <empty folder>;  .\p87b_random.ps1 -Exe <WipeFinder.exe> -Data <that folder> -Minutes 5
# ASCII only.
param([string]$Exe, [string]$Data, [double]$Minutes = 5, [int]$Seed = 1)
. (Join-Path $PSScriptRoot "p87_live.ps1") -Exe $Exe -Data $Data
$id = Start-Live; Start-Sleep 10
. (Join-Path $PSScriptRoot "p87_live.ps1") -Exe $Exe -Data $Data -Id $id
Front; Start-Sleep 1
$r = New-Object Random $Seed
$places = @($script:Wheel.PSObject.Properties.Name)
$count = @{}
$sw = [Diagnostics.Stopwatch]::StartNew()
$why = "time is over"
while ($sw.Elapsed.TotalMinutes -lt $Minutes) {
  if (-not (Get-Process -Id $id -ErrorAction SilentlyContinue)) { $why = "THE PROGRAM IS GONE"; break }
  if (-not (In-Front)) { Front; Start-Sleep -Milliseconds 300; if (-not (In-Front)) { $why = "another program is in front"; break } }
  $n = $r.Next(100)
  $what = if ($n -lt 45) { "wheel" } elseif ($n -lt 70) { "cell" } elseif ($n -lt 80) { "action" } elseif ($n -lt 92) { "undo" } else { "redo" }
  $count[$what] = 1 + $count[$what]
  if ($what -eq "wheel") {
    [void][Hands]::SetCursorPos($script:At[0], $script:At[1])
    [Hands]::keybd_event(0x71, 0x3C, 0, [UIntPtr]::Zero)
    try {
      Start-Sleep -Milliseconds 300
      for ($k = $r.Next(4); $k -gt 0; $k--) {
        if ($r.Next(3) -eq 0) { [Hands]::mouse_event(0x800, 0, 0, 120, [UIntPtr]::Zero); Start-Sleep -Milliseconds 80 }
        $go = $places[$r.Next($places.Count)]
        if ($go.StartsWith("ring")) { Move-To ("cell" + $go.Split(".")[0].Substring(4) + ".both") }
        Move-To $go
        if ($r.Next(4) -gt 0 -and (In-Front)) { Press-Mouse }
      }
    } finally { [Hands]::keybd_event(0x71, 0x3C, 2, [UIntPtr]::Zero) }
  } elseif ($what -eq "cell") {
    Click-At (875 + 43 * $r.Next(5)) 807; Start-Sleep -Milliseconds 150; Type-Keys "{ESC}"
  } elseif ($what -eq "action") {
    Click-At (438 + 44 * $r.Next(3)) 573
  } else {
    $key = if ($what -eq "undo") { 0x5A } else { 0x59 }
    [Hands]::keybd_event(0x11, 0x1D, 0, [UIntPtr]::Zero); [Hands]::keybd_event($key, 0, 0, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds 40
    [Hands]::keybd_event($key, 0, 2, [UIntPtr]::Zero); [Hands]::keybd_event(0x11, 0x1D, 2, [UIntPtr]::Zero)
  }
  Start-Sleep -Milliseconds 120
}
"{0}: {1:n1} minutes, steps: {2}" -f $why, $sw.Elapsed.TotalMinutes, (($count.GetEnumerator() | Sort-Object Name | ForEach-Object { "$($_.Name) $($_.Value)" }) -join ", ")
$p = Get-Process -Id $id -ErrorAction SilentlyContinue
if ($p) { "it answers: $($p.Responding), memory $([int]($p.WorkingSet64 / 1MB)) MB"; Shot (Join-Path $Data "after.png"); [void]$p.CloseMainWindow(); Start-Sleep 4; "closed by itself: $($p.HasExited)" }
Get-ChildItem (Join-Path $Data "log") -ErrorAction SilentlyContinue | ForEach-Object { "$($_.Name) $($_.Length)"; Get-Content $_.FullName -Tail 4 }
