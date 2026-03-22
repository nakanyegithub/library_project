
import os
import subprocess
from datetime import datetime
import django
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'library_project.settings')
django.setup()

def backup_database():
    """Создание резервной копии базы данных PostgreSQL"""
    
    
    db_settings = settings.DATABASES['default']
    db_name = db_settings['NAME']
    db_user = db_settings['USER']
    db_password = db_settings['PASSWORD']
    db_host = db_settings['HOST']
    db_port = db_settings['PORT']
    
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = f'backups/library_db_backup_{timestamp}.sql'
    
    
    os.makedirs('backups', exist_ok=True)
    
    
    cmd = [
        'pg_dump',
        f'--host={db_host}',
        f'--port={db_port}',
        f'--username={db_user}',
        f'--dbname={db_name}',
        '--format=plain',
        '--verbose',
        '--file=' + backup_file
    ]
    
   
    env = os.environ.copy()
    env['PGPASSWORD'] = db_password
    
    try:
        subprocess.run(cmd, env=env, check=True)
        print(f"✅ Бэкап создан: {backup_file}")
        
        
        import glob
        backups = sorted(glob.glob('backups/library_db_backup_*.sql'))
        if len(backups) > 30:
            for backup in backups[:-30]:
                os.remove(backup)
                print(f"🗑️ Удален старый бэкап: {backup}")
                
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка при создании бэкапа: {e}")

def restore_database(backup_file):
    """Восстановление базы данных из бэкапа"""
    
    db_settings = settings.DATABASES['default']
    db_name = db_settings['NAME']
    db_user = db_settings['USER']
    db_password = db_settings['PASSWORD']
    db_host = db_settings['HOST']
    db_port = db_settings['PORT']
    
    cmd = [
        'psql',
        f'--host={db_host}',
        f'--port={db_port}',
        f'--username={db_user}',
        f'--dbname={db_name}',
        '--file=' + backup_file
    ]
    
    env = os.environ.copy()
    env['PGPASSWORD'] = db_password
    
    try:
        subprocess.run(cmd, env=env, check=True)
        print(f"✅ База данных восстановлена из: {backup_file}")
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка при восстановлении: {e}")

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'restore':
        if len(sys.argv) > 2:
            restore_database(sys.argv[2])
        else:
            print("Укажите файл для восстановления")
    else:
        backup_database()