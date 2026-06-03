@echo off
title Velz Botchi -- Building release...
echo.
echo  ================================
echo   Velz Botchi -- Release Builder
echo  ================================
echo.

:: Use the bundled Python if it exists, otherwise system Python
if exist "python\python.exe" (
    set PY=python\python.exe
    echo [*] Using bundled Python
) else (
    set PY=python
    echo [*] Using system Python
)

echo.
echo [1/2] Installing PyInstaller...
%PY% -m pip install pyinstaller --quiet --upgrade
if errorlevel 1 (
    echo [!] pip failed. Something is wrong with your Python setup.
    pause & exit /b 1
)

echo.
echo [2/2] Building exe...
echo       FFmpeg and assets are bundled automatically.
echo       This takes about 1-2 minutes.
echo.
%PY% -m PyInstaller botchi.spec --clean --noconfirm
if errorlevel 1 (
    echo.
    echo [!] Build failed. See errors above.
    pause & exit /b 1
)

echo.
echo  ================================
echo   Done!
echo.
echo   Output folder: dist\VelzBotchi\
echo.
echo   To release:
echo     1. Zip the dist\VelzBotchi\ folder
echo     2. Upload the zip to GitHub Releases
echo        github.com/VelzaNava/Botchi/releases
echo.
echo   End users just unzip and double-click VelzBotchi.exe.
echo   No Python, no FFmpeg, no setup needed.
echo  ================================
echo.
pause
