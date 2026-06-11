import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models import User
from app.services.user_profile import UserProfileService


def main():
    db = SessionLocal()
    try:
        service = UserProfileService(db)
        users = db.query(User).all()
        updated = 0
        for user in users:
            service.build_profile(user)
            updated += 1
        print(f"user_profiles: updated {updated}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
