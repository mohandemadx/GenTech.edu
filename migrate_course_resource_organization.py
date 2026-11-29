from sqlalchemy import inspect, text

from app import app, db


with app.app_context():
    columns = {column["name"] for column in inspect(db.engine).get_columns("course_resource")}
    changes = []
    if "category" not in columns:
        changes.append(
            ("category", "ALTER TABLE course_resource ADD COLUMN category VARCHAR(100) NOT NULL DEFAULT 'General'")
        )
    if "sort_order" not in columns:
        changes.append(
            ("sort_order", "ALTER TABLE course_resource ADD COLUMN sort_order INTEGER NOT NULL DEFAULT 0")
        )

    if changes:
        with db.engine.begin() as connection:
            for _, statement in changes:
                connection.execute(text(statement))
        print("Added course resource organization fields. Existing resources are in General with order 0.")
    else:
        print("Course resource organization fields already exist; no migration needed.")
