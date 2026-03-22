from django.contrib import admin
from .models import Book, LibraryStaff, StudentProfile, BookLoan

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'year', 'copies', 'available_copies']
    list_filter = ['year', 'author']
    search_fields = ['title', 'author']

@admin.register(LibraryStaff)
class LibraryStaffAdmin(admin.ModelAdmin):
    list_display = ['user', 'position', 'phone']
    search_fields = ['user__username', 'user__first_name']

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'student_id', 'group', 'phone']
    search_fields = ['student_id', 'user__first_name', 'user__last_name']

@admin.register(BookLoan)
class BookLoanAdmin(admin.ModelAdmin):
    list_display = ['book', 'student', 'issued_date', 'due_date', 'status']
    list_filter = ['status', 'issued_date']
    search_fields = ['book__title', 'student__username']