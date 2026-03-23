from django.contrib import admin

from .models import Authors, Books



@admin.register(Authors)
class AuthorsAdmin(admin.ModelAdmin):
    list_display = ['id','name']



@admin.register(Books)
class BooksAdmin(admin.ModelAdmin):
    list_display = ['id','title', 'price', 'author']






