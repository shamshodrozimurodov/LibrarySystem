
from datetime import date


class Loan:
    def __init__(
        self,
        loan_id,
        isbn,
        member_id,
        borrow_date=None,
        due_date=None,
        return_date=None
    ):
        self.loan_id = loan_id
        self.isbn = isbn
        self.member_id = member_id

        self.borrow_date = borrow_date or date.today().isoformat()
        self.due_date = due_date or date.today().isoformat()
        self.return_date = return_date

    def close(self, return_date=None):
        if self.return_date is not None:
            raise ValueError("Bu kitob allaqachon qaytarilgan!")

        self.return_date = (
            return_date or date.today()
        ).isoformat()

    def is_active(self):
        return self.return_date is None

    def is_overdue(self, today=None):
        if not self.is_active():
            return False

        today = today or date.today()
        due = date.fromisoformat(self.due_date)

        return today > due

    def to_dict(self):
        return {
            "loan_id": self.loan_id,
            "isbn": self.isbn,
            "member_id": self.member_id,
            "borrow_date": self.borrow_date,
            "due_date": self.due_date,
            "return_date": self.return_date
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            loan_id=data["loan_id"],
            isbn=data["isbn"],
            member_id=data["member_id"],
            borrow_date=data.get("borrow_date"),
            due_date=data.get("due_date"),
            return_date=data.get("return_date")
        )
