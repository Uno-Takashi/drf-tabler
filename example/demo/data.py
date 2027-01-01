from datetime import date

from django.contrib.auth.models import User

from .models import Author, Book

PASSWORD = "correct horse battery"
TITLES = {
    "Ada Lovelace": ["Notes on the Analytical Engine", "Sketch of a Machine"],
    "Grace Hopper": ["Understanding Computers", "The Education of a Computer", "Compiling Routines"],
    "Katherine Johnson": ["Reaching for the Moon", "Orbital Paths", "The Determination of Azimuth Angle"],
    "Mary Shelley": ["Frankenstein", "The Last Man", "Mathilda", "Lodore"],
}


def fill() -> None:
    User.objects.create_user("ada", password=PASSWORD)
    bindings = Book.Binding.values
    for index, (name, titles) in enumerate(TITLES.items()):
        author = Author.objects.create(name=name, born=date(1797 + index * 40, 8, 1 + index))
        for number, title in enumerate(titles):
            Book.objects.create(
                title=title,
                author=author,
                binding=bindings[(index + number) % 3],
                price=9 + index * 3 + number,
                published=date(1840 + index * 10, 1 + number, 5),
                in_stock=number != 1,
                summary=f"{title}, by {name}." if number % 2 else "",
            )
