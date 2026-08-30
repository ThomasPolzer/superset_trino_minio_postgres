import os

POSTGRES_USER = os.environ.get("POSTGRES_USER")
POSTGRES_PASSWORD = os.environ.get("POSTGRES_PASSWORD")
POSTGRES_SUPERSET_DB = os.environ.get("POSTGRES_SUPERSET_DB", "superset")

SQLALCHEMY_DATABASE_URI = (
    f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}"
    f"@postgres:5432/{POSTGRES_SUPERSET_DB}"
)

SECRET_KEY = os.environ.get("SUPERSET_SECRET_KEY", "please_change_me")

FEATURE_FLAGS = {
    "ENABLE_TEMPLATE_PROCESSING": True,
}
