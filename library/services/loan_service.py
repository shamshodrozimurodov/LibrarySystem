
from datetime import date, timedelta

from library.models.loan import Loan
from library.models.fine import Fine
from library.services.book_service import BookNotAvailableError


class LoanError(Exception):
    pass


class LoanService:
    def __init__(
        self,
        storage,
        book_service,
        member_service,
        history=None,
        today_func=None
    ):
        self.storage = storage
        self.book_service = book_service
        self.member_service = member_service
        self.history = history
        self.today_func = today_func or date.today

        self.loans = [
            Loan.from_dict(item)
            for item in storage.load("loans")
        ]

    def save(self):
        self.storage.save(
            "loans",
            [loan.to_dict() for loan in self.loans]
        )

    def borrow_book(self, isbn, member_id):
        member = self.member_service.get_member(member_id)
        book = self.book_service.get_book(isbn)

        if not member.can_borrow():
            raise LoanError("limit")

        if Fine.has_unpaid_fines(
            member,
            self.loans,
            self.today_func()
        ):
            raise LoanError("A'zoning muddati o'tgan kitobi bor!")

        if book.available <= 0:
            raise BookNotAvailableError("Kitob mavjud emas!")

        today = self.today_func()

        new_id = max(
            (loan.loan_id for loan in self.loans),
            default=0
        ) + 1

        loan = Loan(
            loan_id=new_id,
            isbn=isbn,
            member_id=member_id,
            borrow_date=today.isoformat(),
            due_date=(today + timedelta(days=14)).isoformat()
        )

        book.borrow()
        member.add_book(isbn)
        self.loans.append(loan)

        try:
            self.book_service.save()
            self.member_service.save()
            self.save()

            if self.history:
                self.history.add_record("borrow", loan)

        except Exception:
            self.loans.remove(loan)
            book.give_back()
            member.remove_book(isbn)
            raise

        return loan

    def return_book(self, loan_id):
        loan = self.get_loan(loan_id)

        if not loan.is_active():
            raise LoanError("Bu kitob allaqachon qaytarilgan!")

        book = self.book_service.get_book(loan.isbn)
        member = self.member_service.get_member(loan.member_id)

        today = self.today_func()
        fine = Fine.calculate(loan.due_date, today)

        loan.close(today)
        book.give_back()
        member.remove_book(loan.isbn)

        try:
            self.book_service.save()
            self.member_service.save()
            self.save()

            if self.history:
                self.history.add_record("return", loan)

        except Exception:
            loan.return_date = None
            book.available -= 1
            member.add_book(loan.isbn)
            raise

        return loan, fine

    def active_loans(self):
        return [
            loan for loan in self.loans
            if loan.is_active()
        ]

    def member_loans(self, member_id, only_active=True):
        return [
            loan for loan in self.loans
            if loan.member_id == member_id
            and (not only_active or loan.is_active())
        ]

    def overdue_loans(self):
        today = self.today_func()

        return [
            loan for loan in self.loans
            if loan.is_active() and loan.is_overdue(today)
        ]

    def get_loan(self, loan_id):
        for loan in self.loans:
            if loan.loan_id == loan_id:
                return loan

        raise LoanError("Berilgan kitob yozuvi topilmadi!")
