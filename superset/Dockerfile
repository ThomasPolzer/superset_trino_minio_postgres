FROM apache/superset:3.1.3

USER root

# Treiber fuer die Trino- bzw. Postgres-Anbindung
RUN pip install --no-cache-dir \
        trino==0.330.0 \
        sqlalchemy-trino==0.5.0 \
        psycopg2-binary==2.9.9

USER superset
