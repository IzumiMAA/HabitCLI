import hashlib
import secrets


# Хешування пароля
def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    pw_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        100_000
    ).hex()

    return salt, pw_hash