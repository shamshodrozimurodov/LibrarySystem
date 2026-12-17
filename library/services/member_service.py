
from library.models.member import Member


class MemberNotFoundError(Exception):
    pass


class MemberService:
    def __init__(self, storage):
        self.storage = storage
        self.members = [
            Member.from_dict(item)
            for item in storage.load("members")
        ]

    def get_member(self, member_id):
        for member in self.members:
            if member.member_id == member_id:
                return member

        raise MemberNotFoundError("A'zo topilmadi!")

    def add_member(self, member):
        if any(item.member_id == member.member_id for item in self.members):
            raise ValueError("Bu ID bilan a'zo mavjud!")

        self.members.append(member)
        self.save()

    def save(self):
        self.storage.save(
            "members",
            [member.to_dict() for member in self.members]
        )
