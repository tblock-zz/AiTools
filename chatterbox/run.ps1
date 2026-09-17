# run.ps1 — startet generateGermanVoiceOutput.py (nur Windows 11, x86_64)
# PowerShell-Pendant zu run.sh (Linux): erzeugt bei Bedarf .venv, installiert
# requirements.txt und führt das Hauptskript aus.

$ErrorActionPreference = "Stop"

# Fehlermeldung auf stderr + sauberer Exit-Code (entspricht ">&2; exit 1")
function Fail([string]$message) {
    [Console]::Error.WriteLine($message)
    exit 1
}

# Nur für Windows gedacht
if ($env:OS -ne "Windows_NT") {
    Fail "Fehler: run.ps1 ist ausschliesslich für Windows gedacht!"
}

Set-Location $PSScriptRoot

$venvDir      = ".venv"
$requirements = "requirements.txt"
$pythonFile   = "generateGermanVoiceOutput.py"

$pythonExe = Join-Path $venvDir "Scripts\python.exe"
$pipExe    = Join-Path $venvDir "Scripts\pip.exe"
$marker    = Join-Path $venvDir ".deps_installed"

if (-not (Test-Path $requirements)) {
    Fail "Fehler: $requirements wurde nicht gefunden."
}

function Install-Deps {
    Write-Host "Installiere Abhängigkeiten aus $requirements"
    & $pipExe install --upgrade pip
    if ($LASTEXITCODE -ne 0) { throw "pip install --upgrade pip fehlgeschlagen." }
    & $pipExe install -r $requirements
    if ($LASTEXITCODE -ne 0) { throw "pip install -r $requirements fehlgeschlagen." }
    # requirements.txt installiert 'chatterbox' bereits direkt aus dem
    # GitHub-Repository (-e git+...@ed27b95e), daher ist kein separater
    # --no-deps-Schritt nötig (anders als auf Linux, wo zusätzlich
    # chatterbox-tts==0.1.7 gezogen wird).
    Set-Content -Path $marker -Value "installed"
    Write-Host "Abhängigkeiten wurden installiert."
}

if (-not (Test-Path (Join-Path $venvDir "Scripts"))) {
    Write-Host "Erstelle virtuelle Umgebung: $venvDir"
    & python -m venv $venvDir
    if ($LASTEXITCODE -ne 0) {
        Fail "Fehler: virtuelle Umgebung konnte nicht erstellt werden. Ist Python im PATH?"
    }
}

# Abhängigkeiten installieren, falls noch nicht geschehen (z. B. leeres/defektes venv)
if (-not (Test-Path $marker)) {
    Install-Deps
    Write-Host "Erster Lauf abgeschlossen. Führe run.ps1 erneut aus, um das Skript zu starten."
    exit 0
}

if (-not (Test-Path $pythonFile)) {
    Fail "Fehler: $pythonFile wurde nicht gefunden."
}

Write-Host "Aktiviere virtuelle Umgebung und starte $pythonFile"
& $pythonExe $pythonFile $args
