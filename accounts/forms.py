from django import forms
from .models import Books


class BooksForm(forms.ModelForm):
    class Meta:
        model = Books
        fields = ['title', 'author', 'price', 'img']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'author': forms.TextInput(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control'}),
            'img': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }