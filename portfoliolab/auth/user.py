from flask_login import UserMixin


class User(UserMixin):
    def __init__(self, row):
        self.id = row["id"]
        self.username = row["username"]
        self.email = row["email"]
        self.role = row["role"]
        self.active = bool(row["is_active"])
        self.cash_balance = row.get("cash_balance", 0)

    def get_id(self):
        return str(self.id)

    @property
    def is_active(self):
        return self.active
