
from datetime import date, datetime


class History:
    def __init__(self, storage):
        self.storage = storage
        self.records = storage.load("history")

    def add_record(self, action, loan):
        record = {
            "action": action,
            "loan_id": loan.loan_id,
            "isbn": loan.isbn,
            "member_id": loan.member_id,
            "date": datetime.now().isoformat()
        }

        self.records.append(record)
        self.save()

    def save(self):
        self.storage.save("history", self.records)

    def get_records(self):
        return self.records
