# Run after the pinned portrait proof exists. The headless core is local only.
param([switch]$Faces)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
Push-Location $PSScriptRoot
try {
    $py = 'vendor/postboy-advance/.venv/Scripts/python.exe'
    if ($Faces) {
        & $py tools/faces.py
        $target = 'faces'
    } else {
        & $py tools/roster.py
        $target = 'roster'
    }
    foreach ($route in 'bulma','gohan','talk','krillin') {
        python tools/boot.py "build/$target.gba" "--$route"
    }
    foreach ($actor in 'krillin','bulma','gohan') {
        & $py tools/check_krillin.py --capture $target --actor $actor > "local/$target-$actor.txt"
        Write-Output "$actor $(Get-Content "local/$target-$actor.txt" -Tail 1)"
    }
} finally {
    Pop-Location
}
