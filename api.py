"""Récupération des taux de change de référence de la BCE via l'API Frankfurter.

L'appel est protégé par try/except, journalisé avec logging, et la réponse
brute est mise en cache dans donnees/cache/ : si l'API ne répond pas, on
retombe sur la dernière réponse enregistrée.
"""

import json
import logging
import urllib.error
import urllib.request
from pathlib import Path

URL_API = "https://api.frankfurter.dev/v1"  # l'ancienne adresse api.frankfurter.app redirige ici
DOSSIER_CACHE = Path("donnees/cache")

log = logging.getLogger(__name__)


def construire_url(debut, fin, devises, base="EUR"):
    """Construit l'URL d'une série historique, ex. /2026-01-01..2026-09-01?from=EUR&to=GBP,USD."""
    return f"{URL_API}/{debut}..{fin}?from={base}&to={','.join(devises)}"


def chemin_cache(debut, fin, devises, base="EUR"):
    """Un fichier de cache par requête, pour ne jamais mélanger deux périodes."""
    return DOSSIER_CACHE / f"{base}_{'-'.join(devises)}_{debut}_{fin}.json"


def appeler_api(url, timeout=10):
    """Appelle l'API et renvoie le JSON sous forme de dictionnaire, ou None en cas d'erreur."""
    log.info("Appel de l'API : %s", url)
    requete = urllib.request.Request(url, headers={"User-Agent": "taux-de-change-bce"})
    try:
        with urllib.request.urlopen(requete, timeout=timeout) as reponse:
            donnees = json.loads(reponse.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        # Le serveur a répondu, mais a refusé la demande (403, 404, 500…)
        log.error("Erreur HTTP %s pour %s", e.code, url)
        return None
    except urllib.error.URLError as e:
        # Pas de réponse du tout : pas de réseau, DNS, timeout…
        log.error("API injoignable : %s", e.reason)
        return None
    except json.JSONDecodeError:
        log.error("La réponse de l'API n'est pas du JSON valide")
        return None
    else:
        log.info("Réponse reçue : %d dates", len(donnees.get("rates", {})))
        return donnees
    finally:
        log.info("Fin de la tentative d'appel")


def recuperer_serie(debut, fin, devises, base="EUR", forcer=False):
    """Renvoie la série des taux, depuis le cache ou depuis l'API.

    - si le cache existe et que forcer=False : on lit le cache (pas d'appel réseau) ;
    - sinon on appelle l'API et on met à jour le cache ;
    - si l'API échoue mais qu'un cache existe : on utilise le cache en prévenant.
    """
    devises = sorted(d.upper() for d in devises)
    fichier = chemin_cache(debut, fin, devises, base)

    if fichier.exists() and not forcer:
        log.info("Lecture du cache %s", fichier)
        return json.loads(fichier.read_text(encoding="utf-8"))

    donnees = appeler_api(construire_url(debut, fin, devises, base))

    if donnees is None:
        if fichier.exists():
            log.warning("API indisponible : utilisation du cache %s", fichier)
            return json.loads(fichier.read_text(encoding="utf-8"))
        raise RuntimeError("Impossible de récupérer les taux (API injoignable et aucun cache).")

    DOSSIER_CACHE.mkdir(parents=True, exist_ok=True)
    fichier.write_text(json.dumps(donnees, indent=2), encoding="utf-8")
    log.info("Cache mis à jour : %s", fichier)
    return donnees
