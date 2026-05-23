@echo off
chcp 65001 >nul
title Education Service Django

cd /d "%~dp0"

echo ================================
echo Запуск Django-проекта
echo ================================

if not exist ".venv" (
    echo Создаю виртуальное окружение .venv...
    python -m venv .venv
)

echo Активирую виртуальное окружение...
call .venv\Scripts\activate

echo Устанавливаю зависимости...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo Применяю миграции...
python manage.py migrate

echo Создаю администратора Admin / KorokNET...
python manage.py create_default_admin

echo Открываю браузер...
start "" cmd /c "timeout /t 3 >nul && start http://127.0.0.1:8000/"

echo Запускаю сервер Django...
python manage.py runserver

pause
