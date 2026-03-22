from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('my-books/', views.my_books, name='my_books'),
    path('books/', views.book_list, name='book_list'),
    path('books/add/', views.add_book, name='add_book'),
    path('books/issue/<int:book_id>/', views.issue_book, name='issue_book'),
    path('loans/return/<int:loan_id>/', views.return_book, name='return_book'),
    path('loans/active/', views.active_loans, name='active_loans'),
]