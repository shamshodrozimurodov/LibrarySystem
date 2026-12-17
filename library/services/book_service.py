
from library.models.book import Book


class BookNotFoundError(Exception):
    pass


class BookNotAvailableError(Exception):
    pass


class BookService:
    def __init__(self, storage):
        self.storage = storage
        self.books = [
            Book.from_dict(item)
            for item in storage.load("books")
        ]

    def get_book(self, isbn):
        for book in self.books:
            if book.isbn == isbn:
                return book

        raise BookNotFoundError("Kitob topilmadi!")

    def add_book(self, book):
        if any(item.isbn == book.isbn for item in self.books):
            raise ValueError("Bu ISBN bilan kitob mavjud!")

        self.books.append(book)
        self.save()

    def save(self):
        self.storage.save(
            "books",
            [book.to_dict() for book in self.books]
        )
