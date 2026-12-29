<#
.SYNOPSIS
    Khởi động nhanh hệ thống Quản lý học sinh SE104 (hỗ trợ cả Docker và máy không có Docker).
.DESCRIPTION
    Tự động:
      1. Tạo tệp .env từ .env.example nếu chưa có (tự sinh JWT_SECRET và mật khẩu local an toàn).
      2. Tự tạo server\.venv và cài thư viện từ requirements-lock.txt nếu chưa có.
      3. Kiểm tra PostgreSQL theo cổng trong .env (mặc định 5544):
         - Nếu dùng Docker (và không truyền -NoDocker): chạy 'docker compose up -d db'.
         - Nếu không có Docker / Docker chưa bật / truyền -NoDocker: tự tìm PostgreSQL cài sẵn
           trên Windows (initdb + pg_ctl vào .local\pgdata, không cần quyền Administrator).
      4. Chạy Alembic migration + nạp dữ liệu demo idempotent qua server/scripts/setup_demo.py.
      5. Khởi chạy song song Frontend (http://127.0.0.1:5173) và Backend (http://127.0.0.1:8104).
#>
[CmdletBinding()]
param(
    [switch]$NoDocker,
    [switch]$ResetDemo,
    [switch]$PrepareOnly,
    [switch]$NoBrowser
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$ServerDir = Join-Path $ProjectRoot "server"
$ClientDir = Join-Path $ProjectRoot "client"
$EnvPath = Join-Path $ProjectRoot ".env"
$EnvExamplePath = Join-Path $ProjectRoot ".env.example"
$script:StartedLocalPg = $false
$script:StartedPgCtl = $null
$script:StartedPgData = $null

Set-Location $ProjectRoot

function New-RandomHex {
    param([int]$ByteCount = 24)
    $bytes = New-Object byte[] $ByteCount
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try {
        $rng.GetBytes($bytes)
    } finally {
        $rng.Dispose()
    }
    return -join ($bytes | ForEach-Object { $_.ToString("x2") })
}

function Ensure-EnvFile {
    if (Test-Path $EnvPath) {
        return
    }
    if (-not (Test-Path $EnvExamplePath)) {
        throw "Thiếu cả .env lẫn .env.example tại thư mục gốc."
    }
    Write-Host "[0/4] Chưa có tệp .env — tự động tạo từ .env.example cho môi trường local..." -ForegroundColor Yellow
    $dbPass = "school_" + (New-RandomHex -ByteCount 8)
    $jwtSecret = New-RandomHex -ByteCount 24
    $content = Get-Content -Path $EnvExamplePath -Raw -Encoding UTF8
    $content = $content.Replace("REPLACE_WITH_DATABASE_PASSWORD", $dbPass)
    $content = $content.Replace("REPLACE_WITH_RANDOM_SECRET_AT_LEAST_32_CHARACTERS", $jwtSecret)
    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText($EnvPath, $content, $utf8NoBom)
    Write-Host "[0/4] Đã tạo tệp .env mới thành công." -ForegroundColor Green
}

function Read-DatabaseConfig {
    $cfg = @{
        Host     = "127.0.0.1"
        Port     = 5544
        User     = "school"
        Password = ""
        Database = "school"
    }
    foreach ($line in Get-Content -Path $EnvPath -Encoding UTF8) {
        $trimmed = $line.Trim()
        if ($trimmed -and -not $trimmed.StartsWith("#") -and $trimmed.StartsWith("DATABASE_URL=")) {
            $rawUrl = $trimmed.Substring("DATABASE_URL=".Length).Trim().Trim('"').Trim("'")
            if ($rawUrl -match '^postgresql(?:\+[^:]+)?://([^:@]+):([^@]*)@([^:/]+):(\d+)/([^?]+)') {
                $cfg.User = [System.Uri]::UnescapeDataString($Matches[1])
                $cfg.Password = [System.Uri]::UnescapeDataString($Matches[2])
                $cfg.Host = $Matches[3]
                $cfg.Port = [int]$Matches[4]
                $cfg.Database = $Matches[5]
            }
            break
        }
    }
    return $cfg
}

function Test-TcpPort {
    param(
        [string]$HostName = "127.0.0.1",
        [int]$Port
    )
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $async = $client.BeginConnect($HostName, $Port, $null, $null)
        if ($async.AsyncWaitHandle.WaitOne(500, $false)) {
            $client.EndConnect($async)
            return $true
        }
        return $false
    } catch {
        return $false
    } finally {
        $client.Dispose()
    }
}

function Resolve-BasePython {
    $pyLauncher = Get-Command py -ErrorAction SilentlyContinue
    if ($pyLauncher) {
        & $pyLauncher.Source -3.13 -c "import sys; print(sys.executable)" 2>$null | ForEach-Object {
            if ($_ -and (Test-Path $_.Trim())) {
                return $_.Trim()
            }
        }
    }
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd) {
        return $cmd.Source
    }
    throw "Không tìm thấy Python 3.13. Hãy cài Python 3.13 và bật 'Add python.exe to PATH'."
}

function Ensure-BackendPython {
    $venvPython = Join-Path $ServerDir ".venv\Scripts\python.exe"
    if (Test-Path $venvPython) {
        return $venvPython
    }
    $basePython = Resolve-BasePython
    Write-Host "[1/4] Chưa có server\.venv — đang tự khởi tạo môi trường ảo Python..." -ForegroundColor Yellow
    & $basePython -m venv (Join-Path $ServerDir ".venv")
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $venvPython)) {
        throw "Không thể tạo môi trường ảo tại server\.venv."
    }

    $lockFile = Join-Path $ServerDir "requirements-lock.txt"
    Write-Host "[1/4] Đang cài đặt thư viện Backend (chỉ chạy lần đầu)..." -ForegroundColor Yellow
    Push-Location $ServerDir
    try {
        if (Test-Path $lockFile) {
            & $venvPython -m pip install -r $lockFile
        } else {
            & $venvPython -m pip install -e .
        }
        if ($LASTEXITCODE -ne 0) {
            throw "Cài đặt thư viện Backend thất bại."
        }
    } finally {
        Pop-Location
    }
    return $venvPython
}

function Resolve-NodeExe {
    $cmd = Get-Command node -ErrorAction SilentlyContinue
    if ($cmd) {
        return $cmd.Source
    }
    throw "Không tìm thấy Node.js trên PATH để chạy máy chủ Frontend (https://nodejs.org/)."
}

function Find-LocalPostgresBin {
    $pgCtlCmd = Get-Command pg_ctl -ErrorAction SilentlyContinue
    if ($pgCtlCmd) {
        $binDir = Split-Path -Parent $pgCtlCmd.Source
        if (Test-Path (Join-Path $binDir "initdb.exe")) {
            return $binDir
        }
    }

    $roots = @($env:ProgramFiles, ${env:ProgramFiles(x86)}) | Where-Object { $_ }
    $candidates = @()
    foreach ($root in $roots) {
        $pgRoot = Join-Path $root "PostgreSQL"
        if (Test-Path $pgRoot) {
            $dirs = Get-ChildItem -Path $pgRoot -Directory -ErrorAction SilentlyContinue | Sort-Object {
                $ver = 0
                if ([int]::TryParse($_.Name, [ref]$ver)) { $ver } else { 0 }
            } -Descending
            foreach ($d in $dirs) {
                $binDir = Join-Path $d.FullName "bin"
                if ((Test-Path (Join-Path $binDir "pg_ctl.exe")) -and (Test-Path (Join-Path $binDir "initdb.exe"))) {
                    $candidates += $binDir
                }
            }
        }
    }
    return $candidates | Select-Object -First 1
}

function Test-DockerReady {
    $dockerCmd = Get-Command docker -ErrorAction SilentlyContinue
    if (-not $dockerCmd) {
        return $false
    }
    & $dockerCmd.Source info *> $null
    return ($LASTEXITCODE -eq 0)
}

function Start-LocalPostgresCluster {
    param([hashtable]$DbConfig)

    $pgBin = Find-LocalPostgresBin
    if (-not $pgBin) {
        throw @(
            "Không tìm thấy PostgreSQL cài sẵn trên máy (và không sử dụng Docker).",
            "Hãy thực hiện một trong hai cách sau rồi chạy lại:",
            "  - Cách 1 (Không dùng Docker): Cài đặt PostgreSQL 18 tại https://www.postgresql.org/download/windows/ rồi mở lại run_app_no_docker.bat.",
            "  - Cách 2 (Dùng Docker): Cài và khởi động Docker Desktop rồi mở lại run_app.bat."
        ) -join [Environment]::NewLine
    }

    $pgCtl = Join-Path $pgBin "pg_ctl.exe"
    $initdb = Join-Path $pgBin "initdb.exe"
    $pgData = if ($env:PGDATA) { $env:PGDATA } else { Join-Path $ProjectRoot ".local\pgdata" }
    $pgLog = Join-Path (Split-Path -Parent $pgData) "postgres.log"

    if (-not (Test-Path (Join-Path $pgData "PG_VERSION"))) {
        Write-Host "[2/4] Khởi tạo cụm PostgreSQL cục bộ (không cần Docker) tại $pgData..." -ForegroundColor Yellow
        $parentDir = Split-Path -Parent $pgData
        if (-not (Test-Path $parentDir)) {
            New-Item -ItemType Directory -Path $parentDir -Force | Out-Null
        }
        $pwFile = Join-Path $parentDir ".pgpass_init.tmp"
        $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
        [System.IO.File]::WriteAllText($pwFile, $DbConfig.Password, $utf8NoBom)
        try {
            & $initdb -D $pgData -U $DbConfig.User --pwfile="$pwFile" -E UTF8 --auth=scram-sha-256 --no-locale
            if ($LASTEXITCODE -ne 0) {
                throw "Khởi tạo cụm PostgreSQL cục bộ bằng initdb thất bại."
            }
        } finally {
            if (Test-Path $pwFile) {
                Remove-Item -Path $pwFile -Force -ErrorAction SilentlyContinue
            }
        }
    }

    Write-Host "[2/4] Đang khởi động PostgreSQL cục bộ ($pgBin) tại $($DbConfig.Host):$($DbConfig.Port)..." -ForegroundColor Yellow
    & $pgCtl -D $pgData -l $pgLog -o "-p $($DbConfig.Port) -h $($DbConfig.Host)" start
    if ($LASTEXITCODE -ne 0) {
        throw "Không thể khởi động PostgreSQL cục bộ. Kiểm tra log tại: $pgLog"
    }
    $script:StartedLocalPg = $true
    $script:StartedPgCtl = $pgCtl
    $script:StartedPgData = $pgData
}

function Start-PostgresIfNeeded {
    param([hashtable]$DbConfig)

    if (Test-TcpPort -HostName $DbConfig.Host -Port $DbConfig.Port) {
        Write-Host "[2/4] PostgreSQL tại $($DbConfig.Host):$($DbConfig.Port) đang hoạt động." -ForegroundColor Green
        return
    }

    Write-Host "[2/4] PostgreSQL tại $($DbConfig.Host):$($DbConfig.Port) chưa chạy, đang tự động khởi động..." -ForegroundColor Yellow

    if (-not $NoDocker -and (Test-DockerReady)) {
        Write-Host "[2/4] Phát hiện Docker đang chạy — khởi động container PostgreSQL qua docker compose..." -ForegroundColor Cyan
        docker compose up -d db
        if ($LASTEXITCODE -ne 0) {
            Write-Host "[2/4] docker compose thất bại — chuyển sang chế độ PostgreSQL cài trực tiếp..." -ForegroundColor Yellow
            Start-LocalPostgresCluster -DbConfig $DbConfig
        }
    } else {
        if (-not $NoDocker) {
            Write-Host "[2/4] Không có Docker (hoặc Docker Desktop chưa bật) — tự động dùng PostgreSQL cục bộ." -ForegroundColor Cyan
        }
        Start-LocalPostgresCluster -DbConfig $DbConfig
    }

    for ($i = 0; $i -lt 30; $i++) {
        if (Test-TcpPort -HostName $DbConfig.Host -Port $DbConfig.Port) {
            Write-Host "[2/4] PostgreSQL đã sẵn sàng tại $($DbConfig.Host):$($DbConfig.Port)." -ForegroundColor Green
            return
        }
        Start-Sleep -Milliseconds 500
    }
    throw "PostgreSQL không phản hồi trên $($DbConfig.Host):$($DbConfig.Port) sau thời gian chờ."
}

function Stop-LocalPostgresIfStarted {
    if ($script:StartedLocalPg -and $script:StartedPgCtl -and $script:StartedPgData) {
        Write-Host "Đang dừng PostgreSQL cục bộ (.local\pgdata)..." -ForegroundColor Cyan
        & $script:StartedPgCtl -D $script:StartedPgData -m fast stop *> $null
    }
}

Ensure-EnvFile
$DbConfig = Read-DatabaseConfig
$PythonExe = Ensure-BackendPython
Write-Host "[1/4] Python Backend: $PythonExe" -ForegroundColor Cyan

Start-PostgresIfNeeded -DbConfig $DbConfig

try {
    Write-Host "[3/4] Chạy Alembic migration và chuẩn bị dữ liệu demo..." -ForegroundColor Cyan
    Push-Location $ServerDir
    try {
        $seedArgs = @("-X", "utf8", "-m", "scripts.setup_demo")
        if ($ResetDemo) {
            $seedArgs += "--reset"
        }
        & $PythonExe @seedArgs
        if ($LASTEXITCODE -ne 0) {
            throw "Chuẩn bị dữ liệu demo thất bại."
        }
    } finally {
        Pop-Location
    }

    if ($PrepareOnly) {
        Write-Host "Hoàn tất chuẩn bị môi trường (-PrepareOnly)." -ForegroundColor Green
        exit 0
    }

    $NodeExe = Resolve-NodeExe
    Write-Host "[4/4] Khởi chạy Frontend (http://127.0.0.1:5173) và Backend (http://127.0.0.1:8104)..." -ForegroundColor Green
    Write-Host "      Nhấn Ctrl+C tại cửa sổ này để dừng toàn bộ ứng dụng." -ForegroundColor DarkGray

    $frontendProc = Start-Process -FilePath $NodeExe `
        -ArgumentList @("dev-server.mjs") `
        -WorkingDirectory $ClientDir `
        -PassThru

    if (-not $NoBrowser) {
        Start-Process "http://127.0.0.1:5173"
    }

    Push-Location $ServerDir
    try {
        & $PythonExe -m uvicorn app.main:app --host 127.0.0.1 --port 8104
    } finally {
        Pop-Location
        if ($frontendProc -and -not $frontendProc.HasExited) {
            Stop-Process -Id $frontendProc.Id -Force -ErrorAction SilentlyContinue
        }
    }
} finally {
    if (-not $PrepareOnly) {
        Stop-LocalPostgresIfStarted
    }
}
