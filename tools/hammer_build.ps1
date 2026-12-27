#requires -Version 5.1
[CmdletBinding()]
param(
    [string]$GameRoot,
    [string[]]$NavFile,
    [switch]$DryRun
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$maps = 'xd_signal', 'xd_signal2', 'xd_signal3', 'xd_signal4'
$addon = Join-Path $project 'build\addon'
$output = Join-Path $project 'dist\xd_signal_hammer.vpk'
$navs = @{}
foreach ($file in $NavFile) {
    $key = [IO.Path]::GetFileNameWithoutExtension($file)
    if ($key -notin $maps -or [IO.Path]::GetExtension($file) -ne '.nav') {
        throw "Use the chapter names xd_signal.nav through xd_signal4.nav for NAV overrides: $file"
    }
    if ($navs.ContainsKey($key)) { throw "Multiple NAV overrides for $key" }
    $navs[$key] = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($file)
}

function Get-XdSteamRoots {
    $locations = @(
        (Get-ItemPropertyValue -LiteralPath 'HKCU:\Software\Valve\Steam' -Name SteamPath -ErrorAction SilentlyContinue)
        (Get-ItemPropertyValue -LiteralPath 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam' -Name InstallPath -ErrorAction SilentlyContinue)
        (Join-Path ${env:ProgramFiles(x86)} 'Steam')
    ) | Where-Object { $_ } | Select-Object -Unique
    foreach ($folder in $locations) {
        $folder
        $vdf = Join-Path $folder 'steamapps\libraryfolders.vdf'
        if (Test-Path -LiteralPath $vdf -PathType Leaf) {
            foreach ($line in Get-Content -LiteralPath $vdf -Encoding UTF8) {
                if ($line -match '^\s*"(?:path|\d+)"\s+"([^"]+)"') {
                    $Matches[1].Replace('\\','\')
                }
            }
        }
    }
}

$toolNames = 'vbsp','vvis','vrad','vpk'
if (!$GameRoot) {
    foreach ($library in (Get-XdSteamRoots | Select-Object -Unique)) {
        $possible = Join-Path $library 'steamapps\common\Left 4 Dead 2'
        if (Test-Path -LiteralPath (Join-Path $possible 'left4dead2\gameinfo.txt') -PathType Leaf) {
            $GameRoot = $possible
            if (!($toolNames | Where-Object { !(Test-Path -LiteralPath (Join-Path $possible "bin\$_.exe") -PathType Leaf) })) {
                break
            }
        }
    }
}

$missing = @()
if (!$GameRoot) {
    $missing += 'Steam Left 4 Dead 2 installation (use -GameRoot) and Left 4 Dead 2 Authoring Tools'
} else {
    $GameRoot = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($GameRoot)
    Write-Host "Steam game: $GameRoot"
    $bin = Join-Path $GameRoot 'bin'
    foreach ($name in $toolNames) {
        $exePath = Join-Path $bin "$name.exe"
        if (!(Test-Path -LiteralPath $exePath -PathType Leaf)) { $missing += $exePath }
    }
    $gameInfo = Join-Path $GameRoot 'left4dead2\gameinfo.txt'
    if (!(Test-Path -LiteralPath $gameInfo -PathType Leaf)) { $missing += $gameInfo }
}

$python = Join-Path $project '.venv\Scripts\python.exe'
if (!(Test-Path -LiteralPath $python -PathType Leaf)) {
    $command = Get-Command python.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if (!$command) { $missing += 'Python 3 on PATH' } else { $python = $command.Source }
}
$needed = @((Join-Path $addon 'addoninfo.txt'), (Join-Path $addon 'missions\xd_signal.txt'))
foreach ($name in $maps) {
    $vmf = Join-Path $project "mapsrc\$name.vmf"
    if (!$navs.ContainsKey($name)) { $navs[$name] = Join-Path $addon "maps\$name.nav" }
    $needed += @($vmf, $navs[$name], (Join-Path $addon "maps\$name.bsp"),
                 (Join-Path $addon "scripts\vscripts\relay_$name.nut"))
    Write-Host "Input: $vmf"
    Write-Host "NAV: $($navs[$name])"
}
foreach ($file in $needed) {
    if (!(Test-Path -LiteralPath $file -PathType Leaf)) { $missing += $file }
}
foreach ($pattern in 'materials\xdu\*.vmt','materials\xdu\*.vtf') {
    $filterPath = Join-Path $addon $pattern
    if (!(Test-Path -Path $filterPath -PathType Leaf)) { $missing += $filterPath }
}
if (Test-Path -LiteralPath $output) {
    $output = Join-Path $project ("dist\xd_signal_hammer_{0}.vpk" -f (Get-Date -Format 'yyyyMMdd_HHmmss_fff'))
}
Write-Host "Output: $output"
if ($missing.Count) {
    $missing | ForEach-Object { Write-Warning "Missing: $_" }
    if ($DryRun) { Write-Warning 'Preflight incomplete. No files written.'; return }
    throw 'Build prerequisites missing. See docs\hammer.md.'
}
if ($DryRun) {
    Write-Host 'Preflight OK. No compiler invoked and no files written.'
    return
}
& $python -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)'
if ($LASTEXITCODE -ne 0) { throw 'Python 3.8+ required.' }

function Invoke-XdCompiler([string]$Tool, [string[]]$Options, [string]$LogPrefix = '') {
    $program = Join-Path $bin "$Tool.exe"
    Write-Host "Running $Tool $Options"
    & $program @Options | Tee-Object -FilePath (Join-Path $work "$LogPrefix$Tool.log")
    if ($LASTEXITCODE -ne 0) { throw "$Tool failed ($LASTEXITCODE). See $work." }
}

# This directory is distinct from both the Steam install and the original test build.
$work = Join-Path $project ('build\hammer-' + [Guid]::NewGuid().ToString('N').Substring(0,12))
$mount = Join-Path $work 'mount'
$stage = Join-Path $work 'xd_signal_hammer'
Write-Host "Compilation files and logs: $work"
New-Item -ItemType Directory -Path $work | Out-Null
New-Item -ItemType Directory -Path $mount | Out-Null
Copy-Item -LiteralPath $addon -Destination $stage -Recurse
foreach ($name in $maps) {
    Copy-Item -LiteralPath (Join-Path $project "mapsrc\$name.vmf") -Destination $work
}

# Resolve project materials through the compile-only search path.
# The engine resolves the stock paths relative to the game install.
@'
"GameInfo"
{
    game "Left 4 Dead 2"
    type multiplayer_only
    GameData "left4dead2.fgd"
    FileSystem
    {
        SteamAppId 550
        ToolsAppId 563
        SearchPaths
        {
            Game |gameinfo_path|.
            Game |gameinfo_path|../xd_signal_hammer
            Game update
            Game left4dead2_dlc3
            Game left4dead2_dlc2
            Game left4dead2_dlc1
            Game left4dead2
            Game hl2
        }
    }
}
'@ | Set-Content -LiteralPath (Join-Path $mount 'gameinfo.txt') -Encoding Ascii

function Build-XdChapter([string]$Chapter) {
    $map = Join-Path $work $Chapter
    Write-Host "Compiling chapter: $Chapter"
    Invoke-XdCompiler 'vbsp' @('-game', $mount, "$map.vmf") "$Chapter."
    if ((Test-Path -LiteralPath "$map.lin") -or !(Test-Path -LiteralPath "$map.prt") -or !(Test-Path -LiteralPath "$map.bsp")) {
        throw "VBSP did not seal $Chapter or produced no portals. See $work."
    }
    Invoke-XdCompiler 'vvis' @('-game', $mount, $map) "$Chapter."
    Invoke-XdCompiler 'vrad' @('-both', '-game', $mount, $map) "$Chapter."

    # L4D2 BSP 21 uses version/offset/length/fourCC for each lump.
    # Replace only the staged NAV length field. Rebuild navigation after geometry edits.
    @'
import pathlib, shutil, struct, sys
bsp, nav, stage = map(pathlib.Path, sys.argv[1:])
with bsp.open("rb") as f:
    header = f.read(1036)
size = bsp.stat().st_size
if len(header) != 1036 or struct.unpack_from("<4sI", header) != (b"VBSP", 21):
    raise SystemExit("Expected an L4D2 BSP v21")
for i in (0, 4, 8, 53):
    _, pos, length, _ = struct.unpack_from("<4I", header, 8+16*i)
    if pos < 1036 or length == 0 or pos + length > size:
        raise SystemExit("Missing or invalid BSP lump %d (entities, VIS or lighting)" % i)
data = bytearray(nav.read_bytes())
if len(data) < 34 or struct.unpack_from("<III", data) != (0xFEEDFACE, 16, 14):
    raise SystemExit("Expected an L4D2 NAV v16.14")
struct.pack_into("<I", data, 12, size)
shutil.copyfile(bsp, stage / "maps" / bsp.name)
(stage / "maps" / bsp.with_suffix(".nav").name).write_bytes(data)
print(bsp.name, "new BSP size recorded in NAV:", size)
'@ | & $python - "$map.bsp" $navs[$Chapter] $stage
    if ($LASTEXITCODE -ne 0) { throw "BSP/NAV validation failed for $Chapter." }
}

Push-Location -LiteralPath $work
try {
    foreach ($name in $maps) { Build-XdChapter $name }
    Invoke-XdCompiler 'vpk' @($stage)
    # Compare every staged file against the directory and payload of a single-file VPK.
    @'
import pathlib, struct, sys, zlib
root = pathlib.Path(sys.argv[1])
with root.with_suffix(".vpk").open("rb") as f:
    magic, ver, tree = struct.unpack("<3I", f.read(12))
    if magic != 0x55AA1234 or ver not in (1, 2):
        raise SystemExit("Invalid VPK")
    if ver == 2:
        f.read(16)
    base = f.tell() + tree
    expected = {p.relative_to(root).as_posix().lower(): p for p in root.rglob("*") if p.is_file()}
    def field():
        buf = bytearray()
        while f.tell() < base:
            b = f.read(1)
            if b == b"\0":
                return buf.decode("utf8")
            if not b:
                break
            buf.extend(b)
        raise SystemExit("Malformed VPK tree")
    while (ext := field()):
        while (folder := field()):
            while (stem := field()):
                key = (("" if folder == " " else folder+"/") + stem + ("" if ext == " " else "."+ext)).lower()
                crc, n, archive, start, length, end = struct.unpack("<IHHIIH", f.read(18))
                if end != 0xffff or (length and archive != 0x7fff) or key not in expected:
                    raise SystemExit("Unexpected or split VPK entry: "+key)
                prefix = f.read(n)
                saved = f.tell()
                f.seek(base + start)
                payload = prefix + f.read(length)
                f.seek(saved)
                if zlib.crc32(payload) != crc or expected.pop(key).read_bytes() != payload:
                    raise SystemExit("VPK content mismatch: "+key)
    if expected:
        raise SystemExit("Unpacked files: "+", ".join(expected))
'@ | & $python - $stage
    if ($LASTEXITCODE -ne 0) { throw 'VPK verification failed.' }
    [void][IO.Directory]::CreateDirectory((Split-Path -Parent $output))
    [IO.File]::Copy("$stage.vpk", $output, $false)
    Write-Host "Verified: $output"
} finally {
    Pop-Location
}
