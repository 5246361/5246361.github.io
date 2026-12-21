# 从别人的 Sileo 源里把某个插件搬进本仓（debs/ + .meta），并重建索引
# 用法：
#   pwsh -File scripts/import-from-repo.ps1 -RepoBase https://xxx.github.io/repo/ -Package com.foo.bar
#   pwsh -File scripts/import-from-repo.ps1 -RepoBase https://xxx.github.io/repo/ -Package com.foo.bar -DryRun
# 只搬运、不改包内容；原作者 / Maintainer 字段原样保留。

param(
    [Parameter(Mandatory=$true)][string]$RepoBase,
    [Parameter(Mandatory=$true)][string]$Package,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$debsDir = Join-Path $root 'debs'
$utf8 = New-Object System.Text.UTF8Encoding $false
if (-not $RepoBase.EndsWith('/')) { $RepoBase += '/' }

function Get-RemoteText([string]$url, [switch]$Gzip) {
    $resp = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 30
    if ($Gzip) {
        $ms = New-Object IO.MemoryStream(,$resp.Content)
        $gz = New-Object IO.Compression.GZipStream($ms, [IO.Compression.CompressionMode]::Decompress)
        $sr = New-Object IO.StreamReader($gz, [Text.Encoding]::UTF8)
        $text = $sr.ReadToEnd(); $sr.Dispose(); $gz.Dispose(); $ms.Dispose()
        return $text
    }
    if ($resp.Content -is [byte[]]) { return [Text.Encoding]::UTF8.GetString($resp.Content) }
    return [string]$resp.Content
}

# 1. 取远端索引：优先 Packages，退回 Packages.gz
$indexText = $null
try { $indexText = Get-RemoteText -url ($RepoBase + 'Packages') } catch { }
if (-not $indexText) { $indexText = Get-RemoteText -url ($RepoBase + 'Packages.gz') -Gzip }
if (-not $indexText) { throw "取不到 $RepoBase 的索引（Packages / Packages.gz）" }

# 2. 拆 stanza，找目标包
$stanzas = @($indexText -split "`n`n" | Where-Object { $_ -match "Package:\s*$([regex]::Escape($Package))\s*(\r?\n|$)" })
if (-not $stanzas) { throw "该源里没有 $Package" }
if ($stanzas.Count -gt 1) { Write-Warning "同名包有 $($stanzas.Count) 个版本，取第一个（通常是最新）" }

$fields = @{}
foreach ($line in ($stanzas[0] -split "`n")) {
    if ($line -match '^([A-Za-z0-9\-]+):\s*(.*)$') { $fields[$matches[1]] = $matches[2].Trim() }
}
if (-not $fields['Filename']) { throw "stanza 里没有 Filename，无法定位 deb" }

$debUrl = $RepoBase + $fields['Filename'].TrimStart('/')
$debName = Split-Path $fields['Filename'] -Leaf
$target = Join-Path $debsDir $debName

Write-Host "包      : $($fields['Package']) $($fields['Version'])"
Write-Host "远端    : $debUrl"
Write-Host "本地落点: debs\$debName"
if ($DryRun) { Write-Host "（DryRun：只解析，不下载不写文件）"; return }

# 3. 下载并校验
New-Item -ItemType Directory -Force -Path $debsDir | Out-Null
Invoke-WebRequest -Uri $debUrl -OutFile $target -UseBasicParsing -TimeoutSec 120
$size = (Get-Item -LiteralPath $target).Length
$sha256 = (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLower()
$expectSize = $fields['Size']; $expectSha = $fields['SHA256']
if ($expectSize -and [int]$expectSize -ne $size) { Write-Warning "大小不符：远端 $expectSize，实际 $size" }
if ($expectSha -and $expectSha.ToLower() -ne $sha256) { Write-Warning "SHA256 不符：远端 $expectSha，实际 $sha256" }

# 4. 写 .meta（保留原作者信息）
$meta = [ordered]@{}
foreach ($k in 'Package','Name','Version','Architecture','Maintainer','Author','Section','Depends','Conflicts','Installed-Size','Description') {
    if ($fields[$k]) { $meta[$k] = $fields[$k] }
}
if (-not $meta['Maintainer']) { $meta['Maintainer'] = 'unknown' }
$metaPath = [IO.Path]::ChangeExtension($target, '.meta')
[IO.File]::WriteAllText($metaPath, ($meta | ConvertTo-Json -Depth 3), $utf8)

Write-Host ".meta 已写：$metaPath"
& (Join-Path $PSScriptRoot 'build-index.ps1')
