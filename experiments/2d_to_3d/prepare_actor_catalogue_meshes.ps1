param(
    [string]$Actor,
    [ValidateRange(1000, 500000)][int]$Triangles = 60000,
    [switch]$Textured
)

$ErrorActionPreference = 'Stop'
$lab = 'E:/CyberCity2085-3d-lab'
$catalogue = Join-Path $lab 'generated/actor_catalogue'
$blender = Join-Path $lab 'tools/blender-4.5.17-windows-x64/blender.exe'
$reviewScript = Join-Path $PSScriptRoot 'blender/review_ai_mesh.py'
$env:TEMP = Join-Path $lab 'tmp'
$env:TMP = $env:TEMP

$assets = Get-ChildItem -LiteralPath $catalogue -Directory |
    Where-Object { !$Actor -or $_.Name -eq $Actor }
foreach ($asset in $assets) {
    $inputDirectory = $asset.FullName
    $outputName = 'prepaint'
    if ($Textured) {
        $inputDirectory = Join-Path $inputDirectory 'paint_reduced'
        $outputName = 'runtime_reduced'
    }
    $resultPath = Join-Path $inputDirectory 'result.json'
    if (!(Test-Path -LiteralPath $resultPath)) { continue }
    $source = Join-Path $inputDirectory 'mesh.glb'
    $result = Get-Content -LiteralPath $resultPath -Raw | ConvertFrom-Json
    if ($result.status -ne 'PASS' -or !(Test-Path -LiteralPath $source)) { continue }
    $sourceHash = (Get-FileHash -LiteralPath $source).Hash
    if ($sourceHash -ne $result.glb_sha256) { throw "Source changed for $($asset.Name)" }
    $output = Join-Path $asset.FullName $outputName
    $reportPath = Join-Path $output 'review.json'
    $optimizedPath = Join-Path $output 'optimized.glb'
    if ((Test-Path -LiteralPath $reportPath) -and (Test-Path -LiteralPath $optimizedPath)) {
        $review = Get-Content -LiteralPath $reportPath -Raw | ConvertFrom-Json
        if ($review.source_sha256 -eq $sourceHash -and
            $review.optimized_triangles -le $Triangles -and
            $review.optimized_glb_sha256 -eq (Get-FileHash -LiteralPath $optimizedPath).Hash) {
            Write-Output "Reused $($asset.Name)"
            continue
        }
    }
    & $blender -b -t 2 --python-exit-code 1 --python $reviewScript -- --input $source --output $output --target-triangles $Triangles --no-renders
    if ($LASTEXITCODE -ne 0) { throw "Blender failed for $($asset.Name)" }
}
