@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Платформа карточек Maff запущена: http://127.0.0.1:8090
python platform\server.py --open
if errorlevel 1 (
  echo.
  echo Не удалось запустить платформу. Проверьте, что установлен Python 3.
  pause
)
