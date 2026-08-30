#!/bin/bash
set -e

echo ">>> Superset: Datenbank-Migration"
superset db upgrade

echo ">>> Superset: Admin-Benutzer anlegen (falls noch nicht vorhanden)"
superset fab create-admin \
    --username "${SUPERSET_ADMIN_USER}" \
    --firstname Admin \
    --lastname User \
    --email "${SUPERSET_ADMIN_EMAIL}" \
    --password "${SUPERSET_ADMIN_PASSWORD}" || true

echo ">>> Superset: init (Rollen, Berechtigungen, Beispiel-Dashboards)"
superset init

echo ">>> Superset: Trino-Datenquelle registrieren"
python3 /app/register_trino_connection.py

echo ">>> Superset-Init abgeschlossen."
