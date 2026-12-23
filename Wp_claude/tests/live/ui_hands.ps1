# Package 80: real mouse and keyboard on a RUNNING WipeFinder (installed or built), found by Windows UI Automation.
# A click is made only when the point belongs to the program; keys are sent only while it is in front. ASCII only: the
# words of the program come from wp/i18n/ru.json (T <key>).
# Dot-source with the process id:   . .\ui_hands.ps1 -Id 1234
param([int]$Id = 0)
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, System.Windows.Forms, System.Drawing
if (-not ("Hands" -as [type])) {
Add-Type @"
using System; using System.Runtime.InteropServices;
public class Hands {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, int dx, int dy, uint d, UIntPtr e);
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint f, UIntPtr e);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
}
"@
}
$script:Words = Get-Content -Encoding UTF8 -Raw (Join-Path $PSScriptRoot "..\..\..\wp\i18n\ru.json") | ConvertFrom-Json
$script:Pid_ = $Id
$AE = [System.Windows.Automation.AutomationElement]

function T([string]$key) { $script:Words.$key }

function Windows-Of {
    $c = New-Object System.Windows.Automation.PropertyCondition($AE::ProcessIdProperty, $script:Pid_)
    @($AE::RootElement.FindAll([System.Windows.Automation.TreeScope]::Children, $c))
}

function All-Elements {
    foreach ($w in (Windows-Of)) {
        $w
        $w.FindAll([System.Windows.Automation.TreeScope]::Descendants,
                   [System.Windows.Automation.Condition]::TrueCondition)
    }
}

# the elements whose name matches (exact by default), optionally of a control type, visible on the screen
function Find-All([string]$name, [string]$type = "", [switch]$like) {
    All-Elements | Where-Object {
        $n = $_.Current.Name
        $t = $_.Current.ControlType.ProgrammaticName.Replace('ControlType.', '')
        $(if ($like) { $n -like $name } else { $n -ceq $name }) -and ($type -eq "" -or $t -eq $type) -and
        -not $_.Current.IsOffscreen -and $_.Current.BoundingRectangle.Width -gt 0
    }
}

function Wait-For([string]$name, [string]$type = "", [switch]$like, [int]$ms = 8000) {
    $sw = [Diagnostics.Stopwatch]::StartNew()
    while ($sw.ElapsedMilliseconds -lt $ms) {
        $got = @(Find-All $name $type -like:$like)
        if ($got.Count -gt 0) { return $got[0] }
        Start-Sleep -Milliseconds 250
    }
    throw "not found: '$name' $type"
}

function Ours([int]$x, [int]$y) {
    $at = $AE::FromPoint((New-Object System.Windows.Point($x, $y)))
    return $at.Current.ProcessId -eq $script:Pid_
}

function Front {
    foreach ($w in (Windows-Of)) {
        $h = $w.Current.NativeWindowHandle                     # nothing for a window that has just closed
        if ($h) {
            $h = [IntPtr][int]$h
            [Hands]::keybd_event(0x12, 0, 0, [UIntPtr]::Zero)      # Alt lets SetForegroundWindow through
            [void][Hands]::SetForegroundWindow($h)
            [Hands]::keybd_event(0x12, 0, 2, [UIntPtr]::Zero)
            break
        }
    }
    Start-Sleep -Milliseconds 300
}

function Click-At([int]$x, [int]$y) {
    if (-not (Ours $x $y)) { Front }
    if (-not (Ours $x $y)) { throw "the point $x,$y is not of the program" }
    [void][Hands]::SetCursorPos($x, $y)
    Start-Sleep -Milliseconds 80
    [Hands]::mouse_event(2, 0, 0, 0, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds 40
    [Hands]::mouse_event(4, 0, 0, 0, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds 500
}

function Click-El($el) {
    $r = $el.Current.BoundingRectangle
    Click-At ([int]($r.X + $r.Width / 2)) ([int]($r.Y + $r.Height / 2))
}

function Of-Type([string]$type) {
    All-Elements | Where-Object { $_.Current.ControlType.ProgrammaticName -eq "ControlType.$type" -and
        -not $_.Current.IsOffscreen -and $_.Current.BoundingRectangle.Width -gt 0 }
}

# a list of the program (Qt gives it no name, only the chosen text): the one that shows $shown, and the entry to choose
function Choose([string]$shown, [string]$entry) {
    $box = Of-Type 'ComboBox' | Where-Object {
        $v = $null
        $_.TryGetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern, [ref]$v) -and
            $v.Current.Value -ceq $shown } | Select-Object -First 1
    if (-not $box) { throw "no list that shows '$shown'" }
    Click-El $box
    Click $entry 'ListItem'
}

function Click([string]$name, [string]$type = "", [switch]$like) { Click-El (Wait-For $name $type -like:$like) }

function In-Front {
    [uint32]$p = 0
    [void][Hands]::GetWindowThreadProcessId([Hands]::GetForegroundWindow(), [ref]$p)
    return $p -eq $script:Pid_
}

function Type-Keys([string]$keys) {
    if (-not (In-Front)) { Front }
    if (-not (In-Front)) { throw "the program is not in front" }
    [System.Windows.Forms.SendKeys]::SendWait($keys)
    Start-Sleep -Milliseconds 500
}

# keys pressed as keys (virtual codes): a shortcut of the program must work with any keyboard layout
function Press-Keys([byte[]]$codes) {
    if (-not (In-Front)) { Front }
    foreach ($c in $codes) { [Hands]::keybd_event($c, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 40 }
    for ($i = $codes.Count - 1; $i -ge 0; $i--) { [Hands]::keybd_event($codes[$i], 0, 2, [UIntPtr]::Zero) }
    Start-Sleep -Milliseconds 500
}

function Names([string]$type = "") {
    All-Elements | Where-Object { $_.Current.Name -and -not $_.Current.IsOffscreen -and
        ($type -eq "" -or $_.Current.ControlType.ProgrammaticName -eq "ControlType.$type") } |
        ForEach-Object { "{0} '{1}' {2}" -f $_.Current.ControlType.ProgrammaticName.Replace('ControlType.', ''),
            $_.Current.Name, $_.Current.BoundingRectangle }
}

function Shot([string]$path) {
    $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap($b.Width, $b.Height)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen(0, 0, 0, 0, $bmp.Size)
    $bmp.Save($path)
    $g.Dispose(); $bmp.Dispose()
}
