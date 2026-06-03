@echo off
title Building Velz Botchi release...
echo.
echo  ================================
echo   Velz Botchi -- Release Builder
echo  ================================
echo.

:: Use the bundled Python if it exists, otherwise fall back to system Python
if exist "python\python.exe" (
    set PY=python\python.exe
    echo [*] Using bundled Python
) else (
    set PY=python
    echo [*] Using system Python
)

:: Install / upgrade PyInstaller
echo.
echo [1/3] Installing PyInstaller...
%PY% -m pip install pyinstaller --quiet --upgrade
if errorlevel 1 (
    echo [!] Failed to install PyInstaller. Make sure pip is working.
    pause & exit /b 1
)

:: Clean previous build
if exist "dist\VelzBotchi" (
    echo.
    echo [*] Removing old build...
    rmdir /s /q "dist\VelzBotchi"
)

:: Build the exe
echo.
echo [2/3] Building exe (this may take a minute)...
%PY% -m PyInstaller botchi.spec --clean --noconfirm
if errorlevel 1 (
    echo.
    echo [!] Build failed. Check the output above for errors.
    pause & exit /b 1
)

:: Copy FFmpeg into the dist folder so the exe can find it
echo.
echo [3/3] Copying FFmpeg into release folder...
if exist "ffmpeg" (
    xcopy /e /i /q "ffmpeg" "dist\VelzBotchi\ffmpeg"
    echo [*] FFmpeg copied.
) else (
    echo [!] ffmpeg\ folder not found -- users will need ffmpeg on their PATH.
)

:: Copy assets
if exist "assets" (
    xcopy /e /i /q "assets" "dist\VelzBotchi\assets"
)

echo.
echo  ================================
echo   Build complete!
echo   Output: dist\VelzBotchi\
echo.
echo   To release:
echo     1. Zip the dist\VelzBotchi\ folder
echo     2. Upload the zip to GitHub Releases
echo  ================================
echo.
pause
