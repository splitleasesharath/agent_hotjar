@echo off
REM Batch Video Analysis from URLs
REM Usage: analyze_urls.bat [urls_file] [webhook_url]

echo ========================================
echo Video URL Analysis Tool
echo ========================================
echo.

if "%1"=="" (
    echo Usage: analyze_urls.bat [urls_file] [webhook_url]
    echo.
    echo Examples:
    echo   analyze_urls.bat urls.txt
    echo   analyze_urls.bat hotjar_links.txt "https://hooks.slack.com/..."
    echo.
    echo Or for single URL:
    echo   python analyze_from_url.py "https://www.loom.com/share/abc123"
    echo.
    pause
    exit /b 1
)

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Check if urls file exists
if not exist "%1" (
    echo Error: URLs file not found: %1
    pause
    exit /b 1
)

echo Starting batch analysis of URLs from: %1
echo.

REM Run the analysis
if "%2"=="" (
    python analyze_from_url.py --batch "%1"
) else (
    python analyze_from_url.py --batch "%1" "%2"
)

echo.
echo ========================================
echo Analysis Complete!
echo ========================================
pause