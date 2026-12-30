$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
Set-Location $PSScriptRoot
if ((git config --default none --get core.hooksPath) -eq 'none') {
    git config core.hooksPath .githooks
}
foreach ($line in Get-Content upstream.lock) {
    $repo,$sha = $line.Split(' ')
    $dir = "vendor/$($repo.Split('/')[-1])"
    if (!(Test-Path $dir)) {
        git clone --revision=$sha --depth 1 "https://github.com/$repo.git" $dir
    }
    if ((git -C $dir rev-parse HEAD) -ne $sha -or (git -C $dir status --porcelain)) {
        throw "Check upstream revision or edits in $dir"
    }
}
$env:UV_CACHE_DIR="$PWD\local\cache"
$env:UV_PYTHON_INSTALL_DIR="$PWD\local\python"
Set-Location vendor/postboy-advance
uv sync --locked --extra dev --python 3.12
