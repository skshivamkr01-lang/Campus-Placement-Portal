# Small helpers to validate request data.
# Each parser raises ValueError with a user friendly message, the APIs turn it into a 400 response.

import re
from datetime import datetime, timezone

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PASSWORD_SPECIAL_CHARS = "@#$!&%*"


def parse_float(value, field, minimum=None, maximum=None, required=False):
    """'' / None -> None, otherwise a float inside [minimum, maximum]."""
    if value is None or (isinstance(value, str) and value.strip() == ""):
        if required:
            raise ValueError(f"{field} is required.")
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field} must be a number.")
    if minimum is not None and number < minimum:
        raise ValueError(f"{field} must be at least {minimum:g}.")
    if maximum is not None and number > maximum:
        raise ValueError(f"{field} must be at most {maximum:g}.")
    return number


def parse_int(value, field, minimum=None, maximum=None):
    number = parse_float(value, field, minimum, maximum)
    if number is None:
        return None
    if number != int(number):
        raise ValueError(f"{field} must be a whole number.")
    return int(number)


def parse_date(value, field):
    """'YYYY-MM-DD' -> date, '' / None -> None."""
    if not value:
        return None
    try:
        return datetime.strptime(str(value)[:10], "%Y-%m-%d").date()
    except ValueError:
        raise ValueError(f"{field} must be a valid date (YYYY-MM-DD).")


def parse_datetime(value, field):
    """ISO date-time ('YYYY-MM-DDTHH:MM') -> datetime, '' / None -> None."""
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value))
    except ValueError:
        raise ValueError(f"{field} must be a valid date and time.")


def is_valid_email(email):
    return bool(email and EMAIL_RE.match(email))


def password_error(password):
    """Same password rules as registration. Returns an error message or None."""
    if not password or len(password) < 6:
        return "Password length should be at least 6 characters."
    if not any(ch in PASSWORD_SPECIAL_CHARS for ch in password):
        return "Password must contain at least one special character."
    return None


def utc_iso(dt):
    """created_at / applied_at are filled by SQLite CURRENT_TIMESTAMP, which is UTC
    but stored without a timezone. Send them with "+00:00" so the browser converts
    them to the user's local time (otherwise IST users see times 5h30m early)."""
    if dt is None:
        return None
    return dt.replace(tzinfo=timezone.utc).isoformat()
