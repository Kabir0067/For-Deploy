from django.contrib import admin
from .models import Books



@admin.register(Books)
class BooksAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'price')
    search_fields = ('title', 'author')
    list_filter = ('author',)
    ordering = ('title',)

