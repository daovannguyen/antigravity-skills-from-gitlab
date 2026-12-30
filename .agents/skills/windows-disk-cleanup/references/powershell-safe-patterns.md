# Mẫu Lệnh PowerShell 5.1+ & Git An Toàn Cho Dọn Dẹp Ổ Đĩa Windows

Tài liệu tham khảo cho agent khi tự sinh lệnh trong Rule 1, Rule 3, Rule 4, Rule 6 và Rule 7. Mọi mẫu lệnh đều tương thích **Windows PowerShell 5.1** (không dùng toán tử riêng của PowerShell 7 như `&&`, `??`, `?:`).

---

## 1. Kiểm Tra Thông Số Ổ Đĩa & Quyền Administrator (Rule 1 & Rule 7)

```powershell
$driveLetter = 'D'
$disk = Get-CimInstance -ClassName Win32_LogicalDisk -Filter "DeviceID='${driveLetter}:'"
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
    [Security.Principal.WindowsBuiltInRole]::Administrator
)
$isOsDrive = ("${driveLetter}:" -ieq $env:SystemDrive)

[PSCustomObject]@{
    DriveLetter         = $driveLetter
    VolumeName          = $disk.VolumeName
    FileSystem          = $disk.FileSystem
    DriveType           = $disk.DriveType # 2=Removable, 3=Fixed, 4=Network, 5=CD-ROM
    RecycleBinSupported = ($disk.DriveType -eq 3)
    DriveRole           = if ($isOsDrive) { 'OS_DRIVE' } else { 'DATA_DRIVE' }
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
    'Recovery', 'Windows.old', '$WINDOWS.~BT', '$WINDOWS.~WS'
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

## 4. Chuyển Tệp/Thư Mục Vào Thùng Rác An Toàn (Rule 6 — Chế Độ Mặc Định)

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

## 5. Lệnh Công Cụ Chuẩn Microsoft (Rule 6 — Chỉ Khi Đã Duyệt)

```powershell
# 1. Xả Thùng rác của ĐÚNG ổ đĩa chỉ định (TUYỆT ĐỐI không bỏ -DriveLetter)
Clear-RecycleBin -DriveLetter $driveLetter -Force -ErrorAction Stop

# 2. Dọn Delivery Optimization Cache (OS_DRIVE)
Delete-DeliveryOptimizationCache -Force

# 3. Dọn Windows Update Download Cache (OS_DRIVE + Admin, luôn bật lại wuauserv)
$wuDownload = Join-Path $env:SystemDrive 'Windows\SoftwareDistribution\Download'
try {
    Stop-Service -Name wuauserv -Force -ErrorAction Stop
    Get-ChildItem -LiteralPath $wuDownload -Force -ErrorAction SilentlyContinue | ForEach-Object {
        if (($_.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -eq 0) {
            try { Remove-Item -LiteralPath $_.FullName -Recurse -Force -ErrorAction Stop } catch {}
        }
    }
} finally {
    Start-Service -Name wuauserv -ErrorAction SilentlyContinue
}

# 4. Phân tích & dọn WinSxS (OS_DRIVE + Admin, KHÔNG tự thêm /ResetBase)
Dism.exe /Online /Cleanup-Image /AnalyzeComponentStore
Dism.exe /Online /Cleanup-Image /StartComponentCleanup
```

---

## 6. Quét Đọc-Chỉ Mục `.gitignore` & Ngày Hoạt Động Repo Git (Rule 4)

Chỉ dùng Git ở chế độ **đọc-chỉ** (bật UTF-8 cho PowerShell 5.1, tuyệt đối không dùng `git clean -fdX`):

```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$sensitiveRegex = '(?i)(^|\\)(\.env(\..+)?|.*\.env|.*secret.*|.*credential.*|service-account.*\.json|google-services\.json|GoogleService-Info\.plist|appsettings\.(Development|Local)\.json|local\.(settings\.json|properties)|id_(rsa|ed25519).*|\.vscode|\.idea|.*\.(pem|key|p12|pfx|jks|keystore|crt|cer|sqlite|sqlite3|db|mdb|accdb|mdf|ldf|bak|suo|user|lic|license))(\\|/)?$'

function Get-GitIgnoredCandidatesSafe {
    param([Parameter(Mandatory)][string]$RepoRoot)

    $ignoredRel = & git -C $RepoRoot -c core.quotepath=false ls-files --others --ignored --exclude-standard --directory 2>$null
    if ($LASTEXITCODE -ne 0) { return $null } # Bỏ qua repo lỗi hoặc dubious ownership

    $lastCommit = (& git -C $RepoRoot log -1 --format=%cs 2>$null)
    $indexPath  = Join-Path $RepoRoot '.git\index'
    $indexDate  = if (Test-Path -LiteralPath $indexPath) { (Get-Item -LiteralPath $indexPath -Force).LastWriteTime.ToString('yyyy-MM-dd') } else { $null }
    $lastActive = @($lastCommit, $indexDate) | Where-Object { $_ } | Sort-Object -Descending | Select-Object -First 1

    $protected = New-Object System.Collections.Generic.List[string]
    $candidates = New-Object System.Collections.Generic.List[string]

    foreach ($rel in $ignoredRel) {
        if ([string]::IsNullOrWhiteSpace($rel)) { continue }
        $winRel = ($rel.TrimEnd('/')) -replace '/', '\'
        if ($winRel -match $sensitiveRegex) {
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
