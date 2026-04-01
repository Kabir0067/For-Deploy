from django.urls import path
from django.views.generic import RedirectView
from .views import BooksListView, BooksCreateView, BooksUpdateView, BooksDeleteView, BooksDetailView

urlpatterns = [
    path('books', RedirectView.as_view(url='/books/', permanent=False)),  # /books -> /books/
    path('books/', BooksListView.as_view(), name='books_list'),
    path('books/create/', BooksCreateView.as_view(), name='books_create'),
    path('books/update/<int:pk>/', BooksUpdateView.as_view(), name='books_update'),
    path('books/delete/<int:pk>/', BooksDeleteView.as_view(), name='books_delete'),
    path('books/detail/<int:pk>/', BooksDetailView.as_view(), name='books_detail'),
]