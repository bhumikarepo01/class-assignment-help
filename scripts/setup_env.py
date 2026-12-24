"""Generate a local .env without exposing a secret or replacing an existing file."""

import os
from pathlib import Path
import secrets

root = Path(__file__).resolve().parent.parent
env_file = root / ".env"

try:
    descriptor = os.open(env_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
except FileExistsError:
    print(".env already exists; no changes made.")
else:
    with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as file:
        file.write(
            f"DJANGO_SECRET_KEY={secrets.token_urlsafe(48)}\n"
            "DJANGO_DEBUG=True\n"
            "DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,[::1]\n"
        )
    print("Local .env created. Do not commit this file.")
