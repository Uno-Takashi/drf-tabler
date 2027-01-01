from django.db import models


class Author(models.Model):
    name = models.CharField(max_length=100)
    born = models.DateField(null=True, blank=True)

    def __str__(self) -> str:
        return self.name


class Book(models.Model):
    class Binding(models.TextChoices):
        HARDCOVER = "hardcover"
        PAPERBACK = "paperback"
        EBOOK = "ebook"

    title = models.CharField(max_length=100, help_text="As printed on the cover")
    author = models.ForeignKey(Author, models.CASCADE)
    binding = models.CharField(max_length=10, choices=Binding)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    published = models.DateField(null=True, blank=True)
    in_stock = models.BooleanField(default=True, help_text="Can be ordered")
    summary = models.TextField(blank=True)

    def __str__(self) -> str:
        return self.title
