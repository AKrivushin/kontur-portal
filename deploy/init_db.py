#!/usr/bin/env python3
"""Одноразовая инициализация учебной базы для контейнерной публикации."""

import getpass
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP_DIR = HERE.parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

import server


def main() -> int:
    data_dir = Path(os.environ.get("PORTAL_DATA_DIR", "/app/runtime"))
    db = data_dir / "portal.sqlite3"

    if db.exists():
        print(f"База уже существует: {db}. Повторная инициализация не требуется.")
        return 0

    password = os.environ.get("PORTAL_INITIAL_PASSWORD") or None
    if password is None:
        password = getpass.getpass("Учебный пароль (от 10 символов): ")
        repeat = getpass.getpass("Повторите пароль: ")
        if password != repeat:
            print("Пароли не совпадают. База не создана.", file=sys.stderr)
            return 1

    try:
        server.initialize(db, password)
    except ValueError as error:
        print(f"Не удалось создать базу: {error}", file=sys.stderr)
        return 1
    finally:
        password = None

    print(f"База создана: {db}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
