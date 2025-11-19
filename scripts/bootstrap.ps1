Param ()

$ScriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptPath
Set-Location ..  # ensure working directory is project root
$projectRoot = Get-Location

if (Test-Path ".\.venv") {
    Write-Host ".venv ya existe."
} else {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        $pythonCmd = "py"
        $pythonArgs = @("-3", "-m", "venv", ".venv")
    } elseif (Get-Command python -ErrorAction SilentlyContinue) {
        $pythonCmd = "python"
        $pythonArgs = @("-m", "venv", ".venv")
    } else {
        Write-Error "No se encontró Python en el PATH. Instala Python 3 y vuelve a ejecutar este script."
        exit 1
    }

    try {
        & $pythonCmd @pythonArgs
        Write-Host ".venv creado con `$($pythonCmd) $($pythonArgs -join ' ')`."
    } catch {
        Write-Error "Falló la creación del entorno virtual: $($_.Exception.Message)"
        exit 1
    }
}

$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
$requirements = Join-Path $projectRoot "requirements.txt"

if (Test-Path $requirements) {
    try {
        & $venvPython -m pip install --upgrade pip
        & $venvPython -m pip install -r $requirements
        Write-Host "Requerimientos instalados desde $requirements."
    } catch {
        Write-Error "Error al instalar los requerimientos: $($_.Exception.Message)"
        exit 1
    }
} else {
    Write-Warning "No se encontró requirements.txt en $projectRoot; omitiendo instalación."
}

Write-Host "Actívalo con:"
Write-Host "  .\.venv\Scripts\Activate.ps1"
