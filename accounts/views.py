from .models import Books
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse_lazy
from .forms import BooksForm


class BooksListView(ListView):
    model = Books
    template_name = 'books_list.html'
    context_object_name = 'books'

class BooksCreateView(CreateView):
    model = Books
    template_name = 'books_form.html'
    form_class = BooksForm
    success_url = reverse_lazy('books_list')

class BooksUpdateView(UpdateView):
    model = Books
    template_name = 'books_form.html'
    form_class = BooksForm
    success_url = reverse_lazy('books_list')
    pk_url_kwarg = 'pk'

class BooksDetailView(DetailView):
    model = Books
    template_name = 'books_detail.html'
    context_object_name = 'books'
    pk_url_kwarg = 'pk'

class BooksDeleteView(DeleteView):
    model = Books
    template_name = 'books_confirm_delete.html'
    success_url = reverse_lazy('books_list')
