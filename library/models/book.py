
class Book:
    def __init__(self, isbn, title, author, total_copies, available=None):
        self.isbn = isbn
        self.title = title
        self.author = author
        self.total_copies = total_copies

        if available is None:
            self.available = total_copies
        else:
            self.available = available

    def borrow(self):
        if self.available <= 0:
            raise ValueError("Kitob mavjud emas!")

        self.available -= 1

    def give_back(self):
        if self.available >= self.total_copies:
            raise ValueError("Barcha kitoblar qaytarilgan!")

        self.available += 1

    def to_dict(self):
        return {
            "isbn": self.isbn,
            "title": self.title,
            "author": self.author,
            "total_copies": self.total_copies,
            "available": self.available
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            isbn=data["isbn"],
            title=data["title"],
            author=data["author"],
            total_copies=data["total_copies"],
            available=data.get("available")
        )
