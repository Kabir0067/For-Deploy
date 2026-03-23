from django.urls import path

from .views import (
    author_create,
    author_delete,
    author_list,
    author_update,
    book_create,
    book_delete,
    book_list,
    book_update,
    home,
)


urlpatterns = [
    path('home/', home, name='home'),
    path('authors/', author_list, name='author_list'),
    path('authors/create/', author_create, name='author_create'),
    path('authors/<int:pk>/edit/', author_update, name='author_update'),
    path('authors/<int:pk>/delete/', author_delete, name='author_delete'),
    path('books/', book_list, name='book_list'),
    path('books/create/', book_create, name='book_create'),
    path('books/<int:pk>/edit/', book_update, name='book_update'),
    path('books/<int:pk>/delete/', book_delete, name='book_delete'),
]
