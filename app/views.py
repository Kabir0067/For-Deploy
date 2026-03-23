from django.contrib import messages
from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404, redirect, render

from .filters import AuthorFilter, BookFilter
from .forms import AuthorForm, BookForm
from .models import Authors, Books
from .permissions import (
    build_permission_flags,
    get_logged_in_user,
    permission_required,
    role_required,
    session_login_required,
)


def _base_context(current_user):
    # Ҳамаи page-ҳо current_user ва permission-ҳоро мегиранд,
    # то template-ҳо якхела кор кунанд.
    context = {
        'current_user': current_user,
    }
    context.update(build_permission_flags(current_user))
    return context


@session_login_required
def home(request):
    # Dashboard-и асосӣ.
    current_user = get_logged_in_user(request)

    author_queryset = Authors.objects.prefetch_related('books').annotate(
        total_books=Count('books')
    )
    book_queryset = Books.objects.select_related('author')

    author_filter = AuthorFilter(request.GET, queryset=author_queryset)
    book_filter = BookFilter(request.GET, queryset=book_queryset)

    # Ин custom permission аст.
    # Агар user ин иҷозатро надошта бошад, statistics намебинад.
    stats = None
    if current_user.has_perm('app.view_book_statistics'):
        stats = book_filter.qs.aggregate(average_price=Avg('price'))

    context = {
        'author_filter': author_filter,
        'book_filter': book_filter,
        'stats': stats,
    }
    context.update(_base_context(current_user))
    return render(request, 'home.html', context)


@permission_required('app.view_authors')
def author_list(request):
    # Рӯйхати муаллифон.
    current_user = get_logged_in_user(request)
    authors = Authors.objects.prefetch_related('books').annotate(
        total_books=Count('books')
    )

    context = {
        'authors': authors,
        'page_title': 'Рӯйхати муаллифон',
    }
    context.update(_base_context(current_user))
    return render(request, 'authors/list.html', context)


@permission_required('app.add_authors')
def author_create(request):
    # Иловаи муаллиф.
    current_user = get_logged_in_user(request)
    form = AuthorForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Муаллифи нав бомуваффақият илова шуд.')
        return redirect('author_list')

    context = {
        'form': form,
        'page_title': 'Иловаи муаллиф',
        'submit_label': 'Сабт кардан',
    }
    context.update(_base_context(current_user))
    return render(request, 'authors/form.html', context)


@permission_required('app.change_authors')
def author_update(request, pk):
    # Таҳрири муаллиф.
    current_user = get_logged_in_user(request)
    author = get_object_or_404(Authors, pk=pk)
    form = AuthorForm(request.POST or None, instance=author)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Маълумоти муаллиф навсозӣ шуд.')
        return redirect('author_list')

    context = {
        'form': form,
        'author': author,
        'page_title': 'Таҳрири муаллиф',
        'submit_label': 'Навсозӣ кардан',
    }
    context.update(_base_context(current_user))
    return render(request, 'authors/form.html', context)


@role_required('Admin')
@permission_required('app.delete_authors')
def author_delete(request, pk):
    # Ҳазфи муаллиф.
    # Ин ҷо ҳам role санҷида мешавад, ҳам permission.
    current_user = get_logged_in_user(request)
    author = get_object_or_404(Authors, pk=pk)

    if request.method == 'POST':
        author.delete()
        messages.success(request, 'Муаллиф ҳазф карда шуд.')
        return redirect('author_list')

    context = {
        'author': author,
        'page_title': 'Ҳазфи муаллиф',
    }
    context.update(_base_context(current_user))
    return render(request, 'authors/confirm_delete.html', context)


@permission_required('app.view_books')
def book_list(request):
    # Рӯйхати китобҳо.
    current_user = get_logged_in_user(request)
    books = Books.objects.select_related('author').order_by('id')

    context = {
        'books': books,
        'page_title': 'Рӯйхати китобҳо',
    }
    context.update(_base_context(current_user))
    return render(request, 'books/list.html', context)


@permission_required('app.add_books')
def book_create(request):
    # Иловаи китоб.
    current_user = get_logged_in_user(request)
    form = BookForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Китоби нав бомуваффақият илова шуд.')
        return redirect('book_list')

    context = {
        'form': form,
        'page_title': 'Иловаи китоб',
        'submit_label': 'Сабт кардан',
    }
    context.update(_base_context(current_user))
    return render(request, 'books/form.html', context)


@permission_required('app.change_books')
def book_update(request, pk):
    # Таҳрири китоб.
    current_user = get_logged_in_user(request)
    book = get_object_or_404(Books, pk=pk)
    form = BookForm(request.POST or None, instance=book)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Маълумоти китоб навсозӣ шуд.')
        return redirect('book_list')

    context = {
        'form': form,
        'book': book,
        'page_title': 'Таҳрири китоб',
        'submit_label': 'Навсозӣ кардан',
    }
    context.update(_base_context(current_user))
    return render(request, 'books/form.html', context)


@role_required('Admin')
@permission_required('app.delete_books')
def book_delete(request, pk):
    # Ҳазфи китоб.
    current_user = get_logged_in_user(request)
    book = get_object_or_404(Books, pk=pk)

    if request.method == 'POST':
        book.delete()
        messages.success(request, 'Китоб ҳазф карда шуд.')
        return redirect('book_list')

    context = {
        'book': book,
        'page_title': 'Ҳазфи китоб',
    }
    context.update(_base_context(current_user))
    return render(request, 'books/confirm_delete.html', context)
