# t_game.ps1 -Name x -Km "0.1 0.5 1.2r" [-Hour 15.5] [-Start id] : photo test in the game.  Starts AC with the installed track, photographs the places with the free camera (r = looking back), closes it, restores all settings -> game/NAME/*.jpg.  Does nothing while the game runs or somebody used the computer in the last 3 minutes
param([string]$Name,[string]$Km,[double]$IdleMin=3,[int]$Max=300,[double]$Hour=12.5,[string]$Track='',[string]$Start='')
$road=Get-Content "$(Split-Path $PSScriptRoot)\road.json" -Raw -Encoding UTF8 | ConvertFrom-Json; if (!$Track) { $Track=$road.track }; if (!$Start) { $Start=$road.starts[0].id }
$r=Split-Path $PSScriptRoot; $g=((Get-Content "$r\local.json" -Raw | ConvertFrom-Json).ac -replace '/','\'); $a="$g\apps\lua\ShotRun"; $c=Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Assetto Corsa\cfg'
Add-Type 'using System;using System.Runtime.InteropServices;public class Idle{[StructLayout(LayoutKind.Sequential)]struct L{public uint s;public uint t;}[DllImport("user32.dll")]static extern bool GetLastInputInfo(ref L l);public static double Sec(){L l=new L();l.s=8;GetLastInputInfo(ref l);return unchecked((uint)Environment.TickCount-l.t)/1000.0;}}'
if (Get-Process acs -ErrorAction SilentlyContinue) { 'game already running, not mine - not starting'; exit 3 }
if ([Idle]::Sec() -lt $IdleMin*60) { 'computer in use {0:n0} s ago - not starting' -f [Idle]::Sec(); exit 4 }
if (Test-Path $a) { 'camera folder already there - stopping'; exit 5 }
$bk="$r\game\settings_backup"; New-Item -ItemType Directory -Force $bk,"$r\game\$Name" | Out-Null
$keep=@{}; foreach ($f in 'race.ini','acos.ini','video.ini') { if (Test-Path "$c\$f") { $keep[$f]=[IO.File]::ReadAllBytes("$c\$f"); [IO.File]::WriteAllBytes("$bk\$f",$keep[$f]) } }
$p=$null
try {
  Copy-Item "$r\shotapp\ShotRun" $a -Recurse; New-Item -ItemType Directory -Force "$a\out" | Out-Null; '1' | Out-File "$a\jump.txt" -Encoding ascii
  & python -W ignore "$PSScriptRoot\t_places.py" "$a\tele.csv" $Km.Split(' '); if ($LASTEXITCODE) { throw 'no places' }
  $t=[IO.File]::ReadAllText("$c\race.ini"); if ($t -match '(?ms)^\[REMOTE\]\s*\r?\nACTIVE=1') { throw 'race settings are for an online server - not starting' }
  $ang=[math]::Round(($Hour-13)*16,2).ToString([Globalization.CultureInfo]::InvariantCulture)
  $t=[regex]::Replace($t,'(?m)^SUN_ANGLE=[^\r\n]*',"SUN_ANGLE=$ang"); $t=[regex]::Replace($t,'(?m)^(TRACK|MODEL_TRACK)=[^\r\n]*',"`$1=$Track"); $t=[regex]::Replace($t,'(?m)^(CONFIG_TRACK)=[^\r\n]*',"`$1=$Start"); [IO.File]::WriteAllText("$c\race.ini",$t)
  $t0=Get-Date; $p=Start-Process "$g\acs.exe" -WorkingDirectory $g -PassThru; while (-not $p.HasExited -and ((Get-Date)-$t0).TotalSeconds -lt $Max) { Start-Sleep 1 }
  if ($p.HasExited) { 'closed by itself after {0:n0} s' -f ((Get-Date)-$t0).TotalSeconds } else { 'over time, closing the one I started' }
  if (Test-Path "$a\log.txt") { (Get-Content "$a\log.txt") | Select-Object -Last 3 }; Copy-Item "$a\out\*" "$r\game\$Name\" -Force
} finally {
  if ($p -and -not $p.HasExited) { Stop-Process -Id $p.Id -Force -Confirm:$false; Start-Sleep 2 }
  foreach ($f in $keep.Keys) { [IO.File]::WriteAllBytes("$c\$f",$keep[$f]) }
  if (Test-Path $a) { Remove-Item $a -Recurse -Force -Confirm:$false }
  "photos $((Get-ChildItem "$r\game\$Name" -Filter *.jpg -ErrorAction SilentlyContinue).Count); settings restored, camera script removed: $(-not (Test-Path $a))"
}
