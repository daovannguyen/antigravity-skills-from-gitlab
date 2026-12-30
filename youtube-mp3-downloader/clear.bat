@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"

echo ==================================================
echo   YouTube MP3 Downloader - Don dep du lieu tam
echo ==================================================
echo.
echo Se XOA:
echo   - Toan bo file trong thu muc .\output
echo   - File log va file tam (*.log, *.tmp, *.part)
echo   - Thu muc cache Python (.\__pycache__)
echo.
echo Se GIU NGUYEN:
echo   - Toan bo ma nguon (*.py, *.bat, requirements.txt, README.md, .gitignore)
echo   - File danh sach link (links.txt)
echo   - Moi truong ao (.venv)
echo.

set "CONFIRM="
set /p "CONFIRM=Ban co chac chan muon xoa du lieu tai ve va cache tam khong? (Y/N): "
if /i not "%CONFIRM%"=="Y" (
    echo.
    echo Da huy thao tac don dep. Khong co file nao bi xoa.
    pause
    exit /b 0
)

echo.
if exist ".\output" (
    echo Dang don sach thu muc .\output ...
    rmdir /s /q ".\output"
    mkdir ".\output" >nul 2>&1
) else (
    echo Thu muc .\output chua ton tai, bo qua.
)

if exist ".\__pycache__" (
    echo Dang xoa .\__pycache__ ...
    rmdir /s /q ".\__pycache__"
)

for %%F in (*.log *.tmp *.part) do (
    if exist "%%F" (
        echo Dang xoa %%F ...
        del /f /q "%%F"
    )
)

echo.
echo [HOAN TAT] Da don sach du lieu tai ve va cache tam an toan.
pause
endlocal
