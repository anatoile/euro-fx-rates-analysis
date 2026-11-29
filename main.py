"""Outil en ligne de commande : récupérer, analyser et tracer les taux de change de la BCE.

Exemples (à lancer depuis la racine du projet) :
    python main.py tout
    python main.py recuperer --debut 2026-01-01 --fin 2026-09-01 --devises USD GBP
    python main.py analyser
    python main.py graphiques
"""

import argparse
import logging
from pathlib import Path

from taux_change import graphiques
from taux_change.api import recuperer_serie
from taux_change.donnees import (charger_csv, combler_jours_manquants,
                                 enregistrer_csv, json_vers_dataframe)
from taux_change.serie import SerieTaux

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
        "août", "septembre", "octobre", "novembre", "décembre"]


def configurer_logs():
    Path("logs").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[logging.FileHandler("logs/projet.log", encoding="utf-8")],
    )
    # Dans le terminal, on n'affiche que les avertissements et les erreurs
    console = logging.StreamHandler()
    console.setLevel(logging.WARNING)
    console.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
    logging.getLogger().addHandler(console)


def charger_series():
    df = charger_csv()
    return [SerieTaux(devise, df[devise]) for devise in df.columns]


# --- Les sous-commandes ---

def action_recuperer(args):
    donnees = recuperer_serie(args.debut, args.fin, args.devises, forcer=args.forcer)
    df = json_vers_dataframe(donnees, args.devises)
    chemin = enregistrer_csv(df)
    print(f"{len(df)} jours cotés ({df.index.min():%d/%m/%Y} → {df.index.max():%d/%m/%Y}), "
          f"devises : {', '.join(df.columns)}")
    print(f"Données enregistrées dans {chemin}")


def action_analyser(args):
    df = charger_csv()
    series = [SerieTaux(devise, df[devise]) for devise in df.columns]

    for serie in series:
        print(f"\n=== {serie.paire} ===")
        for indicateur, valeur in serie.resume().items():
            print(f"  {indicateur:<32}{valeur}")

    # Moyennes mensuelles sur un calendrier de jours ouvrés complet (jours fériés comblés)
    complet, nb_trous = combler_jours_manquants(df)
    mensuel = complet.resample("ME").mean()
    nb_jours = complet.resample("ME").size()
    print(f"\n=== Moyennes mensuelles ({nb_trous} jours fériés comblés par forward-fill) ===")
    print(f"  {'Mois':<22}" + "".join(f"{s.paire:>10}" for s in series))
    for date, jours in zip(mensuel.index, nb_jours):
        mois = f"{MOIS[date.month - 1]} {date.year} ({jours} j)"
        print(f"  {mois:<22}" + "".join(f"{mensuel.loc[date, s.devise]:>10.4f}" for s in series))

    if len(series) >= 2:
        a, b = series[0], series[1]
        correlation = a.rendements().corr(b.rendements())
        print(f"\nCorrélation des variations quotidiennes {a.paire} / {b.paire} : {correlation:.2f}")


def action_graphiques(args):
    series = charger_series()
    for chemin in (graphiques.evolution_avec_moyenne_mobile(series),
                   graphiques.comparaison_base_100(series),
                   graphiques.histogramme_rendements(series)):
        print(f"Graphique enregistré : {chemin}")


def action_tout(args):
    action_recuperer(args)
    action_analyser(args)
    print()
    action_graphiques(args)


def main():
    parser = argparse.ArgumentParser(description="Taux de change de référence de la BCE (API Frankfurter)")
    sous = parser.add_subparsers(dest="commande")

    options_api = argparse.ArgumentParser(add_help=False)
    options_api.add_argument("--debut", default="2026-01-01", help="date de début (AAAA-MM-JJ)")
    options_api.add_argument("--fin", default="2026-09-01", help="date de fin (AAAA-MM-JJ)")
    options_api.add_argument("--devises", nargs="+", default=["USD", "GBP"], help="devises face à l'euro")
    options_api.add_argument("--forcer", action="store_true", help="rappeler l'API même si un cache existe")

    sous.add_parser("recuperer", parents=[options_api], help="appeler l'API et écrire le CSV")
    sous.add_parser("analyser", help="statistiques, moyennes mensuelles, corrélation")
    sous.add_parser("graphiques", help="générer les graphiques PNG")
    sous.add_parser("tout", parents=[options_api], help="tout enchaîner")

    args = parser.parse_args()
    actions = {"recuperer": action_recuperer, "analyser": action_analyser,
               "graphiques": action_graphiques, "tout": action_tout}

    if args.commande not in actions:
        parser.print_help()
        return

    configurer_logs()
    try:
        actions[args.commande](args)
    except RuntimeError as e:
        print(f"Erreur : {e}")
    except FileNotFoundError:
        print("Pas encore de données : lancez d'abord  python main.py recuperer")


if __name__ == "__main__":
    main()
