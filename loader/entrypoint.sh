#!/bin/bash
set -e

echo ">>> Erzeuge PKS-Testdaten (CSV + Parquet) ..."
python3 generate_data.py

echo ">>> Lade Rohdaten nach MinIO und schreibe Iceberg-Tabelle ..."
python3 load_to_lakehouse.py

echo ">>> Loader abgeschlossen."
