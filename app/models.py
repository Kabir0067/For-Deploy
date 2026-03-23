from django.db import models


class Authors(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        verbose_name = 'Author'
        verbose_name_plural = 'Authors'

    def __str__(self):
        return self.name


class Books(models.Model):
    title = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    author = models.ForeignKey(
        Authors,
        on_delete=models.CASCADE,
        related_name='books',
    )

    class Meta:
        verbose_name = 'Book'
        verbose_name_plural = 'Books'
        permissions = [
            (
                'view_book_statistics',
                'Can view the filtered statistics block on the dashboard',
            ),
        ]

    def __str__(self):
        return self.title

