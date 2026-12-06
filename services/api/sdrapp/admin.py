"""Local-only account administration. Passwords never appear in process arguments."""

import argparse
import getpass
import re
import sys
from argon2 import PasswordHasher
from .config import Settings
from .db import Store, User, LoginSession


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["create-user", "set-password"])
    parser.add_argument("--username", required=True)
    parser.add_argument("--role", choices=["viewer", "operator", "admin"], default="admin")
    parser.add_argument("--password-stdin", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9_.-]{1,64}", args.username):
        parser.error("Invalid username")
    password = (
        sys.stdin.readline().rstrip("\n") if args.password_stdin else getpass.getpass("Password: ")
    )
    if not 12 <= len(password) <= 256:
        parser.error("Use a password of 12–256 characters")
    store = Store(Settings.from_env().data_dir)
    store.migrate()
    with store.session() as db:
        user = db.query(User).filter_by(username=args.username).first()
        if args.command == "create-user" and user:
            parser.error("Account already exists; use set-password deliberately")
        if args.command == "set-password" and not user:
            parser.error("Account does not exist")
        if not user:
            user = User(username=args.username, role=args.role, password_hash="")
            db.add(user)
        user.password_hash = PasswordHasher().hash(password)
        if user.id:
            db.query(LoginSession).filter_by(user_id=user.id).delete()
    print("Account updated; existing sessions revoked.")


if __name__ == "__main__":
    main()
