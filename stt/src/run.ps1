param(
    [switch]$cuda
)

$ErrorActionPreference = 'Stop'
$repositoryRoot = Split-Path $PSScriptRoot -Parent
$venv = Join-Path $repositoryRoot '.venv'
$python = Join-Path $venv 'Scripts\python.exe'
$requirements = Join-Path $repositoryRoot 'requirements.txt'
$installationPending = Join-Path $venv '.stt-installing'

if (-not (Test-Path -LiteralPath $python) -or (Test-Path -LiteralPath $installationPending)) {
    if (-not (Test-Path -LiteralPath $python)) {
        Write-Host 'Creating virtual environment (Python 3.11+ required)...'
        python -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 'Python 3.11 or newer is required.')"
        if ($LASTEXITCODE -ne 0) {
            throw 'Python 3.11 or newer must be installed and available as python.'
        }

        python -m venv $venv
        if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $python)) {
            throw 'Could not create the virtual environment.'
        }
    }

    New-Item -ItemType File -Path $installationPending -Force | Out-Null
    & $python -m pip install --upgrade pip
    if ($LASTEXITCODE -ne 0) {
        throw 'Could not upgrade pip.'
    }

    $torchIndex = 'https://download.pytorch.org/whl/cpu'
    if ($cuda) {
        $torchIndex = 'https://download.pytorch.org/whl/cu128'
    }

    & $python -m pip install 'torch==2.10.0' --index-url $torchIndex
    if ($LASTEXITCODE -ne 0) {
        throw 'Could not install PyTorch.'
    }

    & $python -m pip install -r $requirements
    if ($LASTEXITCODE -ne 0) {
        throw 'Could not install the project requirements.'
    }

    Remove-Item -LiteralPath $installationPending
}

Push-Location $PSScriptRoot
try {
    & $python (Join-Path $PSScriptRoot 'speechToText.py')
}
finally {
    Pop-Location
}

Read-Host 'Press Enter to close'