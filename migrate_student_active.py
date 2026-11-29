from sqlalchemy import inspect, text

from app import app, db


with app.app_context():
    if db.engine.dialect.name != "sqlite":
        raise RuntimeError("This migration script supports the current SQLite deployment only.")

    user_columns = {column["name"] for column in inspect(db.engine).get_columns("user")}
    if "is_active" in user_columns:
        print("User is_active column already exists; no migration needed.")
    else:
        with db.engine.begin() as connection:
            connection.execute(
                text("ALTER TABLE user ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT 1")
            )
        print("Added user.is_active. Existing accounts remain active.")
