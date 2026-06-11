from app.database import engine, get_db, SessionLocal

def test_database_connection():
    db = SessionLocal()
    assert db is not None
    db.close()

def test_get_db():
    for db in get_db():
        assert db is not None
        break
