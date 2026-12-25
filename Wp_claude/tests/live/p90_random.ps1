# Package 90: random clicks, wheels F1-F6, keys, undo with the REAL mouse and keyboard in the BUILT program, on a data folder of its own.
#   python p90_live_setup.py <empty folder> <hero>;  .\p90_random.ps1 -Exe <WipeFinder.exe> -Data <that folder> -Minutes 10 -Seed 9101
# Use a COPY of the program where links do not open a browser (p90_live_setup.py --copy). A click is made only on a window of the program; a file window of
# Windows gets only Esc. Halves of the time: the full window, Lite; quarters: the editor mode off, on. -Slow n = a step every n seconds.
# ASCII only.
param([string]$Exe, [string]$Data, [double]$Minutes = 10, [int]$Seed = 1, [double]$Slow = 0, [string]$Size = "")
. (Join-Path $PSScriptRoot "p85_live.ps1")
Add-Type @"
using System; using System.Runtime.InteropServices; using System.Text;
public class Win90 {
  [DllImport("user32.dll")] public static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, IntPtr l, uint f, uint ms, out IntPtr r);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int n);
  [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr h, int x, int y, int w, int t, bool r);
  [DllImport("user32.dll")] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern IntPtr WindowFromPoint(P p);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
  [StructLayout(LayoutKind.Sequential)] public struct R { public int L, T, Rr, B; }
  [StructLayout(LayoutKind.Sequential)] public struct P { public int X, Y; }
  public static uint Pid(int x, int y) { var p = new P(); p.X = x; p.Y = y; uint id; GetWindowThreadProcessId(WindowFromPoint(p), out id); return id; }
  public static string Cls(IntPtr h) { var s = new StringBuilder(64); GetClassName(h, s, 64); return s.ToString(); }
}
"@ -ErrorAction SilentlyContinue
if (-not ("Win90" -as [type])) { throw "no Win90" }

function Start-Copy {
  $was = $env:USERPROFILE; $env:USERPROFILE = $Data                # never the owner's folder
  $p = Start-Process $Exe -ArgumentList @("--data", "`"$Data`"") -PassThru
  $env:USERPROFILE = $was
  $script:Pid_ = $p.Id
  for ($i = 0; $i -lt 60 -and @(Windows-Of).Count -eq 0; $i++) { Start-Sleep -Milliseconds 500 }
  Start-Sleep 2
  if ($Size) {                                                    # "1024x768": the pixels of the window; QT_SCALE_FACTOR comes from the caller
    $p.Refresh(); $wh = $Size.Split("x"); [void][Win90]::ShowWindow($p.MainWindowHandle, 9); [void][Win90]::MoveWindow($p.MainWindowHandle, 0, 0, [int]$wh[0], [int]$wh[1], $true); Start-Sleep 1
    $q = New-Object Win90+R; [void][Win90]::GetWindowRect($p.MainWindowHandle, [ref]$q); Write-Host "asked $Size, scale $env:QT_SCALE_FACTOR, got $($q.Rr - $q.L)x$($q.B - $q.T)"
  }
  $p
}
function Alive { -not $script:P.HasExited }
function Answer-Ms {                                              # how long the window needs to answer
  $h = $script:P.MainWindowHandle; if ($h -eq 0) { $script:P.Refresh(); return 0 }
  $sw = [Diagnostics.Stopwatch]::StartNew(); $r = [IntPtr]::Zero
  [void][Win90]::SendMessageTimeout($h, 0, [IntPtr]::Zero, [IntPtr]::Zero, 0, 60000, [ref]$r)
  $sw.ElapsedMilliseconds
}
function Mouse([uint32]$down, [uint32]$up) { [Hands]::mouse_event($down, 0, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 30; [Hands]::mouse_event($up, 0, 0, 0, [UIntPtr]::Zero) }
function Key([byte]$c, [int]$ms = 30) { [Hands]::keybd_event($c, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds $ms; [Hands]::keybd_event($c, 0, 2, [UIntPtr]::Zero) }
function Ctrl([byte]$c) { [Hands]::keybd_event(0x11, 0, 0, [UIntPtr]::Zero); Key $c; [Hands]::keybd_event(0x11, 0, 2, [UIntPtr]::Zero) }
function Menu([string]$top, [string]$item) { try { Key 0x1B; Front; Click (T $top) "MenuItem"; Click (T $item) "MenuItem"; Start-Sleep 1; $true } catch { Key 0x1B; $false } }

$script:P = Start-Copy
$script:Pid_ = $script:P.Id
$r = New-Object Random $Seed
$no = @((T "menu.exit"), (T "lite.act.exit"), (T "menu.program_folder"), (T "lite.act.through"))
$count = @{}; $restarts = 0; $closed = 0; $gone = 0; $slowest = 0; $hangs = @(); $trail = New-Object System.Collections.Queue; $why = "time is over"; $miss = 0
$sw = [Diagnostics.Stopwatch]::StartNew(); $script:P.Refresh(); $mem0 = [int]($script:P.WorkingSet64 / 1MB); $phase = 0; $memory = @("0:$mem0")
while ($sw.Elapsed.TotalMinutes -lt $Minutes) {
  if (-not (Alive)) {
    $code = $script:P.ExitCode
    if ($code -eq 0) { $closed++ } else { $gone++; "THE PROGRAM IS GONE, code $code after $([int]$sw.Elapsed.TotalSeconds) s; before: $($trail -join '; ')" }
    $script:P = Start-Copy; $script:Pid_ = $script:P.Id; continue
  }
  $now = [int][Math]::Floor($sw.Elapsed.TotalMinutes / $Minutes * 4)
  if ($now -ne $phase) {
    $phase = $now
    $did = if ($phase -eq 2) { Menu "menu.view" "menu.lite" } else { Menu "menu.view" "menu.editor" }
    "quarter $phase at $([int]$sw.Elapsed.TotalSeconds) s: $did"
  }
  $m = [int][Math]::Floor($sw.Elapsed.TotalMinutes / 10); if ($m -ge $memory.Count) { $script:P.Refresh(); $memory += "$($m * 10):$([int]($script:P.WorkingSet64 / 1MB))" }
  $h = [Hands]::GetForegroundWindow(); [uint32]$who = 0; [void][Hands]::GetWindowThreadProcessId($h, [ref]$who)
  if ($who -ne $script:Pid_) { Front; $miss++; if ($miss -gt 20) { $miss = 0; $restarts++; [void]$script:P.CloseMainWindow(); Start-Sleep 3; if (Alive) { $script:P.Kill(); Start-Sleep 1 }; $script:P = Start-Copy; $script:Pid_ = $script:P.Id }; continue }
  if ([Win90]::Cls($h) -eq "#32770") { Key 0x1B; $count["file window"]++; Start-Sleep -Milliseconds 200; continue }      # a window of Windows
  $n = $r.Next(100)
  $what = if ($n -lt 70) { "click" } elseif ($n -lt 75) { "right" } elseif ($n -lt 79) { "scroll" } elseif ($n -lt 87) { "wheel" } elseif ($n -lt 91) { "type" } elseif ($n -lt 95) { "undo" } elseif ($n -lt 97) { "undo50" } else { "esc" }
  $q = New-Object Win90+R; [void][Win90]::GetWindowRect($h, [ref]$q)
  $x = $r.Next($q.L + 4, [Math]::Max($q.L + 5, $q.Rr - 4)); $y = $r.Next($q.T + 32, [Math]::Max($q.T + 33, $q.B - 4))
  $name = ""
  if ($what -in "click", "right", "scroll") {
    if ([Win90]::Pid($x, $y) -ne $script:Pid_) { $miss++; if ($miss -gt 60) { $miss = 0; Front; Key 0x1B }; continue }
    try { $name = $AE::FromPoint((New-Object System.Windows.Point($x, $y))).Current.Name } catch { $name = "?" }
    if ($name -and ($no | Where-Object { $_ -and $name.StartsWith($_) })) { Key 0x1B; continue }
    $miss = 0; [void][Hands]::SetCursorPos($x, $y); Start-Sleep -Milliseconds 40
  }
  $count[$what] = 1 + $count[$what]
  $trail.Enqueue("$what $x,$y '$(($name + '').Split([char]10)[0])'"); if ($trail.Count -gt 5) { [void]$trail.Dequeue() }
  switch ($what) {
    "click"  { Mouse 2 4; if ($r.Next(8) -eq 0) { Mouse 2 4 } }
    "right"  { Mouse 8 16 }
    "scroll" { [Hands]::mouse_event(0x800, 0, 0, $(if ($r.Next(2)) { [uint32]120 } else { [uint32]4294967176 }), [UIntPtr]::Zero) }
    "wheel"  {                                                  # F1-F6 held: the wheel of the mouse, a click or none, let go
      $k = [byte](0x70 + $r.Next(6)); [void][Hands]::SetCursorPos(700, 500); [Hands]::keybd_event($k, 0, 0, [UIntPtr]::Zero)
      try { Start-Sleep -Milliseconds (60 + 60 * $r.Next(7))
        for ($i = $r.Next(4); $i -gt 0; $i--) {
          if ($r.Next(2)) { [Hands]::mouse_event(0x800, 0, 0, 120, [UIntPtr]::Zero) }
          $a = $r.NextDouble() * 6.283; $d = 40 + $r.Next(260); $px = [int](700 + $d * [Math]::Cos($a)); $py = [int](500 + $d * [Math]::Sin($a))
          [void][Hands]::SetCursorPos($px, $py); Start-Sleep -Milliseconds 60
          if ($r.Next(2) -and [Win90]::Pid($px, $py) -eq $script:Pid_) { Mouse 2 4 } }
      } finally { [Hands]::keybd_event($k, 0, 2, [UIntPtr]::Zero) } }
    "type"   { foreach ($c in "$($r.Next(0, 40))".ToCharArray()) { Key ([byte][char]$c) }; if ($r.Next(2)) { Key 0x0D } else { Key 0x09 } }
    "undo"   { if ($r.Next(3)) { Ctrl 0x5A } else { Ctrl 0x59 } }
    "undo50" { for ($i = 0; $i -lt 50; $i++) { Ctrl 0x5A }; for ($i = 0; $i -lt 50; $i++) { Ctrl 0x59 } }
    "esc"    { Key 0x1B }
  }
  $ms = Answer-Ms; if ($what -ne "undo50") { if ($ms -gt $slowest) { $slowest = $ms }; if ($ms -gt 3000) { $hangs += "$ms ms after $($trail.ToArray()[-1])" } }
  Start-Sleep -Milliseconds $(if ($Slow) { [int]($Slow * 1000) } else { 60 })
}
$all = 0; $count.Values | ForEach-Object { $all += $_ }
"{0}: seed {1}, {2:n1} minutes, {3} steps: {4}" -f $why, $Seed, $sw.Elapsed.TotalMinutes, $all, (($count.GetEnumerator() | Sort-Object Name | ForEach-Object { "$($_.Name) $($_.Value)" }) -join ", ")
"gone $gone, closed by a click $closed, started anew $restarts; slowest answer $slowest ms; longer than 3 s: $($hangs.Count) $($hangs -join ' | ')"
if (Alive) { $script:P.Refresh(); "memory (minute:MB) $($memory -join ' ') end:$([int]($script:P.WorkingSet64 / 1MB))"; Shot (Join-Path $Data "after.png")
  for ($i = 0; $i -lt 6 -and (Alive); $i++) { Front; Key 0x1B; [void]$script:P.CloseMainWindow(); Start-Sleep 2; if (Alive) { Key 0x1B } }
  if (Alive) { "did not close by itself in 12 s (an open window asks); stopped"; $script:P.Kill() } }
Get-ChildItem (Join-Path $Data "log") -ErrorAction SilentlyContinue | ForEach-Object {
  $bad = @(Select-String -Path $_.FullName -Pattern "Traceback|Error:|Exception|Fatal" -Encoding UTF8)
  "$($_.Name) $($_.Length) bytes, lines with an error: $($bad.Count)"; $bad | Select-Object -First 6 | ForEach-Object { "   " + $_.LineNumber + ": " + $_.Line } }
