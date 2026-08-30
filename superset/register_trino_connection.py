"""
Registriert Apache Trino als Datenquelle in Superset, falls noch nicht
vorhanden. Wird einmalig vom superset-init.sh Skript aufgerufen.
"""
import os

from superset.app import create_app

ICEBERG_CATALOG_NAME = os.environ.get("ICEBERG_CATALOG_NAME", "iceberg")
TRINO_URI = f"trino://admin@trino:8080/{ICEBERG_CATALOG_NAME}"

app = create_app()
with app.app_context():
    from superset import db
    from superset.models.core import Database

    existing = db.session.query(Database).filter_by(database_name="Trino - PKS").first()
    if existing is None:
        database = Database(
            database_name="Trino - PKS",
            sqlalchemy_uri=TRINO_URI,
            expose_in_sqllab=True,
            allow_run_async=True,
            allow_ctas=True,
            allow_cvas=True,
            allow_dml=False,
        )
        db.session.add(database)
        db.session.commit()
        print(f"Datenbankverbindung 'Trino - PKS' angelegt ({TRINO_URI}).")
    else:
        print("Datenbankverbindung 'Trino - PKS' existiert bereits, ueberspringe.")
