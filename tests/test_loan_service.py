
import pytest
from datetime import date

from library.storage import Storage
from library.models.book import Book
from library.models.member import Member
from library.services.book_service import BookService, BookNotAvailableError
from library.services.member_service import MemberService
from library.services.loan_service import LoanService, LoanError


class TestStorage:
    def __init__(self):
        self.data = {
            "books": [],
            "members": [],
            "loans": [],
            "history": []
        }

    def load(self, collection):
        return self.data.get(collection, [])

    def save(self, collection, items):
        self.data[collection] = items


@pytest.fixture
def setup_library():
    storage = TestStorage()

    book_service = BookService(storage)
    member_service = MemberService(storage)

    book = Book("123", "Python", "Ali", 2)
    member = Member(1, "Shamshod")

    book_service.add_book(book)
    member_service.add_member(member)

    loan_service = LoanService(
        storage,
        book_service,
        member_service,
        today_func=lambda: date(2026, 12, 16)
    )

    return loan_service, book_service, member_service


def test_successful_borrow(setup_library):
    loan_service, book_service, member_service = setup_library

    loan = loan_service.borrow_book("123", 1)

    assert loan.is_active()
    assert book_service.get_book("123").available == 1
    assert len(member_service.get_member(1).borrowed_books) == 1


def test_borrow_limit(setup_library):
    loan_service, book_service, member_service = setup_library

    member = member_service.get_member(1)
    member.borrowed_books = ["a", "b", "c"]

    with pytest.raises(LoanError):
        loan_service.borrow_book("123", 1)


def test_no_book_stock(setup_library):
    loan_service, book_service, member_service = setup_library

    book = book_service.get_book("123")
    book.available = 0

    with pytest.raises(BookNotAvailableError):
        loan_service.borrow_book("123", 1)


def test_overdue_member(setup_library):
    loan_service, book_service, member_service = setup_library

    member = member_service.get_member(1)
    member.borrowed_books = ["old-book"]

    loan_service.loans.append(
        loan_service.loans[0]
    ) if loan_service.loans else None

    from library.models.loan import Loan

    old_loan = Loan(
        1, "old-book", 1,
        borrow_date="2026-11-01",
        due_date="2026-12-01"
    )

    loan_service.loans.append(old_loan)

    with pytest.raises(LoanError):
        loan_service.borrow_book("123", 1)


def test_successful_return(setup_library):
    loan_service, book_service, member_service = setup_library

    loan = loan_service.borrow_book("123", 1)
    returned_loan, fine = loan_service.return_book(loan.loan_id)

    assert not returned_loan.is_active()
    assert fine == 0
    assert book_service.get_book("123").available == 2


def test_return_with_fine(setup_library):
    loan_service, book_service, member_service = setup_library

    loan = loan_service.borrow_book("123", 1)

    loan.due_date = "2026-12-10"

    returned_loan, fine = loan_service.return_book(loan.loan_id)

    assert not returned_loan.is_active()
    assert fine == 6000
