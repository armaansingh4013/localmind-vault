import base64
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from argon2.low_level import hash_secret_raw, Type


def derive_key(master_password: str, salt: bytes) -> bytes:
    return hash_secret_raw(
        secret=master_password.encode(),
        salt=salt,
        time_cost=3,
        memory_cost=65536,
        parallelism=2,
        hash_len=32,
        type=Type.ID,
    )


def encrypt_text(plain_text: str, master_password: str) -> dict:
    salt = os.urandom(16)
    nonce = os.urandom(12)
    key = derive_key(master_password, salt)

    aesgcm = AESGCM(key)
    cipher = aesgcm.encrypt(nonce, plain_text.encode(), None)

    return {
        "cipher_text": base64.b64encode(cipher).decode(),
        "salt": base64.b64encode(salt).decode(),
        "nonce": base64.b64encode(nonce).decode(),
    }


def decrypt_text(cipher_text: str, salt: str, nonce: str, master_password: str) -> str:
    key = derive_key(
        master_password,
        base64.b64decode(salt),
    )

    aesgcm = AESGCM(key)

    plain = aesgcm.decrypt(
        base64.b64decode(nonce),
        base64.b64decode(cipher_text),
        None,
    )

    return plain.decode()