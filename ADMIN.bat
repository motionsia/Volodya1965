@echo off
chcp 65001 >nul
title Study Voyage - редактор сайта
cd /d "%~dp0"

echo.
echo   Study Voyage — редактор сайта
echo   -----------------------------
echo.
echo   Сейчас откроется браузер. В окне редактора выберите
echo   "Work with Local Repository" и укажите ЭТУ папку.
echo.
echo   Это окно не закрывайте, пока работаете: оно и есть редактор.
echo   Закончили — закройте его или нажмите Ctrl+C.
echo.

where py >nul 2>nul
if %errorlevel%==0 (set PY=py) else (set PY=python)

%PY% --version >nul 2>nul
if errorlevel 1 (
  echo   Python не найден. Установите его с python.org
  echo   и поставьте галочку "Add Python to PATH".
  echo.
  pause
  exit /b 1
)

start "" http://localhost:8080/admin/
%PY% -m http.server 8080
