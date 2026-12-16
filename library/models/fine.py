
from datetime import date


class Fine:
    DAILY_FINE = 1000

    @staticmethod
    def calculate(due_date, return_date=None):
        due = date.fromisoformat(due_date)
        returned = return_date or date.today()

        if isinstance(returned, str):
            returned = date.fromisoformat(returned)

        late_days = (returned - due).days

        if late_days <= 0:
            return 0

        return late_days * Fine.DAILY_FINE

    @staticmethod
    def has_unpaid_fines(member, loans, today=None):
        today = today or date.today()

        for loan in loans:
            if loan.member_id == member.member_id and loan.is_active():
                due = date.fromisoformat(loan.due_date)

                if today > due:
                    return True

        return False
