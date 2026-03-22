from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps

def librarian_required(view_func):
    """Декоратор для проверки прав библиотекаря"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Пожалуйста, войдите в систему')
            return redirect('login')
        
        
        from .models import LibraryStaff
        try:
            staff = LibraryStaff.objects.get(user=request.user)
            return view_func(request, *args, **kwargs)
        except LibraryStaff.DoesNotExist:
            messages.error(request, 'Доступ запрещен. Требуются права библиотекаря.')
            return redirect('my_books')
    
    return wrapper

def student_required(view_func):
    """Декоратор для проверки прав студента"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Пожалуйста, войдите в систему')
            return redirect('login')
        
       
        return view_func(request, *args, **kwargs)
    
    return wrapper