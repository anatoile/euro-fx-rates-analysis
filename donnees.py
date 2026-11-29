"""Passage de la réponse JSON de l'API à un tableau pandas, et nettoyage."""

from pathlib import Path

import pandas as pd

CHEMIN_CSV = Path("donnees/taux.csv")


def json_vers_dataframe(donnees, devises=None):
    """Transforme {"rates": {"2026-01-02": {"USD": 1.17, "GBP": 0.85}, ...}} en DataFrame.

    Résultat : une ligne par date (index), une colonne par devise, dans l'ordre demandé.
    """
    df = pd.DataFrame.from_dict(donnees["rates"], orient="index")
    df.index = pd.to_datetime(df.index)
    df.index.name = "date"
    colonnes = [d.upper() for d in devises] if devises else sorted(df.columns)
    return df.sort_index()[colonnes]


def enregistrer_csv(df, chemin=CHEMIN_CSV):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(chemin)
    return chemin


def charger_csv(chemin=CHEMIN_CSV):
    return pd.read_csv(chemin, index_col="date", parse_dates=True)


def combler_jours_manquants(df):
    """Recale la série sur un calendrier de jours ouvrés et comble les trous (forward-fill).

    La BCE ne publie pas de taux les jours fériés (1er janvier, Pâques, 1er mai…).
    On suppose que le taux n'a pas bougé ce jour-là : on recopie le dernier taux connu.
    Renvoie le tableau complet et le nombre de jours comblés.
    """
    calendrier = pd.bdate_range(df.index.min(), df.index.max(), name="date")
    complet = df.reindex(calendrier)
    nb_trous = int(complet.isna().any(axis=1).sum())
    return complet.ffill(), nb_trous
