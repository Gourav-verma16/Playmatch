import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ValidationError(ValueError):
    """Bad user input. The message is safe to show to the user."""


def require_str(value, name, minimum=1, maximum=200):
    if not isinstance(value, str) or not minimum <= len(value.strip()) <= maximum:
        raise ValidationError(
            f"{name} must be between {minimum} and {maximum} characters."
        )
    return value.strip()


def require_int(value, name, minimum, maximum):
    # bool is a subclass of int, so it has to be rejected explicitly.
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValidationError(f"{name} must be a whole number.")
    if not minimum <= value <= maximum:
        raise ValidationError(
            f"{name} must be between {minimum} and {maximum}."
        )
    return value


def require_choice(value, name, choices):
    if not isinstance(value, str) or value not in choices:
        raise ValidationError(f"{name} must be one of: {', '.join(choices)}.")
    return value


def require_email(value):
    value = require_str(value, "Email", 3, 120).lower()
    if not EMAIL_RE.match(value):
        raise ValidationError("Enter a valid email address.")
    return value


def require_date(value, name="Date"):
    """A YYYY-MM-DD date string, validated without accepting garbage."""
    import datetime

    text = require_str(value, name, 10, 10)
    try:
        datetime.date.fromisoformat(text)
    except ValueError:
        raise ValidationError(f"{name} must be a date like 2026-12-20.") from None
    return text
