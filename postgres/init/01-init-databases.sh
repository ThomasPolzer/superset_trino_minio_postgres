#!/bin/bash
# Wird beim allerersten Start des Postgres-Containers automatisch ausgefuehrt
# (Postgres-Image fuehrt alle Skripte in /docker-entrypoint-initdb.d/ aus).
# Legt zwei getrennte Datenbanken an:
#   1. iceberg_catalog -> JDBC-Katalog fuer Apache Iceberg
#   2. superset         -> Metadaten-DB fuer Apache Superset
set -e

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    CREATE DATABASE ${POSTGRES_ICEBERG_DB};
    CREATE DATABASE ${POSTGRES_SUPERSET_DB};
EOSQL
