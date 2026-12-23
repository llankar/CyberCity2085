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
$arguments = @('--path', ('"' + $projectPath + '"'))
if ($Model) {
    $modelPath = (Resolve-Path -LiteralPath $Model).Path
    $arguments += @('--', ('"--model=' + $modelPath + '"'))
}
Start-Process -FilePath $Godot -ArgumentList $arguments -WindowStyle Normal
