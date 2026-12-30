@echo off
setlocal
chcp 65001 >nul

set "TARGET_DIR=%~dp0downloads"

echo ============================================================
echo   DON SACH DU LIEU TAI VE - YOUTUBE BATCH DOWNLOADER
echo ============================================================
echo Thu muc muc tieu: "%TARGET_DIR%"
echo (Chi xoa video da tai, failed_links.txt va tep tam trong thu muc nay.
echo  Ma nguon va tep cau hinh se KHONG bi anh huong.)
echo.

if not exist "%TARGET_DIR%" (
    echo [THONG BAO] Thu muc mac dinh chua ton tai hoac da trong.
    echo.
    pause
    exit /b 0
)

dir /b "%TARGET_DIR%" | findstr . >nul
if errorlevel 1 (
    echo [THONG BAO] Thu muc "%TARGET_DIR%" hien dang trong, khong co gi de xoa.
    echo.
    pause
    exit /b 0
)

choice /C YN /N /M "Ban co chac chan muon xoa TOAN BO du lieu trong thu muc tren? [Y/N]: "
if errorlevel 2 (
    echo.
    echo [DA HUY] Khong co tep nao bi xoa.
    echo.
    pause
    exit /b 0
)

echo.
echo Dang xoa du lieu trong "%TARGET_DIR%"...
rmdir /s /q "%TARGET_DIR%"
mkdir "%TARGET_DIR%"

if exist "%TARGET_DIR%" (
    echo [HOAN TAT] Da xoa sach toan bo du lieu va tao lai thu muc downloads trong.
) else (
    echo [LOI] Khong the xoa hoac tao lai thu muc. Hay kiem tra xem co video nao dang mo hay khong.
)

echo.
pause
endlocal
