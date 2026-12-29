import getpass
import json
import os
import sys
from pathlib import Path

from django.core.exceptions import ValidationError
from django.core.validators import validate_email


def main():
    if not sys.stdin.isatty():
        raise SystemExit("Gunakan terminal Bash pribadi yang interaktif.")
    target = Path.home() / ".saku-brevo.json"
    if target.exists():
        raise SystemExit("Konfigurasi sudah ada. Tidak ada berkas yang ditimpa.")
    sender = input("Email pengirim terverifikasi di Brevo: ").strip()
    try:
        validate_email(sender)
    except ValidationError:
        raise SystemExit("Format email tidak valid.")
    key = getpass.getpass("Tempel API Key lengkap (tidak ditampilkan), lalu Enter: ").strip()
    if not key or "*" in key or not key.isascii() or not key.isprintable() or " " in key:
        raise SystemExit("Gunakan kunci lengkap, bukan teks yang disamarkan.")
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as output:
        json.dump({"sender": sender, "key": key}, output)
    print("Konfigurasi tersimpan. Pengiriman belum diuji.")


if __name__ == "__main__":
    main()
