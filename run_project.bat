@echo off
setlocal
cd /d "%~dp0"

echo ============================================
echo Gapminder - запуск анализа проекта
echo ============================================
echo.

where py >nul 2>nul
if %errorlevel%==0 (
    py -m venv .venv
) else (
    python -m venv .venv
)
if errorlevel 1 goto error

if not exist ".venv\Scripts\python.exe" goto error

".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto error

".venv\Scripts\python.exe" src\analysis.py
if errorlevel 1 goto error

echo.
echo Готово! Проверь папки results и charts.
pause
exit /b 0

:error
echo.
echo Не удалось запустить проект. Проверь, установлен ли Python 3.10+ и есть ли интернет для установки библиотек.
pause
exit /b 1
