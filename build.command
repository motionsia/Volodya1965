#!/bin/bash
# Study Voyage — сборка сайта из папки content (macOS / Linux)
cd "$(dirname "$0")" || exit 1

echo
echo "  Study Voyage — сборка сайта из папки content"
echo "  -------------------------------------------"
echo

if command -v python3 >/dev/null 2>&1; then PY=python3
elif command -v python  >/dev/null 2>&1; then PY=python
else
  echo "  Python не найден. Установите его с python.org и запустите файл ещё раз."
  echo; read -r -p "  Нажмите Enter, чтобы закрыть окно…"; exit 1
fi

export SV_OUT="$PWD/site"
if ! "$PY" build.py; then
  echo
  echo "  Сборка не прошла. Скорее всего, в одном из файлов content"
  echo "  сломан JSON — проверьте последний файл, который правили."
  echo; read -r -p "  Нажмите Enter, чтобы закрыть окно…"; exit 1
fi

echo
echo "  Готово. Сайт лежит в папке site."
echo "  Чтобы посмотреть — откройте site/index.html или запустите START-mac.command"
echo
read -r -p "  Нажмите Enter, чтобы закрыть окно…"
