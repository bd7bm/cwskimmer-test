# patch_ini.ps1 — locate CwSkimmer.ini (after a graceful first run), dump a raw copy,
# then best-effort patch: SoftRock 48k, audio device CABLE Output, Telnet 7300 on,
# validation minimal. All keys found are logged so the next iteration can be exact.
param(
  [string]$ResultsDir = "results",
  [string]$AudioDevice = "CABLE Output (VB-Audio Virtual Cable)"
)
$ErrorActionPreference = "Continue"
New-Item -ItemType Directory -Force $ResultsDir | Out-Null
$log = Join-Path $ResultsDir "ini-patch-log.txt"
function L($m) { $m | Tee-Object -FilePath $log -Append }

# 1) find INI candidates
$roots = @("C:\CwSkimmer", "$env:APPDATA\Afreet", "$env:LOCALAPPDATA\Afreet", "$env:LOCALAPPDATA\VirtualStore", "$env:USERPROFILE")
$cands = @()
foreach ($r in $roots) {
  if (Test-Path $r) {
    $cands += Get-ChildItem -Path $r -Recurse -Include "CwSkimmer.ini","Skimmer.ini" -ErrorAction SilentlyContinue
  }
}
L "INI candidates: $($cands.Count)"
$cands | ForEach-Object { L "  $($_.FullName) ($($_.Length) bytes)" }

# also dump registry tree if present
reg export "HKCU\Software\Afreet" (Join-Path $ResultsDir "afreet-reg.reg") /y 2>&1 | Out-String | ForEach-Object { L $_ }

if ($cands.Count -eq 0) { L "NO INI FOUND - cannot patch"; exit 0 }

$iniPath = $cands[0].FullName
Copy-Item $iniPath (Join-Path $ResultsDir "CwSkimmer.ini.raw") -Force
$txt = Get-Content $iniPath -Raw
L "---- raw INI keys ----"
($txt -split "`r?`n") | Where-Object { $_ -match "^\s*\[|^\s*[A-Za-z0-9_]+\s*=" } | ForEach-Object { L $_ }
L "---- end keys ----"

function Set-Key($text, $key, $value) {
  $pat = "(?im)^(\s*$key\s*=\s*).*$"
  if ($text -match $pat) {
    $new = [regex]::Replace($text, $pat, "`${1}$value")
    L "SET $key = $value (replaced)"
    return $new
  } else {
    L "MISS $key (not found, skipped)"
    return $text
  }
}

# Best-effort known/likely key names (Skimmer INI variants). Misses are logged, not fatal.
foreach ($kv in @(
  @("RadioType","SoftRock"), @("Radio","SoftRock"), @("ReceiverType","SoftRock"),
  @("SampleRate","48000"), @("SamplingRate","48000"), @("AudioSampleRate","48000"),
  @("AudioDevice",$AudioDevice), @("InputDevice",$AudioDevice), @("SoundCard",$AudioDevice), @("WaveInDevice",$AudioDevice),
  @("TelnetEnabled","1"), @("TelnetServer","1"), @("EnableTelnet","1"),
  @("TelnetPort","7300"), @("Port","7300"),
  @("Validation","Minimal"), @("CallsignValidation","Minimal"), @("ValidationLevel","0"),
  @("UseBandPlan","0"), @("BandPlan","0")
)) { $txt = Set-Key $txt $kv[0] $kv[1] }

Set-Content -Path $iniPath -Value $txt -Encoding ASCII
Copy-Item $iniPath (Join-Path $ResultsDir "CwSkimmer.ini.patched") -Force
L "patched INI written to $iniPath"
