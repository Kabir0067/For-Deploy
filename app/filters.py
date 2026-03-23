import django_filters

from .models import Authors, Books


class AuthorFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(lookup_expr='icontains', label='Номи муаллиф')

    class Meta:
        model = Authors
        fields = ['name']


class BookFilter(django_filters.FilterSet):
    title = django_filters.CharFilter(lookup_expr='icontains', label='Номи китоб')
    min_price = django_filters.NumberFilter(
        field_name='price',
        lookup_expr='gte',
        label='Нарх аз',
    )
    max_price = django_filters.NumberFilter(
        field_name='price',
        lookup_expr='lte',
        label='Нарх то',
    )
    author = django_filters.ModelChoiceFilter(
        queryset=Authors.objects.all(),
        label='Интихоби муаллиф',
    )

    class Meta:
        model = Books
        fields = ['title', 'author']
