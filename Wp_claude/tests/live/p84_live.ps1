# Package 84 part C: packages 81-84 in the INSTALLED program through real mouse and keyboard: the six wheels, the hover of
# a side of the AC, a special attack, the strip of stamps, the combat log (a line cancelled in the middle, zero
# initiative), Ctrl+Z, the end of a mission and the creation window up to the last button.
#   powershell -ExecutionPolicy Bypass -File p84_live.ps1 -Exe <WipeFinder.exe> -Home <a test home folder>
#     -Out <folder for pictures> -Sample <a character with an organisation and a special attack "Live Strike">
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
}

function Said([string]$name, [bool]$ok, [string]$what = "") {
  if (-not $ok) { $script:failed++ }
  "{0} {1} {2}" -f $(if ($ok) { "OK  " } else { "FAIL" }), $name, $what
}
# one step of the story: an error in it is one FAIL and the next step still runs
function Step([string]$name, [scriptblock]$body) {
  try { & $body } catch {
    Said $name $false $_.Exception.Message
    Shot (Join-Path $Out "fail_$name.png")
    Press-Keys ([byte[]](0x1B))                             # a window of this step must not stay over the next one
  }
}
function Count-Like([string]$pattern, [string]$type = "") { @(Find-All $pattern $type -like).Count }

try {
  $null = Wait-For "*WipeFinder*" "Window" -like -ms 30000
  Start-Sleep 2
  if (@(Find-All (T 'hint.understood') 'Button').Count) { Click (T 'hint.understood') 'Button' }

  Step "open" {
    Click (T 'menu.character') 'MenuItem'; Click (T 'menu.open') 'MenuItem'
    Start-Sleep 2
    Type-Keys "Rich.json{ENTER}"
    Start-Sleep 2
    $p.Refresh()
    Said "open" ($p.MainWindowTitle -like "*1.0*") $p.MainWindowTitle
    Press-Keys ([byte[]](0x5B, 0x26))                      # Win+Up: the wide layout
    Start-Sleep 1
    Shot (Join-Path $Out "main.png")
  }

  Step "strip" {
    Click (T 'tab.doll')
    Start-Sleep 1
    $n = Count-Like "*$((Get-Content -Encoding UTF8 -Raw (Join-Path $PSScriptRoot '..\..\..\wp\catalog\data\organizations.json') | ConvertFrom-Json).entries[1].name)*"
    Said "strip of stamps" ($n -gt 0) "$n signs"
    Shot (Join-Path $Out "strip.png")
  }

  Step "ac_hover" {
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
  }

  Step "special" {
    Click (T 'combat.start') 'Button'
    Start-Sleep 1
    if (@(Find-All (T 'hint.understood') 'Button').Count) { Click (T 'hint.understood') 'Button' }
    # with little room the attacks are folded into a menu: the special attack is then a line of that menu
    $folded = (T 'layout.act.attacks').Replace('{n}', '*').Split(')')[0] + ')*'
    foreach ($press in 1, 2) {
      if (Count-Like "*Live Strike*" 'Button') { Click "*Live Strike*" 'Button' -like; continue }
      if (-not (Count-Like $folded 'Button')) { throw "neither the button nor the fold of the attacks" }
      Click $folded 'Button' -like
      if ($press -eq 1) { Shot (Join-Path $Out "attacks.png") }
      Click "*Live Strike*" 'MenuItem' -like
    }
    Said "special attack pressed" $true
    Shot (Join-Path $Out "special.png")
  }

  Step "log" {
    Click (T 'fight.button') 'Button'
    Start-Sleep 1
    Shot (Join-Path $Out "log_open.png")
    # the text of a row of the log ends its name with ";" (the line "copied" of the main window does not)
    $rows = @(Find-All "*Live Strike;*" -like | Sort-Object { $_.Current.BoundingRectangle.Y })
    if (-not $rows.Count) { throw "no row of the log" }
    Click-El $rows[$rows.Count - 1]                       # the lowest: the older of the two presses
    Shot (Join-Path $Out "log_row.png")
    Click (T 'fight.cancel') 'Button'
    Start-Sleep 1
    $struck = (Count-Like "*$(T 'fight.cancelled')*") + (Count-Like "*$(T 'fight.put_back')*")
    Said "cancel a line in the middle" ($struck -gt 0) "$($rows.Count) rows"
    Shot (Join-Path $Out "log_cancel.png")
    Press-Keys ([byte[]](0x1B))
  }

  Step "zero" {
    Click (T 'combat.zero') 'Button'
    Shot (Join-Path $Out "zero.png")
    Press-Keys ([byte[]](0x11, 0x5A))                       # Ctrl+Z
    Shot (Join-Path $Out "ctrl_z.png")
    Said "zero initiative and Ctrl+Z" $true "see zero.png, ctrl_z.png"
    Click (T 'combat.end') 'Button'
  }

  Step "mission" {
    Click (T 'layout.act.rare') 'Button'
    Click (T 'combat.mission') 'MenuItem'
    Start-Sleep 1
    $n = @(Find-All (T 'mission.close') 'Button').Count
    Said "end of mission window" ($n -gt 0)
    Shot (Join-Path $Out "mission.png")
    Click (T 'mission.close') 'Button'
  }

  Step "wheels" {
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
  }

  Step "creation" {
    Click (T 'menu.character') 'MenuItem'; Click (T 'menu.new_character') 'MenuItem'
    Start-Sleep 3
    if (@(Find-All (T 'shell.unsaved_discard') 'Button').Count) { Click (T 'shell.unsaved_discard') 'Button'; Start-Sleep 2 }
    $name = Of-Type 'Edit' | Where-Object { $_.Current.BoundingRectangle.Width -gt 300 } | Select-Object -First 1
    Click-El $name
    Type-Keys "Live84"
    Shot (Join-Path $Out "creation_first.png")
    Click (T 'creation.create') 'Button'
    Start-Sleep 2
    Shot (Join-Path $Out "creation_ask.png")
    if (@(Find-All (T 'creation.return') 'Button').Count) { Click (T 'creation.create') 'Button'; Start-Sleep 2 }
    $n = @(Find-All (T 'creation.create') 'Button').Count
    Said "creation to the last button" ($n -eq 0)
    Shot (Join-Path $Out "creation_done.png")
  }
}
finally {
  $p.Refresh(); if (-not $p.HasExited) { $null = $p.CloseMainWindow() }
  if (-not $p.WaitForExit(15000)) { Stop-Process -Id $p.Id -Force; "had to stop the program" }
}
"$failed failed"
