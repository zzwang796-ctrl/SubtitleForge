@echo off
echo ============================================
echo   SubtitleForge - ffmpeg Setup
echo ============================================
echo.
set "FFMPEG_DIR=%~dp0ffmpeg"

if exist "%FFMPEG_DIR%\ffmpeg.exe" (
    echo [OK] ffmpeg already installed.
    goto :end
)

echo Downloading ffmpeg...
curl -L -o ffmpeg.zip "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
echo Extracting...
powershell -Command "Expand-Archive -Path ffmpeg.zip -DestinationPath . -Force"

for /d %%d in (ffmpeg-*) do (
    move "%%d\bin\ffmpeg.exe" "%FFMPEG_DIR%\ffmpeg.exe" >nul 2>&1
    move "%%d\bin\ffprobe.exe" "%FFMPEG_DIR%\ffprobe.exe" >nul 2>&1
    rmdir /s /q "%%d" >nul 2>&1
)

del ffmpeg.zip >nul 2>&1

if exist "%FFMPEG_DIR%\ffmpeg.exe" (
    echo [OK] ffmpeg installed successfully.
) else (
    echo [ERROR] Failed. Download manually: https://ffmpeg.org/download.html
    echo Place ffmpeg.exe and ffprobe.exe in the ffmpeg/ folder.
)

:end
pause
