# Package 90: broken files, only COPIES in a temporary folder. The built program has to open, to say what is wrong, and the file must not be lost.
#   .\p90_bad_files.ps1 -Exe <WipeFinder.exe> -Base <a folder of p90_live_setup.py> -Work <an empty folder>
# ASCII only.
param([string]$Exe, [string]$Base, [string]$Work, [string]$Only = "")
. (Join-Path $PSScriptRoot "p85_live.ps1")
$hero = "witch.json"
function Bytes([string]$f) { ,[IO.File]::ReadAllBytes($f) }
function Json([string]$f, [scriptblock]$do) { $t = [IO.File]::ReadAllText($f); [IO.File]::WriteAllText($f, (& $do $t), (New-Object Text.UTF8Encoding $false)) }
$cases = [ordered]@{
  "hero: empty file"          = { param($d) [IO.File]::WriteAllBytes("$d\characters\$hero", @()) }
  "hero: cut in the middle"   = { param($d) $b = Bytes "$d\characters\$hero"; [IO.File]::WriteAllBytes("$d\characters\$hero", $b[0..([int]($b.Length / 2))]) }
  "hero: an unknown field"    = { param($d) Json "$d\characters\$hero" { param($t) $i = $t.IndexOf("{"); $t.Substring(0, $i + 1) + '"field_of_tomorrow": {"a": [1, 2]},' + $t.Substring($i + 1) } }
  "hero: not json"            = { param($d) [IO.File]::WriteAllText("$d\characters\$hero", "hello, this is not a character") }
  "hero: a list, not a dict"  = { param($d) [IO.File]::WriteAllText("$d\characters\$hero", "[1, 2, 3]") }
  "settings: empty files"     = { param($d) Get-ChildItem "$d\settings" -Recurse -File | ForEach-Object { [IO.File]::WriteAllBytes($_.FullName, @()) } }
  "settings: cut"             = { param($d) Get-ChildItem "$d\settings" -Recurse -File | ForEach-Object { $b = Bytes $_.FullName; if ($b.Length -gt 4) { [IO.File]::WriteAllBytes($_.FullName, $b[0..([int]($b.Length / 2))]) } } }
  "settings: an unknown field" = { param($d) Get-ChildItem "$d\settings" -Recurse -File -Filter *.json | ForEach-Object { Json $_.FullName { param($t) $i = $t.IndexOf("{"); if ($i -lt 0) { $t } else { $t.Substring(0, $i + 1) + '"field_of_tomorrow": 7' + $(if ($t.Substring($i + 1).Trim().StartsWith("}")) { "" } else { "," }) + $t.Substring($i + 1) } } } }
}
Get-ChildItem (Join-Path $PSScriptRoot "..\samples_settings") | ForEach-Object {
  $old = $_.FullName
  $cases["settings of $($_.Name)"] = { param($d) if (Test-Path $old -PathType Container) { Copy-Item "$old\*" "$d\settings" -Recurse -Force } else { Copy-Item $old "$d\settings\app_settings.json" -Force } }.GetNewClosure()
}
foreach ($c in $cases.Keys) {
  if ($Only -and $c -notlike $Only) { continue }
  $d = Join-Path $Work ($c -replace "[^a-z0-9]+", "_"); New-Item -ItemType Directory -Force $d | Out-Null
  foreach ($part in "characters", "settings") { if (Test-Path "$d\$part") { throw "the work folder is not empty: $d" }; Copy-Item "$Base\$part" $d -Recurse }
  & $cases[$c] $d
  $f = "$d\characters\$hero"; $hash = (Get-FileHash $f).Hash
  $was = $env:USERPROFILE; $env:USERPROFILE = $d
  $p = Start-Process $Exe -ArgumentList @("--data", "`"$d`"") -PassThru; $env:USERPROFILE = $was
  $script:Pid_ = $p.Id
  for ($i = 0; $i -lt 80 -and @(Windows-Of).Count -eq 0 -and -not $p.HasExited; $i++) { Start-Sleep -Milliseconds 500 }
  Start-Sleep 5
  if ($p.HasExited) { "$c -> THE PROGRAM IS GONE, code $($p.ExitCode)"; continue }
  $said = @(Windows-Of | ForEach-Object { $_.Current.Name }) -join " / "
  $text = @(Of-Type "Text" | ForEach-Object { $_.Current.Name } | Where-Object { $_.Length -gt 25 } | Select-Object -First 3) -join " | "
  [void](Shot "$d\seen.png")
  for ($i = 0; $i -lt 5 -and -not $p.HasExited; $i++) { try { Type-Keys "{ESC}" } catch {}; [void]$p.CloseMainWindow(); Start-Sleep 2 }
  if (-not $p.HasExited) { $p.Kill(); Start-Sleep 1; $said += " (stopped by force)" }
  $same = (Test-Path $f) -and (Get-FileHash $f).Hash -eq $hash
  $kept = @(Get-ChildItem $d -Recurse -File | Where-Object { $_.FullName -ne $f -and (Get-FileHash $_.FullName).Hash -eq $hash } | ForEach-Object { $_.FullName.Substring($d.Length + 1) })
  "$c -> open: $said; words: $text; the file: $(if ($same) { 'untouched' } else { 'written anew, the old one kept at: ' + ($kept -join ', ') })"
}
