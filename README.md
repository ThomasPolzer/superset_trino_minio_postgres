# PKS-Lakehouse: MinIO + Iceberg + Postgres + Trino + Superset

Ein vollstaendiger, lokal lauffaehiger Data-Lakehouse-Stack mit synthetischen
Testdaten aus dem Bereich der **Polizeilichen Kriminalstatistik (PKS)**.

## Architektur

```
                    ┌────────────────────┐
                    │   generate_data.py  │  erzeugt PKS-Testdaten
                    │  (loader-Container) │  (CSV + Parquet)
                    └─────────┬────────────┘
                              │
              ┌───────────────┴───────────────┐
              ▼                                ▼
    s3://landing/pks/csv/            s3://landing/pks/parquet/     (Rohdaten in MinIO)
              │                                │
              └───────────────┬────────────────┘
                              │ load_to_lakehouse.py (pyiceberg)
                              ▼
                s3://warehouse/pks/kriminalstatistik   (Iceberg-Tabelle, Parquet + Metadaten)
                              ▲
                              │ Katalog-Metadaten (Namespaces, Tabellen, Snapshots)
                              │
                       ┌────────────┐
                       │  Postgres   │  <-- Iceberg JDBC-Katalog ("iceberg_catalog" DB)
                       │             │  <-- Superset-Metadaten   ("superset" DB)
                       └──────┬─────┘
                              │
                              ▼
                       ┌────────────┐        ┌───────────────┐
                       │   Trino     │◄──────►│   Superset     │
                       │ (SQL-Engine)│  SQL   │ (BI/Dashboards)│
                       └────────────┘        └───────────────┘
```

- **MinIO**: S3-kompatibler Objektspeicher mit zwei Buckets:
  - `landing`: Rohdaten der Testdaten als CSV und Parquet
  - `warehouse`: eigentlicher Iceberg-Table-Storage (Parquet-Datendateien + Metadaten/Manifeste)
- **Postgres**: dient als **Iceberg-Katalog** (JDBC-Catalog-Implementierung) - verwaltet
  Namespaces, Tabellen und Snapshot-Zeiger. Eine zweite Datenbank im selben
  Postgres-Server speichert die Superset-Metadaten (Dashboards, Nutzer, Charts).
- **Apache Iceberg**: Tabellenformat, das ueber Trino (Iceberg-Connector) und
  ueber den Python-Loader (pyiceberg) angesprochen wird. Beide nutzen denselben
  Katalog-Namen (`iceberg`), damit sie dieselben Tabellen sehen.
- **Trino**: SQL-Query-Engine, liest/schreibt die Iceberg-Tabellen direkt aus MinIO.
- **Superset**: BI-Frontend, verbindet sich per SQLAlchemy/Trino-Treiber mit Trino
  und ermoeglicht SQL Lab sowie Dashboards auf den PKS-Daten.

## Voraussetzungen

- Docker & Docker Compose (v2)
- ca. 4 GB RAM frei fuer die Container
- Freie Ports: 5432, 8080, 8088, 9000, 9001

## Start

```bash
cd pks-lakehouse
docker compose up -d --build
```

Reihenfolge (automatisch via `depends_on` gesteuert):

1. `postgres` startet, legt via Init-Skript die Datenbanken `iceberg_catalog`
   und `superset` an.
2. `minio` startet, `minio-init` legt die Buckets `landing` und `warehouse` an.
3. `trino` startet mit dem Iceberg-Katalog (`trino/catalog/iceberg.properties`),
   der auf Postgres und MinIO zeigt.
4. `loader` erzeugt die PKS-Testdaten, laedt CSV/Parquet nach MinIO (`landing`)
   und schreibt die Daten als Iceberg-Tabelle `pks.kriminalstatistik`
   (Storage in `warehouse`, Katalog in Postgres).
5. `superset` startet, `superset-init` fuehrt DB-Migration aus, legt den
   Admin-Benutzer an und registriert Trino automatisch als Datenquelle.

Fortschritt verfolgen:

```bash
docker compose logs -f loader
docker compose logs -f superset-init
```

## Zugriff

| Dienst              | URL                          | Zugangsdaten                                   |
|---------------------|------------------------------|-------------------------------------------------|
| MinIO Konsole       | http://localhost:9001        | siehe `.env` (`MINIO_ROOT_USER` / `..._PASSWORD`) |
| Trino Web-UI        | http://localhost:8080        | kein Login noetig (Standard: `admin`, ohne PW)   |
| Superset            | http://localhost:8088        | siehe `.env` (`SUPERSET_ADMIN_USER` / `..._PASSWORD`) |
| Postgres            | localhost:5432               | siehe `.env` (`POSTGRES_USER` / `..._PASSWORD`)  |

## Daten pruefen

**Rohdaten in MinIO:** MinIO-Konsole -> Bucket `landing` -> `pks/csv/` bzw. `pks/parquet/`.

**Iceberg-Tabelle via Trino-CLI oder Web-UI:**

```sql
SHOW TABLES FROM iceberg.pks;
SELECT * FROM iceberg.pks.kriminalstatistik LIMIT 20;
```

Weitere Beispielabfragen: [`trino/example_queries.sql`](trino/example_queries.sql).

**In Superset:**

1. Anmelden unter http://localhost:8088
2. Die Datenbankverbindung **"Trino - PKS"** ist bereits unter
   *Settings -> Database Connections* eingetragen.
3. Unter **SQL Lab** die Datenbank "Trino - PKS", Katalog `iceberg`, Schema
   `pks` auswaehlen und Queries gegen `kriminalstatistik` ausfuehren.
4. Optional: In SQL Lab per "Save as Dataset" oder unter *Datasets -> + Dataset*
   die Tabelle `iceberg.pks.kriminalstatistik` als Superset-Dataset anlegen und
   Charts/Dashboards darauf aufbauen.

## Datenmodell der Testdaten

Tabelle `iceberg.pks.kriminalstatistik` (rein synthetisch erzeugt, siehe
`loader/generate_data.py`):

| Spalte                          | Beschreibung                                          |
|----------------------------------|--------------------------------------------------------|
| jahr                              | Berichtsjahr (2015-2023)                               |
| bundesland                        | eines der 16 Bundeslaender                             |
| straftatenschluessel              | PKS-Schluesselnummer (fiktive Auswahl)                 |
| straftat_bezeichnung              | Klartext-Bezeichnung der Straftat                      |
| fallzahl_erfasst                  | Anzahl erfasster Faelle                                |
| fallzahl_aufgeklaert              | Anzahl aufgeklaerter Faelle                             |
| aufklaerungsquote_prozent         | Aufklaerungsquote in %                                  |
| versuchsanteil_prozent            | Anteil versuchter Taten in %                            |
| schadenssumme_eur                 | geschaetzte Schadenssumme in EUR                        |
| tatverdaechtige_gesamt            | Anzahl Tatverdaechtiger insgesamt                       |
| tatverdaechtige_maennlich/weiblich| Aufteilung nach Geschlecht                              |
| tatverdaechtige_deutsch/nichtdeutsch | Aufteilung nach Staatsangehoerigkeit (dt./nicht-dt.) |

> **Hinweis:** Die Daten sind zufaellig generiert und bilden **keine echten**
> Kriminalitaetszahlen ab. Sie dienen ausschliesslich zum Testen des
> Lakehouse-Stacks.

> **Hinweis zu `straftatenschluessel`:** Die Spalte enthaelt fuehrende Nullen
> (z.B. `"000000"`). Im Parquet-File und in der Iceberg-Tabelle bleibt der
> String-Typ korrekt erhalten. Wird die **CSV-Datei** mit einem generischen
> Tool eingelesen, muss die Spalte explizit als String interpretiert werden
> (z.B. `pd.read_csv(..., dtype={"straftatenschluessel": str})`), da CSV keine
> Typinformationen mitfuehrt.

## Neu-Laden / Zuruecksetzen der Testdaten

```bash
docker compose run --rm loader
```

## Alles stoppen / aufraeumen

```bash
docker compose down          # Container stoppen
docker compose down -v       # zusaetzlich alle Volumes (MinIO- und Postgres-Daten) loeschen
```

## Bekannte Stolpersteine

- **Trino-Healthcheck schlaegt fehl / "curl: command not found"**: Je nach
  Trino-Image-Version kann `curl` fehlen. Der Healthcheck kann in dem Fall aus
  `docker-compose.yml` entfernt werden, ohne die Funktion zu beeintraechtigen.
- **Superset findet Trino nicht sofort**: `superset-init` wartet auf
  `trino: service_healthy`. Falls der Healthcheck nicht greift, `superset-init`
  einfach erneut ausfuehren: `docker compose run --rm superset-init`.
- **Passwoerter**: Fuer den produktiven Einsatz unbedingt alle Werte in `.env`
  aendern, insbesondere `SUPERSET_SECRET_KEY` und alle Passwoerter.
