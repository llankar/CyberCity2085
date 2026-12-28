param(
    [string]$Model,
    [string]$Godot
)

$ErrorActionPreference = 'Stop'
if (-not $Godot) {
    $application = Get-Command 'Godot*_win64.exe' -CommandType Application |
        Sort-Object Version -Descending |
        Select-Object -First 1
    $Godot = $application.Source
}
$projectPath = (Resolve-Path -LiteralPath $PSScriptRoot).Path
$logPath = Join-Path ([System.IO.Path]::GetTempPath()) "CyberCity2085-model-viewer-$PID.log"
$arguments = @('--path', ('"' + $projectPath + '"'), '--log-file', ('"' + $logPath + '"'))
if ($Model) {
    $modelPath = (Resolve-Path -LiteralPath $Model).Path
    $arguments += @('--', ('"--model=' + $modelPath + '"'))
}
Start-Process -FilePath $Godot -ArgumentList $arguments -WindowStyle Normal
