@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo ==============================================
echo   DON DEP CHUONG TRINH - YouTube Link Extractor
echo ==============================================
echo.

if exist ".venv" (
    echo - Dang xoa moi truong ao .venv...
    rmdir /s /q ".venv"
) else (
    echo - Khong co thu muc .venv.
)

for /d /r %%d in (__pycache__) do (
    if exist "%%d" (
        echo - Dang xoa cache: %%d
        rmdir /s /q "%%d"
    )
)

if exist "logs" (
    echo - Dang xoa thu muc logs\...
    rmdir /s /q "logs"
)

del /s /q *.pyc *.pyo *.tmp *.log >nul 2>&1

echo.
if exist "output" goto :ask_output
echo - Khong co thu muc output\.
goto :done

:ask_output
set "DEL_OUT=N"
set /p "DEL_OUT=Ban co muon xoa luon thu muc output\ chua cac file .txt da xuat? [y/N]: "
if /i "%DEL_OUT%"=="Y" (
    echo - Dang xoa thu muc output\...
    rmdir /s /q "output"
    echo   Da xoa thu muc output\.
) else (
    echo - Da giu nguyen thu muc output\.
)

:done
echo.
echo Hoan tat don dep! Lan sau chi can mo run.bat de tu dong cai lai.
echo.
pause
endlocal
