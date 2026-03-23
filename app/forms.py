from django import forms

from .models import Authors, Books


class AuthorForm(forms.ModelForm):
    class Meta:
        model = Authors
        fields = ['name']
        widgets = {
            'name': forms.TextInput(
                attrs={
                    'placeholder': 'Номи муаллифро нависед',
                }
            ),
        }


class BookForm(forms.ModelForm):
    class Meta:
        model = Books
        fields = ['title', 'price', 'author']
        widgets = {
            'title': forms.TextInput(
                attrs={
                    'placeholder': 'Номи китобро нависед',
                }
            ),
            'price': forms.NumberInput(
                attrs={
                    'step': '0.01',
                    'placeholder': 'Нарх',
                }
            ),
        }
