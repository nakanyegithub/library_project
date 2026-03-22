
import os
import django
from django.db import connection

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'library_project.settings')
django.setup()

from django.contrib.auth.models import User
from django.utils import timezone
from library.models import Book, LibraryStaff, StudentProfile, BookLoan

def create_test_data():
    """Создание тестовых данных для PostgreSQL"""
    
    print("📚 Создание тестовых данных...")
    
    
    librarian_user, created = User.objects.get_or_create(
        username='librarian',
        defaults={
            'password': 'pbkdf2_sha256$600000$test',
            'first_name': 'Иван',
            'last_name': 'Петров',
            'email': 'librarian@college.ru'
        }
    )
    if created:
        librarian_user.set_password('librarian123')
        librarian_user.save()
        LibraryStaff.objects.create(
            user=librarian_user,
            phone='+7(999)123-45-67',
            position='Главный библиотекарь'
        )
        print("✅ Создан библиотекарь")
    
  
    student_user, created = User.objects.get_or_create(
        username='student',
        defaults={
            'password': 'pbkdf2_sha256$600000$test',
            'first_name': 'Анна',
            'last_name': 'Сидорова',
            'email': 'student@college.ru'
        }
    )
    if created:
        student_user.set_password('student123')
        student_user.save()
        StudentProfile.objects.create(
            user=student_user,
            student_id='ST-2024-001',
            group='ИС-21',
            phone='+7(999)987-65-43'
        )
        print("✅ Создан студент")
    
    
    books_data = [
        ('Война и мир', 'Лев Толстой', 1869, 3),
        ('Преступление и наказание', 'Федор Достоевский', 1866, 2),
        ('Мастер и Маргарита', 'Михаил Булгаков', 1967, 4),
        ('Анна Каренина', 'Лев Толстой', 1877, 2),
        ('Евгений Онегин', 'Александр Пушкин', 1833, 5),
        ('Тихий Дон', 'Михаил Шолохов', 1940, 2),
        ('Доктор Живаго', 'Борис Пастернак', 1957, 1),
        ('Собачье сердце', 'Михаил Булгаков', 1925, 3),
    ]
    
    for title, author, year, copies in books_data:
        book, created = Book.objects.get_or_create(
            title=title,
            author=author,
            year=year,
            defaults={'copies': copies}
        )
        if created:
            print(f"✅ Добавлена книга: {title}")
        else:
            print(f"📖 Книга уже существует: {title}")
    
  
    if not BookLoan.objects.filter(student=student_user).exists():
        try:
            book = Book.objects.first()
            staff = LibraryStaff.objects.first()
            if book and staff and book.is_available():
                loan = BookLoan.objects.create(
                    book=book,
                    student=student_user,
                    issued_by=staff
                )
                print(f"✅ Создана тестовая выдача: {book.title}")
        except Exception as e:
            print(f"⚠️ Не удалось создать тестовую выдачу: {e}")
    
  
    print("\n📊 Статистика базы данных:")
    print(f"Книг: {Book.objects.count()}")
    print(f"Студентов: {StudentProfile.objects.count()}")
    print(f"Библиотекарей: {LibraryStaff.objects.count()}")
    print(f"Активных выдач: {BookLoan.objects.filter(returned_date__isnull=True).count()}")
    
    print("\n✅ Тестовые данные успешно созданы!")
    print("\n🔑 Данные для входа:")
    print("Библиотекарь: username='librarian', password='librarian123'")
    print("Студент: username='student', password='student123'")

if __name__ == '__main__':
    create_test_data()