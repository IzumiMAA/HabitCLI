from backend.core.security import hash_password


# Основний користувач
class User:
    def __init__(self, username, password):
        self.username = username
        self.salt, self.password_hash = hash_password(password)
        self.activity: str | None = None
        self.tracked: list[str] = []

    def to_dict(self):
        return {
            "type": "base",
            "username": self.username,
            "salt": self.salt,
            "password_hash": self.password_hash,
            "activity": self.activity,
            "tracked": self.tracked,
        }


# Локальне збереження
class UserLocalSaving(User):
    def __init__(self, username, password, folder):
        super().__init__(username, password)
        self.folder = folder

    def to_dict(self):
        data = super().to_dict()
        data["type"] = "local"
        data["folder"] = self.folder
        return data


# Збереження в хмарі
class UserCloudSaving(User):
    def __init__(self, username, password, email):
        super().__init__(username, password)
        self.email = email

    def to_dict(self):
        data = super().to_dict()
        data["type"] = "cloud"
        data["email"] = self.email
        return data


# Локальне та хмарне збереження
class UserCombined(User):
    def __init__(self, username, password, email, folder):
        super().__init__(username, password)
        self.email = email
        self.folder = folder

    def to_dict(self):
        data = super().to_dict()
        data["type"] = "combined"
        data["email"] = self.email
        data["folder"] = self.folder
        return data