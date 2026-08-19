@echo off
chcp 65001 >nul
title Study Voyage - сборка сайта
cd /d "%~dp0"

echo.
echo   Study Voyage — сборка сайта из папки content
echo   -------------------------------------------
echo.

where py >nul 2>nul
if %errorlevel%==0 (set PY=py) else (set PY=python)

%PY% --version >nul 2>nul
if errorlevel 1 (
  echo   Python не найден.
  echo   Скачайте его на python.org, при установке поставьте галочку
  echo   "Add Python to PATH" и запустите этот файл ещё раз.
  echo.
  pause
  exit /b 1
)

set SV_OUT=%~dp0site
%PY% build.py
if errorlevel 1 (
  echo.
  echo   Сборка не прошла. Скорее всего, в одном из файлов content
  echo   сломан JSON — проверьте последний файл, который правили.
  echo.
  pause
  exit /b 1
)

echo.
echo   Готово. Сайт лежит в папке site.
echo   Чтобы посмотреть — откройте site\index.html или запустите START.bat
echo.
pause
