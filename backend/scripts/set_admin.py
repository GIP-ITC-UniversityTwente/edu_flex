"""Grant, revoke or list the admin role (F25): admins may change the course catalogue.

Run from backend/ (reads DATABASE_URL from .env):
    python -m scripts.set_admin list
    python -m scripts.set_admin grant someone@example.org
    python -m scripts.set_admin revoke someone@example.org

The user must have logged in once (the account must exist). Each change is one transaction.
"""
import argparse
import sys
from pathlib import Path

from dotenv import load_dotenv

BACKEND = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND / ".env")  # before src.config


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["list", "grant", "revoke"])
    parser.add_argument("email", nargs="?")
    args = parser.parse_args()
    if args.action != "list" and not args.email:
        parser.error("grant and revoke need an email")

    from src import create_app, db
    from src.models import AdminUser, User

    app = create_app()
    with app.app_context():
        if args.action == "list":
            rows = db.session.query(User.email, AdminUser.granted_at).join(
                AdminUser, AdminUser.user_id == User.id).order_by(User.email).all()
            for email, granted in rows:
                print(f"{email}\t{granted:%Y-%m-%d}")
            print(f"{len(rows)} admin(s)")
            return 0
        user = User.query.filter(db.func.lower(User.email) == args.email.lower()).one_or_none()
        if user is None:
            print(f"no user with email {args.email}; they must log in once first", file=sys.stderr)
            return 2
        grant = db.session.get(AdminUser, user.id)
        if args.action == "grant":
            if grant:
                print(f"{user.email} is already an admin")
                return 0
            db.session.add(AdminUser(user_id=user.id))
        else:
            if not grant:
                print(f"{user.email} is not an admin")
                return 0
            db.session.delete(grant)
        db.session.commit()
        print(f"{'granted' if args.action == 'grant' else 'revoked'}: {user.email}")
        return 0


if __name__ == "__main__":
    sys.exit(main())
