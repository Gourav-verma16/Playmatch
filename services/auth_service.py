"""Password hashing with PBKDF2-HMAC-SHA256 from the standard library.

Stored form is ``salt_hex$hash_hex``. No third-party password library is
needed, and nothing about the password is ever logged or stored in plain
text.
"""

import hashlib
import hmac
import secrets

ITERATIONS = 120_000


def hash_password(password):
    if not isinstance(password, str) or len(password) < 8:
        raise ValueError("Password must be at least 8 characters.")
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return f"{salt.hex()}${digest.hex()}"


def verify_password(password, stored):
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt_hex), ITERATIONS
        )
    except (ValueError, AttributeError):
        return False
    return hmac.compare_digest(digest.hex(), digest_hex)
