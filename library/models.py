
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

class Book(models.Model):
    title = models.CharField('Название', max_length=200)
    author = models.CharField('Автор', max_length=100)
    year = models.IntegerField('Год издания')
    copies = models.IntegerField('Количество экземпляров')
    available_copies = models.IntegerField('Доступно экземпляров', default=0)
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Книга'
        verbose_name_plural = 'Книги'
    
    def __str__(self):
        return f"{self.author} - {self.title}"
    
    def save(self, *args, **kwargs):
        if not self.pk:
            self.available_copies = self.copies
        else:
            old_book = Book.objects.get(pk=self.pk)
            if old_book.copies != self.copies:
                difference = self.copies - old_book.copies
                self.available_copies += difference
        super().save(*args, **kwargs)
    
    def is_available(self):
        return self.available_copies > 0

class LibraryStaff(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20, blank=True)
    position = models.CharField(max_length=100, default='Библиотекарь')
    
    def __str__(self):
        return self.user.get_full_name()

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    student_id = models.CharField(max_length=20, unique=True)
    group = models.CharField(max_length=20)
    phone = models.CharField(max_length=20, blank=True)
    
    def __str__(self):
        return f"{self.user.get_full_name()} ({self.student_id})"

class BookLoan(models.Model):
    """Модель выдачи книги"""
    STATUS_CHOICES = [
        ('active', 'Активна'),
        ('return_requested', 'Запрошен возврат'),
        ('returned', 'Возвращена'),
        ('overdue', 'Просрочена'),
    ]
    
    book = models.ForeignKey('Book', on_delete=models.CASCADE, verbose_name='Книга')
    student = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Студент', related_name='loans')
    issued_by = models.ForeignKey('LibraryStaff', on_delete=models.SET_NULL, null=True, verbose_name='Выдал')
    issued_date = models.DateTimeField('Дата выдачи', default=timezone.now)
    due_date = models.DateTimeField('Срок возврата')
    returned_date = models.DateTimeField('Дата возврата', null=True, blank=True)
    return_requested_date = models.DateTimeField('Дата запроса возврата', null=True, blank=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='active')
    notes = models.TextField('Примечания', blank=True)
    
    class Meta:
        verbose_name = 'Выдача книги'
        verbose_name_plural = 'Выдачи книг'
        ordering = ['-issued_date']
    
    def __str__(self):
        return f"{self.student.get_full_name()} - {self.book.title}"
    
    def save(self, *args, **kwargs):
        if not self.pk:  
            self.due_date = timezone.now() + timedelta(days=14)
            if self.book.available_copies > 0:
                self.book.available_copies -= 1
                self.book.save()
        elif self.returned_date and self.status != 'returned':
            
            self.book.available_copies += 1
            self.book.save()
            self.status = 'returned'
        
       
        if not self.returned_date and self.due_date < timezone.now() and self.status != 'return_requested':
            self.status = 'overdue'
        
        super().save(*args, **kwargs)
    
    def is_overdue(self):
        return not self.returned_date and self.due_date < timezone.now()
    
    def request_return(self):
        """Студент запрашивает возврат"""
        self.return_requested_date = timezone.now()
        self.status = 'return_requested'
        self.save()