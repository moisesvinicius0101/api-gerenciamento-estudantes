import re
import unicodedata


DISPOSABLE_EMAIL_DOMAINS = frozenset(
    {
        "10minutemail.com",
        "dispostable.com",
        "fakeinbox.com",
        "emailondeck.com",
        "getairmail.com",
        "getnada.com",
        "guerrillamail.com",
        "mailnesia.com",
        "maildrop.cc",
        "mailinator.com",
        "mailinator.net",
        "mintemail.com",
        "mohmal.com",
        "sharklasers.com",
        "tempmail.com",
        "temp-mail.io",
        "temp-mail.org",
        "throwawaymail.com",
        "trashmail.com",
        "yopmail.com",
    }
)

_NAME_PART = re.compile(r"^[^\W\d_]+(?:['’-][^\W\d_]+)*$", re.UNICODE)


def validate_person_name(value: str) -> str:
    normalized = unicodedata.normalize("NFC", value.strip())
    words = normalized.split()
    if len(words) < 2 or any(not _NAME_PART.fullmatch(word) for word in words):
        raise ValueError("Informe nome e sobrenome usando apenas letras.")
    return " ".join(words)


def validate_permanent_email(value: str) -> str:
    domain = str(value).rsplit("@", 1)[-1].rstrip(".").lower()
    if any(
        domain == blocked or domain.endswith(f".{blocked}")
        for blocked in DISPOSABLE_EMAIL_DOMAINS
    ):
        raise ValueError("Use um e-mail permanente.")
    return str(value)


def validate_strong_password(value: str) -> str:
    if not any(char.isupper() for char in value):
        raise ValueError("A senha precisa conter uma letra maiúscula.")
    if not any(char.isdigit() for char in value):
        raise ValueError("A senha precisa conter um número.")
    if not any(not char.isalnum() and not char.isspace() for char in value):
        raise ValueError("A senha precisa conter um símbolo.")
    return value
