-- Auszufuehren z.B. im Trino-CLI, in der Web-UI (localhost:8080) oder in
-- Superset -> SQL Lab -> Datenbank "Trino - PKS"

-- Schemata / Tabellen des Iceberg-Katalogs anzeigen
SHOW SCHEMAS FROM iceberg;
SHOW TABLES FROM iceberg.pks;

-- Struktur der Tabelle
DESCRIBE iceberg.pks.kriminalstatistik;

-- Erste Zeilen
SELECT * FROM iceberg.pks.kriminalstatistik LIMIT 20;

-- Entwicklung "Straftaten insgesamt" je Bundesland ueber die Jahre
SELECT jahr, bundesland, fallzahl_erfasst, aufklaerungsquote_prozent
FROM iceberg.pks.kriminalstatistik
WHERE straftatenschluessel = '000000'
ORDER BY bundesland, jahr;

-- Top-5 Straftaten nach Schadenssumme im letzten Jahr
SELECT straftat_bezeichnung, SUM(schadenssumme_eur) AS schaden_gesamt
FROM iceberg.pks.kriminalstatistik
WHERE jahr = (SELECT MAX(jahr) FROM iceberg.pks.kriminalstatistik)
GROUP BY straftat_bezeichnung
ORDER BY schaden_gesamt DESC
LIMIT 5;

-- Iceberg-spezifisch: Snapshots / Zeitreise der Tabelle
SELECT * FROM iceberg.pks."kriminalstatistik$snapshots";
SELECT * FROM iceberg.pks."kriminalstatistik$history";
