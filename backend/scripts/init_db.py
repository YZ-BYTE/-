import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, SessionLocal
from app.models import User
from app.utils.security import get_password_hash

def init_database():
    print("创建数据库表...")
    Base.metadata.create_all(bind=engine)
    print("数据库表创建完成")

    db = SessionLocal()
    try:
        existing_user = db.query(User).filter(User.email == "admin@example.com").first()
        if not existing_user:
            print("创建默认管理员用户...")
            admin = User(
                email="admin@example.com",
                username="admin",
                password_hash=get_password_hash("admin123")
            )
            db.add(admin)
            db.commit()
            print("默认管理员用户创建完成: admin@example.com / admin123")
        else:
            print("管理员用户已存在")
    finally:
        db.close()

if __name__ == "__main__":
    init_database()
