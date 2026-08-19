#!/bin/bash
# Study Voyage — редактор сайта (macOS / Linux)
cd "$(dirname "$0")" || exit 1

echo
echo "  Study Voyage — редактор сайта"
echo "  -----------------------------"
echo
echo "  Сейчас откроется браузер. В окне редактора выберите"
echo "  \"Work with Local Repository\" и укажите ЭТУ папку."
echo
echo "  Это окно не закрывайте, пока работаете."
echo "  Закончили — закройте его или нажмите Ctrl+C."
echo

if command -v python3 >/dev/null 2>&1; then PY=python3
elif command -v python  >/dev/null 2>&1; then PY=python
else
  echo "  Python не найден. Установите его с python.org."
  read -r -p "  Нажмите Enter, чтобы закрыть окно…"; exit 1
fi

( sleep 1; open http://localhost:8080/admin/ 2>/dev/null || xdg-open http://localhost:8080/admin/ 2>/dev/null ) &
"$PY" -m http.server 8080
