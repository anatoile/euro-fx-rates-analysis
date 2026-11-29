# Taux de change de l'euro : récupération et analyse des taux de référence de la BCE

Un outil en Python qui interroge l'API publique [Frankfurter](https://frankfurter.dev) (taux de référence publiés chaque jour ouvré par la Banque centrale européenne), stocke les données, puis analyse l'évolution de l'euro face au dollar (EUR/USD) et à la livre sterling (EUR/GBP) : statistiques, indicateurs de risque et graphiques.

Période étudiée par défaut : du 1er janvier au 1er septembre 2026 (171 jours de cotation).

![Évolution des taux avec moyenne mobile](graphiques/evolution.png)

## Résultats

| Indicateur | EUR/USD | EUR/GBP |
|---|---|---|
| Premier taux (31/12/2025) | 1,1750 | 0,8726 |
| Dernier taux (01/09/2026) | 1,1590 | 0,85655 |
| Variation sur la période | −1,36 % | −1,84 % |
| Moyenne | 1,1624 | 0,8640 |
| Plus haut | 1,1974 (28/01) | 0,8763 (27/02) |
| Plus bas | 1,1340 (24/06) | 0,84873 (16/07) |
| Volatilité annualisée | 5,8 % | 3,1 % |
| Drawdown maximal | −5,3 % | −3,1 % |

Ce qu'on en retient :

- L'euro termine la période en légère baisse face aux deux devises. Face au dollar, le parcours est nettement plus agité : un pic fin janvier, un creux fin juin (−5,3 % depuis le plus haut), puis un rebond en août.
- L'EUR/USD est presque deux fois plus volatil que l'EUR/GBP (5,8 % contre 3,1 % par an). C'est logique : la zone euro et le Royaume-Uni sont des économies très liées, alors que l'EUR/USD réagit aux écarts de politique monétaire entre la BCE et la Fed.
- Les variations quotidiennes des deux paires sont quasiment indépendantes (corrélation de 0,05) : un jour où l'euro monte face au dollar ne dit presque rien de son mouvement face à la livre.

![Base 100](graphiques/base_100.png)

![Distribution des variations quotidiennes](graphiques/rendements.png)

## Installation et utilisation

```bash
git clone https://github.com/<votre-compte>/taux-de-change-bce.git
cd taux-de-change-bce
pip install -r requirements.txt

python main.py tout          # récupère les données, affiche l'analyse et génère les graphiques
```

Chaque étape peut aussi être lancée séparément :

```bash
python main.py recuperer --debut 2025-01-01 --fin 2025-12-31 --devises USD GBP JPY
python main.py analyser
python main.py graphiques
```

La réponse de l'API est mise en cache dans `donnees/cache/` : sans connexion, ou si l'API ne répond pas, le programme repart de la dernière réponse enregistrée. `--forcer` permet de rappeler l'API même si un cache existe. Chaque exécution est journalisée dans `logs/projet.log`.

## Organisation du code

```
main.py                    outil en ligne de commande (argparse)
taux_change/
    api.py                 appel HTTP (urllib), gestion des erreurs, logging, cache JSON
    donnees.py             JSON → DataFrame pandas, CSV, calendrier des jours ouvrés
    serie.py               classe SerieTaux : statistiques et indicateurs de risque
    graphiques.py          graphiques matplotlib
donnees/
    cache/                 réponse brute de l'API
    taux.csv               taux nettoyés (une colonne par devise)
graphiques/                images générées
```

## Choix de méthode

- **Jours fériés.** La BCE ne publie pas de taux les jours fériés (1er janvier, Vendredi saint, lundi de Pâques, 1er mai). Pour les moyennes mensuelles, la série est recalée sur un calendrier de jours ouvrés et ces jours sont comblés avec le dernier taux connu (*forward-fill*), ce qui revient à supposer que le taux n'a pas bougé. Les statistiques descriptives et la volatilité, elles, sont calculées sur les seuls jours réellement cotés, pour ne pas introduire de fausses variations nulles.
- **Volatilité annualisée.** C'est l'écart-type des variations quotidiennes multiplié par √252 (nombre approximatif de jours de cotation dans une année). Ce calcul suppose que les variations d'un jour à l'autre sont indépendantes.
- **Drawdown maximal.** C'est la plus forte baisse enregistrée depuis un plus haut précédent. Il mesure la pire perte qu'aurait subie un investisseur entré au mauvais moment.
- **Base 100.** Les deux paires n'ont pas le même niveau (≈ 1,16 contre ≈ 0,86). Les ramener à 100 au premier jour permet de comparer leurs évolutions sur un seul axe.

## Contexte

Ce projet a été réalisé dans le cadre du cours de Python du Magistère Banque Finance Assurance (Université Paris-Dauphine). La première version était un travail de groupe, mené avec Léopold, Eliott et Robin et réparti sur plusieurs séances. Ce dépôt en est ma version personnelle : j'ai réuni le code en un seul outil et j'ai ajouté les indicateurs de risque (volatilité, drawdown, corrélation) ainsi que la comparaison en base 100.

Technologies : Python, pandas, NumPy, matplotlib, urllib, argparse, logging.
