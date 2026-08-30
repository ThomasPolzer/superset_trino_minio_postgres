"""
1. Laedt die von generate_data.py erzeugten CSV- und Parquet-Dateien in den
   MinIO-Bucket "landing" hoch (Rohdaten-Ablage).
2. Erstellt/befuellt ueber pyiceberg eine Apache-Iceberg-Tabelle
   iceberg://pks.kriminalstatistik im Bucket "warehouse". Als Katalog dient
   Postgres (JDBC-Katalog) - identisch zu dem Katalog, den auch Trino nutzt.
"""
import os

import boto3
import pandas as pd
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog

MINIO_ENDPOINT = os.environ["MINIO_ENDPOINT"]
MINIO_ROOT_USER = os.environ["MINIO_ROOT_USER"]
MINIO_ROOT_PASSWORD = os.environ["MINIO_ROOT_PASSWORD"]
BUCKET_LANDING = os.environ["MINIO_BUCKET_LANDING"]
BUCKET_WAREHOUSE = os.environ["MINIO_BUCKET_WAREHOUSE"]

POSTGRES_USER = os.environ["POSTGRES_USER"]
POSTGRES_PASSWORD = os.environ["POSTGRES_PASSWORD"]
POSTGRES_ICEBERG_DB = os.environ["POSTGRES_ICEBERG_DB"]

CATALOG_NAME = os.environ.get("ICEBERG_CATALOG_NAME", "iceberg")

CSV_PATH = "/tmp/pks_testdaten.csv"
PARQUET_PATH = "/tmp/pks_testdaten.parquet"


def upload_rohdaten_zu_minio():
    s3 = boto3.client(
        "s3",
        endpoint_url=MINIO_ENDPOINT,
        aws_access_key_id=MINIO_ROOT_USER,
        aws_secret_access_key=MINIO_ROOT_PASSWORD,
    )
    s3.upload_file(CSV_PATH, BUCKET_LANDING, "pks/csv/pks_testdaten.csv")
    s3.upload_file(PARQUET_PATH, BUCKET_LANDING, "pks/parquet/pks_testdaten.parquet")
    print(
        f"Rohdaten hochgeladen nach "
        f"s3://{BUCKET_LANDING}/pks/csv/ und s3://{BUCKET_LANDING}/pks/parquet/"
    )


def schreibe_iceberg_tabelle():
    catalog = SqlCatalog(
        CATALOG_NAME,
        **{
            "uri": (
                f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}"
                f"@postgres:5432/{POSTGRES_ICEBERG_DB}"
            ),
            "warehouse": f"s3://{BUCKET_WAREHOUSE}/",
            "s3.endpoint": MINIO_ENDPOINT,
            "s3.access-key-id": MINIO_ROOT_USER,
            "s3.secret-access-key": MINIO_ROOT_PASSWORD,
            "s3.region": "us-east-1",
            "s3.force-virtual-addressing": "false",
        },
    )

    namespace = "pks"
    if (namespace,) not in catalog.list_namespaces():
        catalog.create_namespace(namespace)
        print(f"Namespace '{namespace}' angelegt.")

    df = pd.read_parquet(PARQUET_PATH)
    arrow_tabelle = pa.Table.from_pandas(df, preserve_index=False)

    table_identifier = f"{namespace}.kriminalstatistik"
    if catalog.table_exists(table_identifier):
        print(f"Tabelle {table_identifier} existiert bereits - wird ueberschrieben.")
        tabelle = catalog.load_table(table_identifier)
        tabelle.delete()
        tabelle.append(arrow_tabelle)
    else:
        tabelle = catalog.create_table(table_identifier, schema=arrow_tabelle.schema)
        tabelle.append(arrow_tabelle)
        print(f"Tabelle {table_identifier} angelegt und befuellt.")

    print(f"{len(df):,} Zeilen in Iceberg-Tabelle '{table_identifier}' geschrieben.")
    print(f"Katalog: Postgres ({POSTGRES_ICEBERG_DB}) | Warehouse: s3://{BUCKET_WAREHOUSE}/")


if __name__ == "__main__":
    upload_rohdaten_zu_minio()
    schreibe_iceberg_tabelle()
