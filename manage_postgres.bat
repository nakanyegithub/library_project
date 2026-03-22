@echo off
if "%1"=="start" (
    net start postgresql-14
    echo PostgreSQL запущен
) else if "%1"=="stop" (
    net stop postgresql-14
    echo PostgreSQL остановлен
) else if "%1"=="restart" (
    net stop postgresql-14
    net start postgresql-14
    echo PostgreSQL перезапущен
) else if "%1"=="connect" (
    psql -U library_user -d library_db -h localhost
) else if "%1"=="backup" (
    python backup_db.py
) else if "%1"=="migrate" (
    python manage.py makemigrations
    python manage.py migrate
    echo Миграции применены
) else if "%1"=="test-data" (
    python create_test_data.py
) else (
    echo Использование: manage_postgres.bat {start^|stop^|restart^|connect^|backup^|migrate^|test-data}
)