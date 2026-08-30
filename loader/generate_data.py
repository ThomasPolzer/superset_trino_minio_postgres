"""
Erzeugt synthetische Testdaten im Stil der Polizeilichen Kriminalstatistik
(PKS) fuer die Jahre 2015-2023, alle 16 Bundeslaender und einen Ausschnitt
gaengiger Straftatenschluessel (angelehnt an den PKS-Straftatenkatalog).

Die Daten sind rein fiktiv/zufaellig erzeugt und dienen ausschliesslich als
Testdatensatz fuer den Lakehouse-Stack - sie bilden keine echten
Kriminalitaetszahlen ab.
"""
import random

import numpy as np
import pandas as pd

random.seed(42)
np.random.seed(42)

BUNDESLAENDER = [
    "Baden-Württemberg", "Bayern", "Berlin", "Brandenburg", "Bremen",
    "Hamburg", "Hessen", "Mecklenburg-Vorpommern", "Niedersachsen",
    "Nordrhein-Westfalen", "Rheinland-Pfalz", "Saarland", "Sachsen",
    "Sachsen-Anhalt", "Schleswig-Holstein", "Thüringen",
]

# grobe Einwohnerzahlen (in Mio.) zur Skalierung plausibler Fallzahlen
EINWOHNER_MIO = {
    "Baden-Württemberg": 11.1, "Bayern": 13.2, "Berlin": 3.7,
    "Brandenburg": 2.5, "Bremen": 0.68, "Hamburg": 1.9, "Hessen": 6.3,
    "Mecklenburg-Vorpommern": 1.6, "Niedersachsen": 8.0,
    "Nordrhein-Westfalen": 17.9, "Rheinland-Pfalz": 4.1, "Saarland": 0.98,
    "Sachsen": 4.0, "Sachsen-Anhalt": 2.2, "Schleswig-Holstein": 2.9,
    "Thüringen": 2.1,
}

# (Straftatenschluessel, Bezeichnung, mittlere Faelle je 100.000 Einwohner,
#  typische Aufklaerungsquote in %)
STRAFTATEN = [
    ("000000", "Straftaten insgesamt",                    7800, 58),
    ("010000", "Straftaten gegen das Leben",                  1.2, 96),
    ("221000", "Koerperverletzung, vorsaetzlich",            520, 88),
    ("235000", "Raub, räuberische Erpressung",                45, 55),
    ("435000", "Diebstahl insgesamt",                       2100, 32),
    ("436000", "Wohnungseinbruchdiebstahl",                  110, 18),
    ("512000", "Betrug (allgemein)",                         900, 78),
    ("517500", "Computerbetrug",                             130, 40),
    ("620000", "Sachbeschädigung",                           620, 28),
    ("674000", "Rauschgiftdelikte",                          390, 92),
    ("725000", "Straftaten gegen das Waffengesetz",           40, 94),
    ("891000", "Cybercrime im engeren Sinne",                 95, 33),
    ("232000", "Erpressung",                                  12, 60),
    ("311000", "Diebstahl von Kraftwagen",                    35, 25),
    ("330000", "Ladendiebstahl",                              480, 90),
]

JAHRE = list(range(2015, 2024))


def erzeuge_datensatz() -> pd.DataFrame:
    zeilen = []
    for jahr in JAHRE:
        # leichter Gesamttrend: Faelle sinken tendenziell leicht ueber die Jahre,
        # mit zufaelligem Rauschen, damit die Daten nicht komplett linear sind
        jahres_trend = 1.0 - 0.01 * (jahr - 2015) + np.random.normal(0, 0.03)

        for bundesland in BUNDESLAENDER:
            einwohner = EINWOHNER_MIO[bundesland] * 1_000_000

            for schluessel, bezeichnung, faelle_je_100k, aufklaerung_basis in STRAFTATEN:
                rauschen = np.random.normal(1.0, 0.12)
                fallzahl_erfasst = max(
                    0,
                    int(einwohner / 100_000 * faelle_je_100k * jahres_trend * rauschen),
                )

                aufklaerungsquote = float(
                    np.clip(np.random.normal(aufklaerung_basis, 4), 1, 100)
                )
                fallzahl_aufgeklaert = int(round(fallzahl_erfasst * aufklaerungsquote / 100))

                versuchsanteil = float(np.clip(np.random.normal(8, 3), 0, 40))

                tatverdaechtige_gesamt = int(
                    round(fallzahl_aufgeklaert * np.random.uniform(0.7, 1.3))
                )
                anteil_maennlich = float(np.clip(np.random.normal(76, 5), 40, 97))
                tatverdaechtige_maennlich = int(
                    round(tatverdaechtige_gesamt * anteil_maennlich / 100)
                )
                tatverdaechtige_weiblich = tatverdaechtige_gesamt - tatverdaechtige_maennlich

                anteil_nichtdeutsch = float(np.clip(np.random.normal(28, 8), 0, 90))
                tatverdaechtige_nichtdeutsch = int(
                    round(tatverdaechtige_gesamt * anteil_nichtdeutsch / 100)
                )
                tatverdaechtige_deutsch = tatverdaechtige_gesamt - tatverdaechtige_nichtdeutsch

                schaden_basis = {
                    "512000": 4500, "517500": 2200, "436000": 6500, "235000": 800,
                }.get(schluessel, 150)
                schadenssumme_eur = float(
                    round(fallzahl_erfasst * schaden_basis * np.random.uniform(0.5, 1.5), 2)
                )

                zeilen.append(
                    {
                        "jahr": jahr,
                        "bundesland": bundesland,
                        "straftatenschluessel": schluessel,
                        "straftat_bezeichnung": bezeichnung,
                        "fallzahl_erfasst": fallzahl_erfasst,
                        "fallzahl_aufgeklaert": fallzahl_aufgeklaert,
                        "aufklaerungsquote_prozent": round(aufklaerungsquote, 1),
                        "versuchsanteil_prozent": round(versuchsanteil, 1),
                        "schadenssumme_eur": schadenssumme_eur,
                        "tatverdaechtige_gesamt": tatverdaechtige_gesamt,
                        "tatverdaechtige_maennlich": tatverdaechtige_maennlich,
                        "tatverdaechtige_weiblich": tatverdaechtige_weiblich,
                        "tatverdaechtige_deutsch": tatverdaechtige_deutsch,
                        "tatverdaechtige_nichtdeutsch": tatverdaechtige_nichtdeutsch,
                    }
                )

    df = pd.DataFrame(zeilen)
    df = df.sort_values(["jahr", "bundesland", "straftatenschluessel"]).reset_index(drop=True)
    return df


if __name__ == "__main__":
    df = erzeuge_datensatz()
    # Hinweis: "straftatenschluessel" enthaelt fuehrende Nullen (z.B. "000000").
    # Im Parquet-File bleibt der String-Typ erhalten. Beim Einlesen der CSV-Datei
    # muss die Spalte explizit als String gelesen werden
    # (z.B. pd.read_csv(..., dtype={"straftatenschluessel": str})), da CSV an
    # sich keine Typinformation transportiert und generische CSV-Reader die
    # fuehrenden Nullen sonst verlieren.
    df.to_csv("/tmp/pks_testdaten.csv", index=False)
    df.to_parquet("/tmp/pks_testdaten.parquet", index=False)
    print(f"{len(df):,} Zeilen erzeugt.")
    print(df.head())
