from django import forms
from django.contrib.auth.models import User
from .models import Book, BookLoan

class BookForm(forms.ModelForm):
    """Форма для добавления/редактирования книги"""
    class Meta:
        model = Book
        fields = ['title', 'author', 'year', 'copies']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название книги'}),
            'author': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Автор'}),
            'year': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Год издания'}),
            'copies': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Количество экземпляров'}),
        }
    
    def clean_year(self):
        year = self.cleaned_data['year']
        from datetime import datetime
        current_year = datetime.now().year
        if year < 1800 or year > current_year:
            raise forms.ValidationError(f'Год издания должен быть от 1800 до {current_year}')
        return year
    
    def clean_copies(self):
        copies = self.cleaned_data['copies']
        if copies < 1:
            raise forms.ValidationError('Количество экземпляров должно быть не менее 1')
        return copies

class BookLoanForm(forms.ModelForm):
    """Форма для выдачи книги"""
    student_identifier = forms.CharField(
        label='Студент (ID или email)',
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите ID студента или email'})
    )
    
    class Meta:
        model = BookLoan
        fields = ['book']
        widgets = {
            'book': forms.Select(attrs={'class': 'form-control'}),
        }
    
    def clean_student_identifier(self):
        identifier = self.cleaned_data['student_identifier']
        try:
            
            from .models import StudentProfile
            profile = StudentProfile.objects.get(student_id=identifier)
            return profile.user
        except StudentProfile.DoesNotExist:
            try:
                
                user = User.objects.get(email=identifier)
                
                if hasattr(user, 'studentprofile'):
                    return user
            except User.DoesNotExist:
                pass
            raise forms.ValidationError('Студент с таким ID или email не найден')

class BookReturnForm(forms.Form):
    """Форма для возврата книги"""
    loan_id = forms.IntegerField(widget=forms.HiddenInput())