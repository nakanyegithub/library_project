
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db import models
from .models import Book, BookLoan, LibraryStaff, StudentProfile
from .forms import BookForm, BookLoanForm

def login_view(request):
    if request.user.is_authenticated:
        return redirect('my_books')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.get_full_name() or user.username}!')
            return redirect('my_books')
        else:
            messages.error(request, 'Неверное имя пользователя или пароль')
    
    return render(request, 'library/login.html')

def logout_view(request):
    logout(request)
    messages.info(request, 'Вы вышли из системы')
    return redirect('login')

@login_required
def my_books(request):
    try:
        staff = LibraryStaff.objects.get(user=request.user)
        is_librarian = True
        books = Book.objects.all()
        active_loans = BookLoan.objects.filter(returned_date__isnull=True)
        
        context = {
            'is_librarian': is_librarian,
            'books': books,
            'active_loans': active_loans,
        }
        return render(request, 'library/my_books.html', context)
    except LibraryStaff.DoesNotExist:
        is_librarian = False
        active_loans = BookLoan.objects.filter(
            student=request.user,
            returned_date__isnull=True
        ).order_by('due_date')
        
        history_loans = BookLoan.objects.filter(
            student=request.user,
            returned_date__isnull=False
        ).order_by('-returned_date')[:10]
        
        overdue_loans = active_loans.filter(due_date__lt=timezone.now())
        
        context = {
            'is_librarian': is_librarian,
            'active_loans': active_loans,
            'history_loans': history_loans,
            'overdue_count': overdue_loans.count(),
        }
        return render(request, 'library/my_books.html', context)

@login_required
def book_list(request):
    try:
        LibraryStaff.objects.get(user=request.user)
    except LibraryStaff.DoesNotExist:
        messages.error(request, 'Доступ запрещен. Требуются права библиотекаря.')
        return redirect('my_books')
    
    books = Book.objects.all()
    search_query = request.GET.get('search', '')
    if search_query:
        books = books.filter(
            models.Q(title__icontains=search_query) |
            models.Q(author__icontains=search_query)
        )
    
    return render(request, 'library/book_list.html', {'books': books, 'search_query': search_query})

@login_required
def add_book(request):
    try:
        staff = LibraryStaff.objects.get(user=request.user)
    except LibraryStaff.DoesNotExist:
        messages.error(request, 'Доступ запрещен. Требуются права библиотекаря.')
        return redirect('my_books')
    
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save()
            messages.success(request, f'Книга "{book.title}" успешно добавлена!')
            return redirect('book_list')
    else:
        form = BookForm()
    
    return render(request, 'library/add_book.html', {'form': form})

# НОВЫЕ ФУНКЦИИ ДЛЯ ВЫДАЧИ КНИГ

@login_required
def issue_book(request, book_id):
    """Выдача книги студенту (только для библиотекаря)"""
    try:
        staff = LibraryStaff.objects.get(user=request.user)
    except LibraryStaff.DoesNotExist:
        messages.error(request, 'Доступ запрещен. Требуются права библиотекаря.')
        return redirect('my_books')
    
    book = get_object_or_404(Book, id=book_id)
    
    if not book.is_available():
        messages.error(request, f'Книга "{book.title}" недоступна для выдачи')
        return redirect('book_list')
    
    if request.method == 'POST':
        student_identifier = request.POST.get('student_identifier')
        
        # Поиск студента
        try:
            # Ищем по студенческому билету
            profile = StudentProfile.objects.get(student_id=student_identifier)
            student = profile.user
        except StudentProfile.DoesNotExist:
            try:
                # Ищем по email
                student = User.objects.get(email=student_identifier)
                # Проверяем, есть ли профиль студента
                if not hasattr(student, 'studentprofile'):
                    messages.error(request, 'Пользователь не является студентом')
                    return redirect('book_list')
            except User.DoesNotExist:
                messages.error(request, 'Студент с таким ID или email не найден')
                return redirect('book_list')
        
        # Создаем выдачу
        loan = BookLoan.objects.create(
            book=book,
            student=student,
            issued_by=staff
        )
        
        messages.success(
            request,
            f'Книга "{book.title}" выдана студенту {student.get_full_name() or student.username}'
        )
        return redirect('active_loans')
    
    return render(request, 'library/issue_book.html', {'book': book})

@login_required
def return_book(request, loan_id):
    """Возврат книги"""
    try:
        LibraryStaff.objects.get(user=request.user)
    except LibraryStaff.DoesNotExist:
        messages.error(request, 'Доступ запрещен. Требуются права библиотекаря.')
        return redirect('my_books')
    
    loan = get_object_or_404(BookLoan, id=loan_id)
    
    if loan.returned_date:
        messages.warning(request, 'Эта книга уже была возвращена')
        return redirect('active_loans')
    
    if request.method == 'POST':
        loan.returned_date = timezone.now()
        loan.save()
        messages.success(request, f'Книга "{loan.book.title}" успешно возвращена')
        return redirect('active_loans')
    
    return render(request, 'library/return_book.html', {'loan': loan})

@login_required
def active_loans(request):
    """Список активных выдач (только для библиотекаря)"""
    try:
        LibraryStaff.objects.get(user=request.user)
    except LibraryStaff.DoesNotExist:
        messages.error(request, 'Доступ запрещен. Требуются права библиотекаря.')
        return redirect('my_books')
    
    loans = BookLoan.objects.filter(
        returned_date__isnull=True
    ).select_related('book', 'student').order_by('due_date')
    
    return render(request, 'library/active_loans.html', {'loans': loans})