
class Member:
    def __init__(self, member_id, name, max_books=3, borrowed_books=None):
        self.member_id = member_id
        self.name = name
        self.max_books = max_books
        self.borrowed_books = borrowed_books or []

    def can_borrow(self):
        return len(self.borrowed_books) < self.max_books

    def add_book(self, isbn):
        if not self.can_borrow():
            raise ValueError("Kitob olish limiti tugagan!")

        self.borrowed_books.append(isbn)

    def remove_book(self, isbn):
        if isbn not in self.borrowed_books:
            raise ValueError("Bu kitob a'zoda mavjud emas!")

        self.borrowed_books.remove(isbn)

    def to_dict(self):
        return {
            "member_id": self.member_id,
            "name": self.name,
            "max_books": self.max_books,
            "borrowed_books": self.borrowed_books
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            member_id=data["member_id"],
            name=data["name"],
            max_books=data.get("max_books", 3),
            borrowed_books=data.get("borrowed_books", [])
        )
