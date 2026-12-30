# Mẫu Lệnh PowerShell 5.1+ & Git An Toàn Cho Dọn Dẹp Ổ Đĩa Windows

Tài liệu tham khảo cho agent khi tự sinh lệnh trong Rule 1, Rule 3, Rule 4, Rule 6 và Rule 7. Mọi mẫu lệnh đều tương thích **Windows PowerShell 5.1**:
- Không dùng toán tử riêng của PowerShell 7 (`&&`, `||`, `??`, `?:`).
- Không viết biểu thức `(if (...) {...} else {...})` bên trong đối số hàm .NET hay giá trị hashtable — luôn gán ra biến trước.
- Luôn truyền `-Confirm:$false` cho `Remove-Item` và `-NonInteractive` khi chạy file `.ps1` để tránh treo hộp thoại xác nhận.

---

## 1. Kiểm Tra Thông Số Ổ Đĩa, Liệt Kê Ổ Cục Bộ & Quyền Administrator (Rule 1 & Rule 7)

```powershell
# Liệt kê nhanh tất cả ổ đĩa cục bộ khi người dùng chưa chỉ định ổ
Get-CimInstance -ClassName Win32_LogicalDisk | Select-Object DeviceID, VolumeName, FileSystem, DriveType,
    @{ N = 'FreeGB';  E = { [math]::Round($_.FreeSpace / 1GB, 2) } },
    @{ N = 'SizeGB';  E = { [math]::Round($_.Size / 1GB, 2) } },
    @{ N = 'FreePct'; E = { if ($_.Size -gt 0) { [math]::Round(($_.FreeSpace / $_.Size) * 100, 1) } else { 0 } } } |
    Format-Table -AutoSize

# Kiểm tra chi tiết 1 ổ đĩa mục tiêu
$driveLetter = 'F'
$disk = Get-CimInstance -ClassName Win32_LogicalDisk -Filter "DeviceID='${driveLetter}:'"
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
    [Security.Principal.WindowsBuiltInRole]::Administrator
)
$isOsDrive = ("${driveLetter}:" -ieq $env:SystemDrive)
$driveRole = if ($isOsDrive) { 'OS_DRIVE' } else { 'DATA_DRIVE' }

[PSCustomObject]@{
    DriveLetter         = $driveLetter
    VolumeName          = $disk.VolumeName
    FileSystem          = $disk.FileSystem
    DriveType           = $disk.DriveType # 2=Removable, 3=Fixed, 4=Network, 5=CD-ROM
    RecycleBinSupported = ($disk.DriveType -eq 3)
    DriveRole           = $driveRole
    FreeSpaceBytes      = [int64]$disk.FreeSpace
    FreeSpaceGB         = [math]::Round($disk.FreeSpace / 1GB, 2)
    TotalSizeGB         = [math]::Round($disk.Size / 1GB, 2)
    IsAdmin             = $isAdmin
}
```

---

## 2. Duyệt Thư Mục An Toàn Chặn `ReparsePoint` & Vùng Cấm (Rule 2 & Rule 3)

Dùng hàng đợi thủ công thay vì `Get-ChildItem -Recurse` trực tiếp lên gốc ổ để **dừng ngay tại thư mục vùng cấm, thư mục phụ thuộc nặng và `ReparsePoint`**:

```powershell
$root = "${driveLetter}:\"
$excludedRootDirs = @(
    'System Volume Information', '$Recycle.Bin', 'Windows', 'Program Files',
    'Program Files (x86)', 'ProgramData', 'WindowsApps', 'WpSystem',
    'Recovery', 'Windows.old', '$WINDOWS.~BT', '$WINDOWS.~WS', 'PerfLogs'
)
$skipHeavyDirs = @('.git', 'node_modules', 'Library', 'target', '.venv', 'venv', '__pycache__')

$queue = New-Object System.Collections.Generic.Queue[string]
$queue.Enqueue($root)
$foundMetadataJunk = New-Object System.Collections.Generic.List[string]

while ($queue.Count -gt 0) {
    $current = $queue.Dequeue()
    try {
        foreach ($dir in [System.IO.Directory]::EnumerateDirectories($current)) {
            $di = [System.IO.DirectoryInfo]$dir
            if (($di.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) { continue }
            if ($current -ieq $root -and ($excludedRootDirs -contains $di.Name)) { continue }
            if ($di.Name -ieq '__MACOSX') { $foundMetadataJunk.Add($di.FullName); continue }
            if ($skipHeavyDirs -contains $di.Name) { continue }
            $queue.Enqueue($di.FullName)
        }
        foreach ($file in [System.IO.Directory]::EnumerateFiles($current)) {
            $name = [System.IO.Path]::GetFileName($file)
            if ($name -ieq 'Thumbs.db' -or $name -ieq 'ehthumbs.db' -or $name -ieq '.DS_Store' -or $name -like '._*') {
                $foundMetadataJunk.Add($file)
            }
        }
    } catch {
        # Bỏ qua thư mục không có quyền truy cập đọc
    }
}
```

---

## 3. Đo Dung Lượng `$Recycle.Bin` Theo Đúng Ổ Đĩa Chỉ Định (Rule 3)

```powershell
$binPath = Join-Path "${driveLetter}:\" '$Recycle.Bin'
if (Test-Path -LiteralPath $binPath) {
    $files = Get-ChildItem -LiteralPath $binPath -Recurse -Force -File -ErrorAction SilentlyContinue |
        Where-Object { ($_.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -eq 0 }
    $sumBytes = ($files | Measure-Object -Property Length -Sum).Sum
    if ($null -eq $sumBytes) { $sumBytes = 0 }
    [PSCustomObject]@{
        Drive     = "${driveLetter}:"
        ItemCount = @($files).Count
        SizeMB    = [math]::Round($sumBytes / 1MB, 2)
    }
}
```

---

## 4. Xóa Vĩnh Viễn An Toàn 2 Pha (Rule 6 — Chế Độ Mặc Định `Permanent`)

Kiểm tra trước `ReparsePoint` trên toàn cây (Pha 1), sau đó:
- **Pha 2A (`ReparsePoint == 0`):** Xóa nhanh từng nhánh con bằng `Remove-Item -Recurse -Force -Confirm:$false` + fallback có kiểm soát sang `\\?\` khi gặp `MAX_PATH >= 260`.
- **Pha 2B (`ReparsePoint > 0`):** Chuyển sang duyệt xóa từng mục từ cấp lá lên gốc (`leaf-to-root`) bằng `[IO.File]::Delete` / `[IO.Directory]::Delete($dir, $false)`, bỏ qua tuyệt đối mọi `ReparsePoint`.

```powershell
function Remove-DirectoryPermanentSafe {
    param(
        [Parameter(Mandatory)][string]$TargetPath,
        [Parameter(Mandatory)][string]$ExpectedDriveLetter,
        [switch]$KeepRootDir
    )
    $ConfirmPreference = 'None'
    $full = [System.IO.Path]::GetFullPath($TargetPath)
    if ($full -notlike "${ExpectedDriveLetter}:\*") { return [PSCustomObject]@{ Status = 'BLOCKED_WRONG_DRIVE' } }
    if (-not (Test-Path -LiteralPath $full)) { return [PSCustomObject]@{ Status = 'NOT_FOUND' } }

    $rootItem = Get-Item -LiteralPath $full -Force -ErrorAction Stop
    if (($rootItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
        return [PSCustomObject]@{ Status = 'BLOCKED_REPARSE_POINT' }
    }

    # Xử lý tệp đơn lẻ
    if (-not ($rootItem -is [System.IO.DirectoryInfo])) {
        try {
            $delTarget = if ($full.Length -ge 260) { 'Microsoft.PowerShell.Core\FileSystem::\\?\' + $full } else { $full }
            Remove-Item -LiteralPath $delTarget -Force -Confirm:$false -ErrorAction Stop
            return [PSCustomObject]@{ Status = 'DELETED'; Succeeded = 1; Locked = 0; Errors = 0 }
        } catch {
            return [PSCustomObject]@{ Status = 'ERROR'; Succeeded = 0; Locked = 1; Errors = 1; Message = $_.Exception.Message }
        }
    }

    # Pha 1: Quét kiểm tra ReparsePoint toàn cây trước khi xóa
    $reparseCount = 0
    $dirOrder = New-Object System.Collections.Generic.List[string]
    $q = New-Object System.Collections.Generic.Queue[string]
    $q.Enqueue($full)
    while ($q.Count -gt 0) {
        $cur = $q.Dequeue()
        $dirOrder.Add($cur)
        $enumCur = if ($cur.Length -ge 248) { "\\?\$cur" } else { $cur }
        try {
            foreach ($sd in [System.IO.Directory]::EnumerateDirectories($enumCur)) {
                $cleanD = if ($sd.StartsWith('\\?\')) { $sd.Substring(4) } else { $sd }
                $ioD = if ($cleanD.Length -ge 248) { "\\?\$cleanD" } else { $cleanD }
                $attr = [System.IO.File]::GetAttributes($ioD)
                if (($attr -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) { $reparseCount++; continue }
                $q.Enqueue($cleanD)
            }
            foreach ($f in [System.IO.Directory]::EnumerateFiles($enumCur)) {
                $cleanF = if ($f.StartsWith('\\?\')) { $f.Substring(4) } else { $f }
                $ioF = if ($cleanF.Length -ge 248) { "\\?\$cleanF" } else { $cleanF }
                $attr = [System.IO.File]::GetAttributes($ioF)
                if (($attr -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) { $reparseCount++ }
            }
        } catch {}
    }

    $ok = 0; $locked = 0; $longHandled = 0; $err = 0

    if ($reparseCount -eq 0) {
        # Pha 2A: Sạch 0 ReparsePoint -> xóa nhanh từng nhánh con cấp 1
        foreach ($child in (Get-ChildItem -LiteralPath $full -Force -ErrorAction SilentlyContinue)) {
            try {
                Remove-Item -LiteralPath $child.FullName -Recurse -Force -Confirm:$false -ErrorAction Stop
                $ok++
            } catch {
                $msg = $_.Exception.Message
                if ($msg -match 'too long|260|248|fully qualified file name' -and ($child -is [System.IO.DirectoryInfo])) {
                    $psLong = 'Microsoft.PowerShell.Core\FileSystem::\\?\' + $child.FullName
                    try {
                        Remove-Item -LiteralPath $psLong -Recurse -Force -Confirm:$false -ErrorAction Stop
                        $ok++; $longHandled++
                    } catch {
                        & cmd.exe /c "rd /s /q `"\\?\$($child.FullName)`"" 2>&1 | Out-Null
                        if (-not (Test-Path -LiteralPath $child.FullName)) { $ok++; $longHandled++ } else { $err++ }
                    }
                } elseif ($msg -match 'being used|in use|access.*denied') {
                    $locked++
                } else {
                    $err++
                }
            }
        }
        if (-not $KeepRootDir) {
            try { Remove-Item -LiteralPath $full -Force -Confirm:$false -ErrorAction Stop } catch {}
        }
    } else {
        # Pha 2B: Có ReparsePoint -> duyệt xóa an toàn từng mục từ lá lên gốc
        foreach ($cur in $dirOrder) {
            $enumCur = if ($cur.Length -ge 248) { "\\?\$cur" } else { $cur }
            try {
                foreach ($f in [System.IO.Directory]::EnumerateFiles($enumCur)) {
                    $cleanF = if ($f.StartsWith('\\?\')) { $f.Substring(4) } else { $f }
                    $ioF = if ($cleanF.Length -ge 248) { "\\?\$cleanF" } else { $cleanF }
                    try {
                        $attr = [System.IO.File]::GetAttributes($ioF)
                        if (($attr -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) { continue }
                        if (($attr -band [System.IO.FileAttributes]::ReadOnly) -ne 0) {
                            [System.IO.File]::SetAttributes($ioF, ($attr -band (-bnot [System.IO.FileAttributes]::ReadOnly)))
                        }
                        [System.IO.File]::Delete($ioF)
                        $ok++
                    } catch { $locked++ }
                }
            } catch {}
        }
        $minIdx = if ($KeepRootDir) { 1 } else { 0 }
        for ($i = $dirOrder.Count - 1; $i -ge $minIdx; $i--) {
            $ioDir = if ($dirOrder[$i].Length -ge 248) { "\\?\$($dirOrder[$i])" } else { $dirOrder[$i] }
            try { [System.IO.Directory]::Delete($ioDir, $false) } catch {}
        }
    }

    [PSCustomObject]@{
        Status          = 'DONE'
        Path            = $full
        StillExists     = (Test-Path -LiteralPath $full)
        Succeeded       = $ok
        LongPathHandled = $longHandled
        ReparseSkipped  = $reparseCount
        Locked          = $locked
        Errors          = $err
    }
}
```

---

## 4b. Chuyển Tệp/Thư Mục Vào Thùng Rác An Toàn (Rule 6 — Chế Độ Tùy Chọn `--recycle-bin`)

```powershell
Add-Type -AssemblyName Microsoft.VisualBasic -ErrorAction Stop

function Send-PathToRecycleBinSafe {
    param(
        [Parameter(Mandatory)][string]$TargetPath,
        [Parameter(Mandatory)][string]$ExpectedDriveLetter
    )
    $full = [System.IO.Path]::GetFullPath($TargetPath)
    if ($full -notlike "${ExpectedDriveLetter}:\*") { return 'BLOCKED_WRONG_DRIVE' }
    if ($full.Length -ge 260) { return 'SKIPPED_MAX_PATH' }
    if (-not (Test-Path -LiteralPath $full)) { return 'NOT_FOUND' }

    $item = Get-Item -LiteralPath $full -Force -ErrorAction Stop
    if (($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
        return 'BLOCKED_REPARSE_POINT'
    }

    $ui  = [Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs
    $opt = [Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin

    try {
        if ($item -is [System.IO.DirectoryInfo]) {
            [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteDirectory($full, $ui, $opt)
        } else {
            [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($full, $ui, $opt)
        }
        return 'RECYCLED'
    } catch {
        return "SKIPPED_LOCKED_OR_ERROR: $($_.Exception.Message)"
    }
}
```

---

## 5. Lệnh Công Cụ Chuẩn Microsoft & Xả Thùng Rác Có Đối Chiếu (Rule 6)

```powershell
# 1. Xả Thùng rác của ĐÚNG ổ đĩa chỉ định (TUYỆT ĐỐI không bỏ -DriveLetter)
#    và đối chiếu qua Shell.Application để tránh báo lỗi giả khi sót tệp $I* mồ côi
$clearWarning = ''
try {
    Clear-RecycleBin -DriveLetter $driveLetter -Force -ErrorAction Stop
} catch {
    $clearWarning = $_.Exception.Message
}
$shell = New-Object -ComObject Shell.Application
$rb = $shell.NameSpace(10)
$remainingShellItems = @($rb.Items() | Where-Object {
    $loc = $rb.GetDetailsOf($_, 1)
    ($loc -like "${driveLetter}:\*") -or ($loc -ieq "${driveLetter}:")
}).Count

# 2. Dọn Delivery Optimization Cache (OS_DRIVE — chỉ khi được duyệt)
Delete-DeliveryOptimizationCache -Force

# 3. Dọn Windows Update Download Cache (OS_DRIVE + Admin — chỉ khi được duyệt, luôn bật lại wuauserv)
$wuDownload = Join-Path $env:SystemDrive 'Windows\SoftwareDistribution\Download'
try {
    Stop-Service -Name wuauserv -Force -ErrorAction Stop
    Get-ChildItem -LiteralPath $wuDownload -Force -ErrorAction SilentlyContinue | ForEach-Object {
        if (($_.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -eq 0) {
            try { Remove-Item -LiteralPath $_.FullName -Recurse -Force -Confirm:$false -ErrorAction Stop } catch {}
        }
    }
} finally {
    Start-Service -Name wuauserv -ErrorAction SilentlyContinue
}

# 4. Phân tích & dọn WinSxS (OS_DRIVE + Admin — chỉ khi được duyệt, KHÔNG tự thêm /ResetBase)
Dism.exe /Online /Cleanup-Image /AnalyzeComponentStore
Dism.exe /Online /Cleanup-Image /StartComponentCleanup
```

---

## 6. Quét Đọc-Chỉ Mục `.gitignore` Kèm Khử Trùng Lặp Cha/Con (Rule 4)

Chỉ dùng Git ở chế độ **đọc-chỉ** (bật UTF-8 cho PowerShell 5.1, tuyệt đối không dùng `git clean -fdX`). Bổ sung bước **khử trùng lặp đường dẫn cha/con** khi `.gitignore` dùng mẫu phủ định (`output/*` + `!output/.gitkeep`):

```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$sensitiveSegmentRegex = '(?i)^(\.env(\..+)?|.*\.env|.*secret.*|.*credential.*|service-account.*\.json|google-services\.json|GoogleService-Info\.plist|appsettings\.(Development|Local)\.json|local\.(settings\.json|properties)|id_(rsa|ed25519).*|\.vscode|\.idea|.*\.(pem|key|p12|pfx|jks|keystore|crt|cer|sqlite|sqlite3|db|mdb|accdb|mdf|ldf|bak|suo|user|lic|license))$'

function Remove-AncestorOverlaps {
    param([string[]]$RelativePaths)
    $normalized = New-Object System.Collections.Generic.List[string]
    foreach ($p in $RelativePaths) {
        if ([string]::IsNullOrWhiteSpace($p)) { continue }
        $w = ($p.TrimEnd('/', '\')) -replace '/', '\'
        if ($w.Length -gt 0) { $normalized.Add($w) }
    }
    $unique = @($normalized | Sort-Object -Unique)
    $result = New-Object System.Collections.Generic.List[string]
    foreach ($cand in $unique) {
        $prefix = $cand + '\'
        $hasChild = $false
        foreach ($other in $unique) {
            if ($other.StartsWith($prefix, [System.StringComparison]::OrdinalIgnoreCase)) {
                $hasChild = $true
                break
            }
        }
        if (-not $hasChild) { $result.Add($cand) }
    }
    return $result
}

function Get-GitIgnoredCandidatesSafe {
    param([Parameter(Mandatory)][string]$RepoRoot)

    $ignoredRaw = & git -C $RepoRoot -c core.quotepath=false ls-files --others --ignored --exclude-standard --directory 2>$null
    if ($LASTEXITCODE -ne 0) { return $null } # Bỏ qua repo lỗi hoặc dubious ownership

    $ignoredRel = Remove-AncestorOverlaps -RelativePaths $ignoredRaw

    $lastCommit = (& git -C $RepoRoot log -1 --format=%cs 2>$null)
    $indexPath  = Join-Path $RepoRoot '.git\index'
    $indexDate  = if (Test-Path -LiteralPath $indexPath) { (Get-Item -LiteralPath $indexPath -Force).LastWriteTime.ToString('yyyy-MM-dd') } else { $null }
    $lastActive = @($lastCommit, $indexDate) | Where-Object { $_ } | Sort-Object -Descending | Select-Object -First 1

    $protected  = New-Object System.Collections.Generic.List[string]
    $candidates = New-Object System.Collections.Generic.List[string]

    foreach ($winRel in $ignoredRel) {
        $parts = $winRel -split '\\'
        $isSensitive = $false
        foreach ($seg in $parts) {
            if ($seg -match $sensitiveSegmentRegex) { $isSensitive = $true; break }
        }
        if ($isSensitive) {
            $protected.Add($winRel)
            continue
        }
        $candidates.Add((Join-Path $RepoRoot $winRel))
    }

    [PSCustomObject]@{
        RepoRoot     = $RepoRoot
        LastActivity = $lastActive
        Candidates   = $candidates
        Protected    = $protected
    }
}
```

---

## 7. Quét Phân Bổ Dung Lượng Top Thư Mục Còn Lại Trên Ổ (Rule 7)

Chạy chỉ-đọc sau khi dọn xong để báo cáo ngay toàn cảnh dung lượng còn lại trên `<DriveLetter>:\`:

```powershell
function Get-TopLevelDiskUsageSafe {
    param(
        [Parameter(Mandatory)][string]$DriveLetter,
        [int]$TopCount = 10
    )
    $root = "${DriveLetter}:\"
    $skip = @('System Volume Information', '$RECYCLE.BIN', '$Recycle.Bin')
    $rows = New-Object System.Collections.Generic.List[object]

    foreach ($d in (Get-ChildItem -LiteralPath $root -Directory -Force -ErrorAction SilentlyContinue)) {
        if (($d.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) { continue }
        if ($skip -contains $d.Name) { continue }
        $bytes = [int64]0
        $q = New-Object System.Collections.Generic.Queue[string]
        $q.Enqueue($d.FullName)
        while ($q.Count -gt 0) {
            $cur = $q.Dequeue()
            try {
                foreach ($sd in [System.IO.Directory]::EnumerateDirectories($cur)) {
                    $di = [System.IO.DirectoryInfo]$sd
                    if (($di.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -eq 0) { $q.Enqueue($di.FullName) }
                }
                foreach ($f in [System.IO.Directory]::EnumerateFiles($cur)) {
                    $fi = [System.IO.FileInfo]$f
                    if (($fi.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -eq 0) { $bytes += $fi.Length }
                }
            } catch {}
        }
        $hasGit = Test-Path -LiteralPath (Join-Path $d.FullName '.git')
        $rows.Add([PSCustomObject]@{
            Folder = $d.FullName
            Bytes  = $bytes
            SizeGB = [math]::Round($bytes / 1GB, 2)
            SizeMB = [math]::Round($bytes / 1MB, 2)
            HasGit = $hasGit
        })
    }

    return ($rows | Sort-Object -Property Bytes -Descending | Select-Object -First $TopCount)
}
```
