# 生成/更新 Sileo 源索引（Packages / Packages.gz / Release）
# 用法：pwsh -File scripts/build-index.ps1
# 每加一个新 deb，就在 debs/ 里放同名的 .meta（JSON，字段同 debian control），再跑一次本脚本。

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$debs = Join-Path $root 'debs'
$utf8 = New-Object System.Text.UTF8Encoding $false

function Get-Hash($path, $algo) { (Get-FileHash -LiteralPath $path -Algorithm $algo).Hash.ToLower() }

$stanzas = @()
foreach ($deb in Get-ChildItem -LiteralPath $debs -Filter *.deb | Sort-Object Name) {
    $metaPath = [IO.Path]::ChangeExtension($deb.FullName, '.meta')
    if (-not (Test-Path -LiteralPath $metaPath)) { Write-Warning "缺少 $metaPath，已跳过 $($deb.Name)"; continue }
    $meta = Get-Content -LiteralPath $metaPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $lines = @()
    foreach ($k in 'Package','Name','Version','Architecture','Maintainer','Author','Section','Depends','Conflicts','Installed-Size','Description','Icon','Sileodepiction') {
        $v = $meta.$k
        if ($v) { $lines += "$k`: $v" }
    }
    # .meta 里可选 "Filename"：写绝对 URL 时，包体走该地址下载（用于把 deb 放到国内 CDN，手机连不上 GitHub 也能装）
    if ($meta.Filename) { $lines += "Filename: $($meta.Filename)" }
    else { $lines += "Filename: debs/$($deb.Name)" }
    $lines += "Size: $($deb.Length)"
    $lines += "MD5sum: $(Get-Hash $deb.FullName 'MD5')"
    $lines += "SHA1: $(Get-Hash $deb.FullName 'SHA1')"
    $lines += "SHA256: $(Get-Hash $deb.FullName 'SHA256')"
    $stanzas += ($lines -join "`n")
}

$packages = ($stanzas -join "`n`n") + "`n"
[IO.File]::WriteAllText((Join-Path $root 'Packages'), $packages, $utf8)

# Packages.gz
$bytes = $utf8.GetBytes($packages)
$gzPath = Join-Path $root 'Packages.gz'
$fs = [IO.File]::Create($gzPath)
$gz = New-Object IO.Compression.GZipStream($fs, [IO.Compression.CompressionLevel]::Optimal)
$gz.Write($bytes, 0, $bytes.Length); $gz.Dispose(); $fs.Dispose()

# Release
function Add-HashSection($algo, $label) {
    $out = @()
    foreach ($f in 'Packages','Packages.gz') {
        $p = Join-Path $root $f
        $h = Get-Hash $p $algo
        $size = (Get-Item -LiteralPath $p).Length
        $out += " $h $size $f"
    }
    "$label`:`n" + ($out -join "`n")
}

$release = @(
    'Origin: yAnG',
    'Label: yAnG 源',
    'Suite: stable',
    'Version: 1.0',
    'Codename: ios',
    'Architectures: iphoneos-arm64 iphoneos-arm64e',
    'Components: main',
    'Description: yAnG 的个人插件源 · HomeLyrics 桌面歌词卡片',
    (Add-HashSection 'MD5' 'MD5Sum'),
    (Add-HashSection 'SHA1' 'SHA1'),
    (Add-HashSection 'SHA256' 'SHA256')
) -join "`n"
[IO.File]::WriteAllText((Join-Path $root 'Release'), $release + "`n", $utf8)

Write-Host "索引已更新：$($stanzas.Count) 个包"
