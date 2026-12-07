import json
import os

USERS_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "database",
    "users.json"
)


# Завантаження користувачів
def load_users():
    users = {}

    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                users = json.load(f)

        except (json.JSONDecodeError, OSError):
            print(
                "Попередження: не вдалося прочитати "
                "файл користувачів."
            )
            users = {}

    return users


# Збереження користувачів
def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=4)