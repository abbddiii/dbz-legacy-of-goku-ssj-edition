# Run after the pinned portrait proof exists. The headless core is local only.
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
Push-Location $PSScriptRoot
try {
    $py = 'vendor/postboy-advance/.venv/Scripts/python.exe'
    & $py tools/roster.py
    foreach ($route in 'bulma','gohan','talk','krillin') {
        python tools/boot.py build/roster.gba "--$route"
    }
    foreach ($actor in 'krillin','bulma','gohan') {
        & $py tools/check_krillin.py --capture roster --actor $actor > "local/roster-$actor.txt"
        Write-Output "$actor $(Get-Content "local/roster-$actor.txt" -Tail 1)"
    }
} finally {
    Pop-Location
}
