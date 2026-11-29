"""Graphiques matplotlib, enregistrés en PNG dans graphiques/."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # pas besoin de fenêtre : on enregistre directement les images
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np

DOSSIER = Path("graphiques")
COULEURS = ["#257de0", "#f47230"]  # une couleur fixe par devise, dans le même ordre partout
GRIS_TEXTE = "#555555"

plt.rcParams.update({
    "figure.dpi": 120,
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#bbbbbb",
    "axes.grid": True,
    "axes.grid.axis": "y",
    "grid.color": "#e6e6e6",
    "grid.linewidth": 0.8,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "xtick.color": GRIS_TEXTE,
    "ytick.color": GRIS_TEXTE,
})


MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin",
        "juil.", "août", "sept.", "oct.", "nov.", "déc."]


def _format_dates(ax):
    """Un repère par mois, avec les noms de mois en français."""
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: MOIS[mdates.num2date(x).month - 1]))


def _enregistrer(fig, nom):
    DOSSIER.mkdir(exist_ok=True)
    chemin = DOSSIER / nom
    fig.savefig(chemin, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return chemin


def evolution_avec_moyenne_mobile(series, fenetre=7):
    """Un panneau par devise : taux quotidien + moyenne mobile (échelles différentes, donc pas le même axe)."""
    fig, axes = plt.subplots(1, len(series), figsize=(12, 4.2), sharex=True)
    for ax, serie, couleur in zip(axes, series, COULEURS):
        taux = serie.taux
        ax.plot(taux.index, taux, color=couleur, linewidth=1, alpha=0.35, label="Taux quotidien")
        ax.plot(taux.index, taux.rolling(fenetre).mean(), color=couleur, linewidth=2,
                label=f"Moyenne mobile {fenetre} jours")
        ax.set_title(serie.paire)
        ax.set_ylabel(f"{serie.devise} pour 1 {serie.base}", color=GRIS_TEXTE)
        _format_dates(ax)
        ax.legend(frameon=False, loc="upper right", fontsize=9)
    fig.suptitle("Taux de référence BCE, 2026", x=0.01, ha="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    return _enregistrer(fig, "evolution.png")


def comparaison_base_100(series):
    """Les deux devises ramenées à 100 au premier jour : on compare des évolutions, pas des niveaux."""
    fig, ax = plt.subplots(figsize=(10, 4.8))
    for serie, couleur in zip(series, COULEURS):
        indice = serie.taux / serie.taux.iloc[0] * 100
        ax.plot(indice.index, indice, color=couleur, linewidth=2, label=serie.paire)
        # étiquette directe au bout de la courbe (en plus de la légende)
        ax.annotate(f"{serie.paire}  {indice.iloc[-1]:.1f}", xy=(indice.index[-1], indice.iloc[-1]),
                    xytext=(6, 0), textcoords="offset points", va="center", fontsize=9, color="#222222")
    ax.axhline(100, color="#999999", linewidth=1, linestyle="--")
    ax.set_title("Évolution comparée de l'euro (base 100 au 31/12/2025)")
    ax.set_ylabel("Indice (base 100)", color=GRIS_TEXTE)
    _format_dates(ax)
    ax.legend(frameon=False, loc="upper left")
    ax.margins(x=0.08)
    fig.tight_layout()
    return _enregistrer(fig, "base_100.png")


def histogramme_rendements(series):
    """Distribution des variations quotidiennes en %, une devise par panneau, même axe des x."""
    fig, axes = plt.subplots(1, len(series), figsize=(12, 4), sharex=True, sharey=True)
    # mêmes intervalles (bins) pour toutes les devises, sinon les barres ne sont pas comparables
    tous = [r for serie in series for r in serie.rendements()]
    bins = np.linspace(min(tous), max(tous), 26)
    for ax, serie, couleur in zip(axes, series, COULEURS):
        rendements = serie.rendements()
        ax.hist(rendements, bins=bins, color=couleur, edgecolor="white", linewidth=1)
        ax.axvline(0, color="#999999", linewidth=1)
        ax.set_title(f"{serie.paire} : variations quotidiennes")
        ax.set_xlabel("Variation sur un jour (%)", color=GRIS_TEXTE)
        ax.text(0.98, 0.95, f"Volatilité annualisée : {serie.volatilite_annualisee():.1f} %",
                transform=ax.transAxes, ha="right", va="top", fontsize=9, color="#222222")
    axes[0].set_ylabel("Nombre de jours", color=GRIS_TEXTE)
    fig.tight_layout()
    return _enregistrer(fig, "rendements.png")
