# Render mọi file SVG trong report/figures thành PNG (độ phân giải x2) bằng Microsoft Edge headless.
# Chạy: powershell -ExecutionPolicy Bypass -File render_png.ps1
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$dir = Resolve-Path (Join-Path $PSScriptRoot "..")
Get-ChildItem $dir -Filter *.svg | ForEach-Object {
    $svg = Get-Content $_.FullName -Raw
    if ($svg -match 'width="(\d+)" height="(\d+)"') { $w = $Matches[1]; $h = $Matches[2] } else { $w = 1600; $h = 900 }
    $png = [IO.Path]::ChangeExtension($_.FullName, ".png")
    $url = "file:///" + ($_.FullName -replace '\\', '/')
    & $edge --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 `
        "--window-size=$w,$h" "--screenshot=$png" $url 2>$null | Out-Null
    Write-Output "rendered $($_.Name) -> $([IO.Path]::GetFileName($png))"
}
