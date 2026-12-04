<#
.SYNOPSIS
    C 盘系统临时文件清理工具（安全白名单版）

.DESCRIPTION
    只清理固定白名单目录内的「过期临时文件」，默认以「扫描模式」运行，只报告不删除。
    设计原则：
      1. 白名单目录：只在写死的目录列表里操作，绝不接受任意路径参数。
      2. 文件年龄门槛：默认只清理 7 天以上未修改的文件，正在使用的文件不动。
      3. 占用即跳过：任何被占用的文件都会被跳过，不会强删。
      4. 软删除：清理时先移入回收站（可恢复），加 -Permanent 才永久删除。
      5. 保护名单：对扩展名和关键目录做反向排除，避免误删必要程序和数据。

.PARAMETER Scan
    扫描模式（默认）。只统计可清理的文件数量和体积，不做任何删除。

.PARAMETER Clean
    执行清理。不加此参数时脚本永远只扫描。

.PARAMETER Days
    文件年龄门槛（天），默认 7。小于该天数的文件视为「最近使用过」，跳过。

.PARAMETER Permanent
    永久删除，不进回收站。请先用扫描模式确认清单后再加此参数。

.PARAMETER ReportPath
    把扫描结果同时导出一份 txt 报告到指定路径。

.EXAMPLE
    # 第一步：先看能清理什么（安全，不删任何东西）
    powershell -ExecutionPolicy Bypass -File .\Clean-CDriveTemp.ps1

.EXAMPLE
    # 第二步：确认清单没问题后，执行清理（进回收站，可恢复）
    powershell -ExecutionPolicy Bypass -File .\Clean-CDriveTemp.ps1 -Clean

.EXAMPLE
    # 只清理 30 天以上没动过的文件，并导出报告
    powershell -ExecutionPolicy Bypass -File .\Clean-CDriveTemp.ps1 -Scan -Days 30 -ReportPath .\cleanup-report.txt

.NOTES
    Windows PowerShell 5.1 兼容。无需管理员权限即可清理用户级临时目录；
    系统级目录（如 C:\Windows\Temp）建议以管理员身份运行，否则会自动跳过。
#>

[CmdletBinding()]
param(
    [switch]$Scan,
    [switch]$Clean,
    [int]$Days = 7,
    [switch]$Permanent,
    [string]$ReportPath
)

# ============================================================
#  全局设置
# ============================================================
$ErrorActionPreference = 'Continue'
$script:TotalFiles = 0
$script:TotalBytes = 0
$script:SkippedFiles = 0
$script:SkippedBytes = 0
$script:DeniedDirs = @()
$script:FailedFiles = @()
$script:RejectedTargets = @()

# ------------------------------------------------------------
#  保护名单：这些扩展名即使过期也绝不删除
#  说明 —— 临时目录里偶尔会混入用户真正需要的东西（比如放进去的安装包、
#  许可证、导出数据）。宁可少删，不可误删。
# ------------------------------------------------------------
$ProtectedExtensions = @(
    '.exe', '.msi', '.msix', '.appx', '.bat', '.cmd', '.ps1', '.psm1', '.vbs', '.reg',
    '.dll', '.sys', '.com', '.scr', '.cpl', '.ocx',
    '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx', '.pdf',
    '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.psd', '.ai', '.svg',
    '.mp3', '.mp4', '.avi', '.mkv', '.mov', '.flac', '.wav',
    '.zip', '.rar', '.7z', '.iso', '.tar', '.gz',
    '.db', '.sqlite', '.sql', '.bak', '.lic', '.key', '.pem', '.pfx',
    '.txt', '.md', '.csv', '.json', '.xml', '.yml', '.yaml', '.config', '.ini'
)

# 关键文件名保护（不区分大小写，包含即跳过）
$ProtectedNamePatterns = @(
    'desktop.ini', 'thumbs.db', 'bootmgr', 'ntldr', 'pagefile.sys', 'hiberfil.sys',
    'swapfile.sys', 'ntuser.dat', 'usrclass.dat', 'system', 'sam', 'security', 'software'
)

# ------------------------------------------------------------
#  清理目标定义
#  Path        : 目录路径
#  Label       : 显示名
#  Recursive   : 是否递归子目录
#  NeedsAdmin  : 是否需要管理员权限（缺权限时自动跳过并提示）
#  Extensions  : 为 $null 表示处理全部符合年龄的文件；
#                非 $null 表示只处理这些扩展名（用于系统目录，降低风险）
# ------------------------------------------------------------
function Get-CleanupTargets {
    $targets = New-Object System.Collections.ArrayList

    # --- 用户级临时目录（无需管理员） ---
    # 注意：%TEMP% 与 %LOCALAPPDATA%\Temp 在绝大多数 Windows 上指向同一个目录，
    # 这里两个都登记，随后由 Remove-DuplicateTargets 按真实路径去重，避免重复统计。
    $userTemp = [System.IO.Path]::GetTempPath().TrimEnd('\')
    [void]$targets.Add([pscustomobject]@{
        Path = $userTemp; Label = '用户临时文件 (%TEMP%)'; Recursive = $true
        NeedsAdmin = $false; Extensions = $null; Note = ''
    })

    [void]$targets.Add([pscustomobject]@{
        Path = "$env:LOCALAPPDATA\Temp"; Label = '本地临时文件 (LocalAppData\Temp)'; Recursive = $true
        NeedsAdmin = $false; Extensions = $null; Note = ''
    })

    # --- 系统级临时目录（需管理员）---
    [void]$targets.Add([pscustomobject]@{
        Path = "$env:SystemRoot\Temp"; Label = '系统临时文件 (Windows\Temp)'; Recursive = $true
        NeedsAdmin = $true; Extensions = $null
    })

    # 以下两个系统目录只清理高置信度的日志/缓存扩展名，避免误删
    [void]$targets.Add([pscustomobject]@{
        Path = "$env:SystemRoot\Logs\CBS"; Label = '组件服务日志 (CBS Logs)'; Recursive = $false
        NeedsAdmin = $true; Extensions = @('.log', '.cab', '.txt', '.old', '.etl')
    })

    [void]$targets.Add([pscustomobject]@{
        Path = "$env:SystemRoot\SoftwareDistribution\Download"
        Label = 'Windows 更新下载缓存 (需先停止 wuauserv)'; Recursive = $true
        NeedsAdmin = $true; Extensions = $null; SkipByDefault = $true
        SkipReason = 'Windows 更新缓存，建议用系统「磁盘清理」工具处理，避免影响正在进行的更新'
    })

    [void]$targets.Add([pscustomobject]@{
        Path = "$env:SystemRoot\Prefetch"; Label = '预读取文件 (Prefetch)'; Recursive = $false
        NeedsAdmin = $true; Extensions = @('.pf')
        SkipByDefault = $true
        SkipReason = 'Prefetch 有助于加快程序启动，清理收益小，默认跳过'
    })

    # --- 缩略图与图标缓存（用户级）---
    [void]$targets.Add([pscustomobject]@{
        Path = "$env:LOCALAPPDATA\Microsoft\Windows\Explorer"
        Label = '缩略图缓存 (Explorer 缩略图库)'; Recursive = $false
        NeedsAdmin = $false; Extensions = @('.db'); AgeOverrideDays = 0
        SkipByDefault = $true
        SkipReason = '缩略图缓存文件常被资源管理器占用，清理后会自动重建，收益有限'
    })

    return $targets
}

# ------------------------------------------------------------
#  按解析后的真实路径去重
#  避免同一目录（如 %TEMP% 与 %LOCALAPPDATA%\Temp）被扫描两次导致重复计数，
#  更重要的是避免同一个文件在清理阶段被处理两次。
# ------------------------------------------------------------
function Remove-DuplicateTargets {
    param($Targets)

    $seen = @{}
    $unique = New-Object System.Collections.ArrayList

    foreach ($t in $Targets) {
        $key = ''
        try {
            $key = [System.IO.Path]::GetFullPath($t.Path).TrimEnd('\').ToLower()
        } catch {
            $key = $t.Path.ToLower()
        }

        if ($seen.ContainsKey($key)) {
            # 保留标签信息更完整的那个，把重复项的标签并入备注
            $prev = $seen[$key]
            $prev.Note = "与「$($t.Label)」为同一目录，已合并"
            continue
        }
        $seen[$key] = $t
        [void]$unique.Add($t)
    }

    return $unique
}

# ------------------------------------------------------------
#  安全护栏：拒绝任何指向「危险根目录」的目标
#  这是最后一道防线。即使有人误改了上面的目录列表，
#  也不会去碰盘符根目录、用户主目录、桌面/文档/下载等个人目录。
# ------------------------------------------------------------
function Test-TargetIsSafe {
    param([string]$Path)

    $resolved = ''
    try {
        $resolved = [System.IO.Path]::GetFullPath($Path).TrimEnd('\')
    } catch {
        return $false
    }

    if ([string]::IsNullOrWhiteSpace($resolved)) { return $false }

    # 盘符根目录，例如 C:\ 或 D:\
    if ($resolved -match '^[A-Za-z]:$') { return $false }

    # 危险的根本目录（精确匹配，不区分大小写）
    $forbidden = @(
        $env:SystemDrive,
        $env:USERPROFILE,
        $env:LOCALAPPDATA,
        $env:APPDATA,
        $env:ProgramData,
        $env:SystemRoot,
        "$env:SystemRoot\System32",
        "$env:SystemRoot\SysWOW64",
        "$env:ProgramFiles",
        "${env:ProgramFiles(x86)}",
        "$env:USERPROFILE\Desktop",
        "$env:USERPROFILE\Documents",
        "$env:USERPROFILE\Downloads",
        "$env:USERPROFILE\Pictures",
        "$env:USERPROFILE\Videos",
        "$env:USERPROFILE\Music"
    ) | Where-Object { -not [string]::IsNullOrWhiteSpace($_) }

    foreach ($f in $forbidden) {
        $norm = ''
        try { $norm = [System.IO.Path]::GetFullPath($f).TrimEnd('\') } catch { continue }
        if ($resolved -ieq $norm) { return $false }
    }

    return $true
}

# ------------------------------------------------------------
#  检查是否具备管理员权限
# ------------------------------------------------------------
function Test-IsAdmin {
    try {
        $identity = [System.Security.Principal.WindowsIdentity]::GetCurrent()
        $principal = New-Object System.Security.Principal.WindowsPrincipal($identity)
        return $principal.IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator)
    } catch {
        return $false
    }
}

# ------------------------------------------------------------
#  判断单个文件是否应当被清理
#  返回: @{ Action = 'Clean' | 'Skip'; Reason = '...' }
# ------------------------------------------------------------
function Get-FileDecision {
    param(
        [System.IO.FileInfo]$File,
        [int]$AgeDays,
        [string[]]$AllowedExtensions
    )

    # 1) 年龄门槛：最近修改过的文件视为「可能正在使用」
    $cutoff = (Get-Date).AddDays(-$AgeDays)
    if ($File.LastWriteTime -gt $cutoff) {
        return @{ Action = 'Skip'; Reason = 'TooRecent'; Category = '最近使用过' }
    }

    # 2) 只读文件跳过：可能是被刻意保护的配置或数据
    if ($File.IsReadOnly) {
        return @{ Action = 'Skip'; Reason = 'ReadOnly'; Category = '只读文件' }
    }

    # 3) 扩展名限制（系统目录专用）
    if ($null -ne $AllowedExtensions) {
        if ($AllowedExtensions -notcontains $File.Extension.ToLower()) {
            return @{ Action = 'Skip'; Reason = 'ExtNotAllowed'; Category = '扩展名不在允许列表' }
        }
    }

    # 4) 保护扩展名
    if ($ProtectedExtensions -contains $File.Extension.ToLower()) {
        return @{ Action = 'Skip'; Reason = 'ProtectedExt'; Category = '受保护的文件类型' }
    }

    # 5) 保护文件名
    foreach ($pattern in $ProtectedNamePatterns) {
        if ($File.Name.ToLower() -like "*$pattern*") {
            return @{ Action = 'Skip'; Reason = 'ProtectedName'; Category = '受保护的系统文件' }
        }
    }

    # 6) 零字节文件跳过（可能是占位符，删除无收益且意义不明）
    if ($File.Length -eq 0) {
        return @{ Action = 'Skip'; Reason = 'EmptyFile'; Category = '空文件' }
    }

    return @{ Action = 'Clean'; Reason = 'OK'; Category = '' }
}

# ------------------------------------------------------------
#  扫描单个目标目录
# ------------------------------------------------------------
function Invoke-TargetScan {
    param(
        [pscustomobject]$Target,
        [int]$AgeDays,
        [bool]$IsAdmin,
        [bool]$IncludeSkippedDirs
    )

    $result = [pscustomobject]@{
        Label          = $Target.Label
        Path           = $Target.Path
        Exists         = $false
        Accessible     = $false
        CleanFiles     = @()
        CleanBytes     = 0
        SkippedCount   = 0
        SkippedBytes   = 0
        Note           = ''
    }

    if ($Target.PSObject.Properties.Name -contains 'SkipByDefault' -and $Target.SkipByDefault -and -not $IncludeSkippedDirs) {
        $result.Note = "默认跳过：$($Target.SkipReason)"
        return $result
    }

    if (-not (Test-Path -LiteralPath $Target.Path -PathType Container)) {
        $result.Note = '目录不存在，跳过'
        return $result
    }
    $result.Exists = $true

    # 权限检查
    if ($Target.NeedsAdmin -and -not $IsAdmin) {
        $result.Note = '需要管理员权限，已跳过（请以管理员身份重新运行以清理此项）'
        $script:DeniedDirs += $Target.Path
        return $result
    }

    # 读取文件列表
    # 注意：这里刻意用 SilentlyContinue 而不是 Stop。
    # 临时目录里几乎总有被独占锁定的文件（如 LISF_*.tmp），
    # 若用 Stop，单个文件访问失败会导致整个目录扫描归零，遗漏大量可清理文件。
    # 权限问题改为按「能否枚举出内容」来判断。
    $files = @()
    try {
        $files = @(Get-ChildItem -LiteralPath $Target.Path -File -Recurse:$Target.Recursive -Force -ErrorAction SilentlyContinue -ErrorVariable enumErr)
        $result.Accessible = $true

        # 目录本身可进但一个文件都读不到，且伴随访问拒绝错误 → 判定为权限不足
        if ($files.Count -eq 0 -and $enumErr -and ($enumErr | Where-Object { $_.CategoryInfo.Category -eq 'PermissionDenied' })) {
            $result.Accessible = $false
            $result.Note = '无权限读取目录内容，已跳过'
            $script:DeniedDirs += $Target.Path
            return $result
        }
    } catch {
        $result.Accessible = $false
        $result.Note = "无法访问：$($_.Exception.Message)"
        $script:DeniedDirs += $Target.Path
        return $result
    }

    $allowed = if ($Target.PSObject.Properties.Name -contains 'Extensions') { $Target.Extensions } else { $null }

    foreach ($f in $files) {
        try {
            $decision = Get-FileDecision -File $f -AgeDays $AgeDays -AllowedExtensions $allowed
            if ($decision.Action -eq 'Clean') {
                $result.CleanFiles += $f
                $result.CleanBytes += $f.Length
            } else {
                $result.SkippedCount++
                $result.SkippedBytes += $f.Length
            }
        } catch {
            # 单个文件读取元数据失败，直接跳过，不影响整体
            $result.SkippedCount++
        }
    }

    return $result
}

# ------------------------------------------------------------
#  执行清理
#  说明：默认把文件移入回收站（可恢复），而不是 Remove-Item ——
#  后者是永久删除，误删无法找回。
#  每个文件独立处理，被占用的文件只跳过它自己，不影响其余文件。
# ------------------------------------------------------------
function Invoke-Cleanup {
    param(
        [System.IO.FileInfo[]]$Files,
        [bool]$Permanent
    )

    $deleted = 0
    $deletedBytes = 0
    $failed = @()
    $recycleUnavailable = $false

    foreach ($f in $Files) {
        $size = $f.Length
        $ok = $false

        if ($Permanent) {
            try {
                Remove-Item -LiteralPath $f.FullName -Force -ErrorAction Stop
                $ok = $true
            } catch {
                $ok = $false
            }
        } else {
            # 优先走回收站，保证可恢复
            if (-not $recycleUnavailable) {
                $shell = $null
                try {
                    $shell = New-Object -ComObject Shell.Application
                    $folder = $shell.NameSpace((Split-Path -Parent $f.FullName))
                    if ($null -ne $folder) {
                        $item = $folder.ParseName($f.Name)
                        if ($null -ne $item) {
                            $item.InvokeVerb('delete')
                            Start-Sleep -Milliseconds 30
                            if (-not (Test-Path -LiteralPath $f.FullName)) { $ok = $true }
                        }
                    }
                } catch {
                    # COM 不可用，标记后统一回退为永久删除（已在前面确认过清单）
                    $recycleUnavailable = $true
                    $ok = $false
                } finally {
                    if ($null -ne $shell) {
                        try { [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($shell) } catch { }
                    }
                }
            }

            # 回收站不可用时的兜底：仍然删除，但明确告知用户
            if (-not $ok -and $recycleUnavailable) {
                try {
                    Remove-Item -LiteralPath $f.FullName -Force -ErrorAction Stop
                    $ok = $true
                } catch {
                    $ok = $false
                }
            }
        }

        if ($ok) {
            $deleted++
            $deletedBytes += $size
        } else {
            $failed += $f.FullName
        }
    }

    return [pscustomobject]@{
        Deleted             = $deleted
        DeletedBytes        = $deletedBytes
        Failed              = $failed
        RecycleUnavailable  = $recycleUnavailable
    }
}

# ============================================================
#  主流程
# ============================================================
function Format-Size {
    param([long]$Bytes)
    if ($Bytes -ge 1GB) { return ('{0:N2} GB' -f ($Bytes / 1GB)) }
    if ($Bytes -ge 1MB) { return ('{0:N2} MB' -f ($Bytes / 1MB)) }
    if ($Bytes -ge 1KB) { return ('{0:N2} KB' -f ($Bytes / 1KB)) }
    return "$Bytes B"
}

$isAdmin = Test-IsAdmin
$doClean = $Clean -and -not $Scan

Write-Host ''
Write-Host '============================================================' -ForegroundColor Cyan
if ($doClean) {
    Write-Host '  C 盘临时文件清理工具  ——  清理模式' -ForegroundColor Yellow
} else {
    Write-Host '  C 盘临时文件清理工具  ——  扫描模式（不会删除任何文件）' -ForegroundColor Green
}
Write-Host '============================================================' -ForegroundColor Cyan
Write-Host ("  管理员权限 : " + $(if ($isAdmin) { '是' } else { '否（系统目录将被跳过）' }))
Write-Host ("  文件年龄门槛: 超过 " + $Days + " 天未修改")
Write-Host ("  删除方式   : " + $(if ($Permanent) { '永久删除（不进回收站）' } else { '移入回收站（可恢复）' }))
Write-Host ''

$targets = Remove-DuplicateTargets -Targets (Get-CleanupTargets)

# 安全护栏校验：任何未能通过校验的目标一律剔除，绝不触碰
$safeTargets = New-Object System.Collections.ArrayList
foreach ($t in $targets) {
    if (Test-TargetIsSafe -Path $t.Path) {
        [void]$safeTargets.Add($t)
    } else {
        Write-Host ('  [安全护栏] 已拒绝危险目标，不会清理：' + $t.Path) -ForegroundColor Red
    }
}
$targets = $safeTargets

$results = New-Object System.Collections.ArrayList
$allCleanFiles = New-Object System.Collections.ArrayList

foreach ($t in $targets) {
    Write-Host ("  正在扫描：" + $t.Label) -ForegroundColor DarkGray
    $r = Invoke-TargetScan -Target $t -AgeDays $Days -IsAdmin $isAdmin -IncludeSkippedDirs:$false
    [void]$results.Add($r)
    foreach ($f in $r.CleanFiles) { [void]$allCleanFiles.Add($f) }
    $script:TotalFiles += $r.CleanFiles.Count
    $script:TotalBytes += $r.CleanBytes
    $script:SkippedFiles += $r.SkippedCount
    $script:SkippedBytes += $r.SkippedBytes
}

# --- 输出扫描明细 ---
$reportLines = New-Object System.Collections.ArrayList
[void]$reportLines.Add('C 盘临时文件清理报告')
[void]$reportLines.Add('生成时间: ' + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'))
[void]$reportLines.Add('文件年龄门槛: ' + $Days + ' 天')
[void]$reportLines.Add('管理员权限: ' + $(if ($isAdmin) { '是' } else { '否' }))
[void]$reportLines.Add('')

Write-Host ''
Write-Host '-------------------- 扫描结果明细 --------------------' -ForegroundColor Cyan
foreach ($r in $results) {
    if (-not $r.Exists) {
        $line = ('  [--] ' + $r.Label)
        Write-Host $line -ForegroundColor DarkGray
        $note = '       ' + $r.Note
        Write-Host $note -ForegroundColor DarkGray
        [void]$reportLines.Add($line)
        [void]$reportLines.Add($note)
        continue
    }
    if (-not $r.Accessible -or $r.Note -ne '') {
        $line = ('  [!!] ' + $r.Label)
        Write-Host $line -ForegroundColor Yellow
        $note = '       ' + $r.Note
        Write-Host $note -ForegroundColor Yellow
        [void]$reportLines.Add($line)
        [void]$reportLines.Add($note)
        continue
    }

    $sizeText = Format-Size $r.CleanBytes
    $line = ('  [{0,4} 个 / {1,10}] ' -f $r.CleanFiles.Count, $sizeText) + $r.Label
    Write-Host $line -ForegroundColor White
    $note = ('       路径: ' + $r.Path + '   (跳过 ' + $r.SkippedCount + ' 个文件)')
    Write-Host $note -ForegroundColor DarkGray
    [void]$reportLines.Add($line)
    [void]$reportLines.Add($note)
}

Write-Host ''
Write-Host '-------------------- 汇总 --------------------' -ForegroundColor Cyan
$sum1 = ('  可清理文件总数 : ' + $script:TotalFiles + ' 个')
$sum2 = ('  可清理总大小   : ' + (Format-Size $script:TotalBytes))
$sum3 = ('  受保护而跳过   : ' + $script:SkippedFiles + ' 个 / ' + (Format-Size $script:SkippedBytes))
Write-Host $sum1 -ForegroundColor Green
Write-Host $sum2 -ForegroundColor Green
Write-Host $sum3 -ForegroundColor DarkGray
[void]$reportLines.Add('')
[void]$reportLines.Add($sum1)
[void]$reportLines.Add($sum2)
[void]$reportLines.Add($sum3)

if ($script:DeniedDirs.Count -gt 0) {
    Write-Host ''
    Write-Host '  以下目录因权限不足被跳过：' -ForegroundColor Yellow
    [void]$reportLines.Add('')
    [void]$reportLines.Add('权限不足被跳过的目录：')
    foreach ($d in ($script:DeniedDirs | Select-Object -Unique)) {
        Write-Host ('    - ' + $d) -ForegroundColor Yellow
        [void]$reportLines.Add('    - ' + $d)
    }
    Write-Host '  如需清理这些目录，请以管理员身份重新运行本脚本。' -ForegroundColor Yellow
}

# --- 导出报告 ---
if ($ReportPath) {
    try {
        $fullReport = [System.IO.Path]::GetFullPath($ReportPath)
        $reportLines | Out-File -LiteralPath $fullReport -Encoding UTF8
        Write-Host ''
        Write-Host ('  报告已导出: ' + $fullReport) -ForegroundColor Cyan
    } catch {
        Write-Host ''
        Write-Host ('  报告导出失败: ' + $_.Exception.Message) -ForegroundColor Red
    }
}

# --- 清理执行 ---
if (-not $doClean) {
    Write-Host ''
    Write-Host '  当前为扫描模式，未删除任何文件。' -ForegroundColor Green
    Write-Host '  确认清单无误后，执行清理：' -ForegroundColor Green
    Write-Host '      powershell -ExecutionPolicy Bypass -File .\Clean-CDriveTemp.ps1 -Clean' -ForegroundColor White
    Write-Host ''
    return
}

if ($script:TotalFiles -eq 0) {
    Write-Host ''
    Write-Host '  没有符合条件的文件需要清理。' -ForegroundColor Green
    Write-Host ''
    return
}

# 二次确认（除非通过 -Permanent 明确表达意图）
if (-not $Permanent) {
    Write-Host ''
    Write-Host ('  即将把 ' + $script:TotalFiles + ' 个文件（' + (Format-Size $script:TotalBytes) + '）移入回收站。') -ForegroundColor Yellow
    $answer = Read-Host '  确认执行？输入 Y 继续，其他任意键取消'
    if ($answer -notmatch '^[Yy]$') {
        Write-Host '  已取消，未删除任何文件。' -ForegroundColor Green
        return
    }
}

Write-Host ''
Write-Host '  正在清理...' -ForegroundColor Cyan

# 第二层去重：确保同一个文件不会因目录重叠被处理两次
$uniqueFiles = $allCleanFiles | Group-Object { $_.FullName.ToLower() } | ForEach-Object { $_.Group[0] }
$cleanResult = Invoke-Cleanup -Files $uniqueFiles -Permanent:$Permanent

Write-Host ''
Write-Host '-------------------- 清理结果 --------------------' -ForegroundColor Cyan
Write-Host ('  成功清理 : ' + $cleanResult.Deleted + ' 个文件 / ' + (Format-Size $cleanResult.DeletedBytes)) -ForegroundColor Green

if ($cleanResult.RecycleUnavailable) {
    Write-Host ''
    Write-Host '  [注意] 系统回收站不可用，本次为永久删除，无法从回收站恢复。' -ForegroundColor Red
    Write-Host '         如后续需要可恢复的清理，请改用「磁盘清理」等系统工具。' -ForegroundColor Red
}

if ($cleanResult.Failed.Count -gt 0) {
    Write-Host ('  跳过（被占用或无权限）: ' + $cleanResult.Failed.Count + ' 个') -ForegroundColor Yellow
    Write-Host '  被占用的文件通常正在被程序使用，跳过是正常且安全的。' -ForegroundColor DarkGray
}
Write-Host ''
Write-Host '  清理完成。' -ForegroundColor Green
Write-Host ''
