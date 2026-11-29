"""La classe SerieTaux : une devise, ses taux, et les indicateurs qu'on en tire."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

JOURS_DE_COTATION_PAR_AN = 252


@dataclass
class SerieTaux:
    """Série de taux EUR/devise (ex. EUR/USD = nombre de dollars pour 1 euro)."""

    devise: str
    taux: pd.Series  # index = dates, valeurs = taux
    base: str = "EUR"

    @property
    def paire(self):
        return f"{self.base}/{self.devise}"

    # --- Statistiques descriptives ---
    def moyenne(self):
        return self.taux.mean()

    def ecart_type(self):
        return self.taux.std()  # pandas divise par n - 1 (écart-type d'échantillon)

    def minimum(self):
        return self.taux.min(), self.taux.idxmin()

    def maximum(self):
        return self.taux.max(), self.taux.idxmax()

    def variation(self):
        """Variation en % entre le premier et le dernier taux de la période."""
        return (self.taux.iloc[-1] / self.taux.iloc[0] - 1) * 100

    def taux_a_date(self, date):
        """Taux à une date donnée (ou au dernier jour coté avant, si c'était férié)."""
        return self.taux.asof(pd.Timestamp(date))

    # --- Indicateurs de risque ---
    def rendements(self):
        """Variations quotidiennes en % (taux du jour / taux de la veille - 1)."""
        return self.taux.pct_change().dropna() * 100

    def volatilite_annualisee(self):
        """Écart-type des rendements quotidiens, ramené à l'année (× √252), en %."""
        return self.rendements().std() * np.sqrt(JOURS_DE_COTATION_PAR_AN)

    def pire_baisse_depuis_un_plus_haut(self):
        """Drawdown maximal en % : la plus forte chute depuis le plus haut précédent."""
        return ((self.taux / self.taux.cummax() - 1) * 100).min()

    def resume(self):
        mini, date_mini = self.minimum()
        maxi, date_maxi = self.maximum()
        rendements = self.rendements()
        return {
            "Jours cotés": len(self.taux),
            "Premier taux": f"{self.taux.iloc[0]:.4f} ({self.taux.index[0]:%d/%m/%Y})",
            "Dernier taux": f"{self.taux.iloc[-1]:.4f} ({self.taux.index[-1]:%d/%m/%Y})",
            "Variation sur la période": f"{self.variation():+.2f} %",
            "Moyenne": f"{self.moyenne():.4f}",
            "Écart-type": f"{self.ecart_type():.4f}",
            "Minimum": f"{mini:.4f} ({date_mini:%d/%m/%Y})",
            "Maximum": f"{maxi:.4f} ({date_maxi:%d/%m/%Y})",
            "Plus forte hausse sur un jour": f"{rendements.max():+.2f} % ({rendements.idxmax():%d/%m/%Y})",
            "Plus forte baisse sur un jour": f"{rendements.min():+.2f} % ({rendements.idxmin():%d/%m/%Y})",
            "Volatilité annualisée": f"{self.volatilite_annualisee():.2f} %",
            "Drawdown maximal": f"{self.pire_baisse_depuis_un_plus_haut():.2f} %",
        }
