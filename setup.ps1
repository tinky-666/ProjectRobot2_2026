param(
    [string] $PythonExe,
    [string] $WheelDirectory
)

$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    if (-not (Test-Path -LiteralPath '.venv\Scripts\python.exe')) {
        if ($PythonExe) {
            & $PythonExe -m venv .venv
        } else {
            py -3.12 -m venv .venv
        }
        if ($LASTEXITCODE -ne 0) { throw 'Could not create the virtual environment.' }
    }
    $envPython = '.\.venv\Scripts\python.exe'
    & $envPython -c "import struct,sys; sys.exit(0 if sys.version_info[:2] == (3,12) and sys.version_info.releaselevel == 'final' and struct.calcsize('P') == 8 else 1)"
    if ($LASTEXITCODE -ne 0) { throw 'Use stable 64-bit Python 3.12 in .venv.' }

    $pipOptions = @('--only-binary=:all:', '-r', 'requirements.txt')
    if ($WheelDirectory) {
        $wheelPath = (Resolve-Path -LiteralPath $WheelDirectory).Path
        $pipOptions += @('--no-index', '--find-links', $wheelPath)
    }
    & $envPython -m pip install @pipOptions
    if ($LASTEXITCODE -ne 0) { throw 'Dependencies could not be installed. Check network or local wheels.' }
    & $envPython -c "import cv2,numpy,serial; assert hasattr(cv2,'face'); print('Dependencies OK')"
    if ($LASTEXITCODE -ne 0) { throw 'Dependency import check failed.' }
    & $envPython -m unittest discover -s tests -v
    if ($LASTEXITCODE -ne 0) { throw 'A project check failed.' }
} finally {
    Pop-Location
}
