import re
from sqlalchemy.orm import Session

from app.core.security import encrypt_text
from app.models.vault import VaultItem
from app.core.security import decrypt_text

def looks_like_vault_message(text: str) -> bool:
    lower = text.lower()
    return any(word in lower for word in ["password", "pass", "pwd", "username", "login"])


def extract_vault_data(text: str) -> dict:
    lower = text.lower()

    service = "Unknown Service"
    username = None
    email = None
    password = None

    email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", text)
    if email_match:
        email = email_match.group(0)

    password_match = re.search(r"(password|pass|pwd)\s*(is|=|:)?\s*([^\s,]+)", lower)
    if password_match:
        password = password_match.group(3)

    username_match = re.search(r"(username|user)\s*(is|=|:)?\s*([^\s,]+)", text, re.IGNORECASE)
    if username_match:
        username = username_match.group(3)

    service_match = re.search(
    r"(.+?)\s+(username|user|email|password|pass|pwd)",
    text,
    re.IGNORECASE,
)

    if service_match:
        service = service_match.group(1).strip().title()

    return {
        "service": service,
        "username": username,
        "email": email,
        "password": password,
    }


def save_vault_item(db: Session, text: str, master_password: str) -> VaultItem:
    data = extract_vault_data(text)

    if not data["password"]:
        raise ValueError("Password not found in message")

    encrypted = encrypt_text(data["password"], master_password)

    item = VaultItem(
        service=data["service"],
        username=data["username"],
        email=data["email"],
        password_cipher=encrypted["cipher_text"],
        salt=encrypted["salt"],
        nonce=encrypted["nonce"],
    )

    db.add(item)
    db.commit()
    db.refresh(item)

    return item



def find_vault_item(db: Session, question: str) -> VaultItem | None:
    lower = question.lower()
    items = db.query(VaultItem).all()

    for item in items:
        searchable = " ".join(
            [
                item.service or "",
                item.username or "",
                item.email or "",
            ]
        ).lower()

        # exact-ish match
        if item.service and item.service.lower() in lower:
            return item

        # word overlap match
        question_words = set(lower.replace("?", "").split())
        item_words = set(searchable.split())

        common_words = question_words.intersection(item_words)

        if len(common_words) >= 1:
            return item

    return None


def decrypt_vault_item(item: VaultItem, master_password: str):
    password = decrypt_text(
        cipher_text=item.password_cipher,
        salt=item.salt,
        nonce=item.nonce,
        master_password=master_password,
    )

    return {
        "service": item.service,
        "username": item.username,
        "email": item.email,
        "password": password,
    }