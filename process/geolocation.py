"""Process : IP -> pays.

Sans package externe : module `urllib` de la bibliotheque standard + service
gratuit ip-api.com (batch de 100 IP par requete). Les resultats sont gardes
dans storage/ip_country.csv pour ne pas refaire les requetes a chaque lancement.
Si le reseau est indisponible, les IP non resolues sont comptees "Inconnu".
"""
import json
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

from logger_config import get_logger

logger = get_logger(__name__)

LOCAL = "Local"
UNKNOWN = "Inconnu"
API_URL = "http://ip-api.com/batch?fields=status,country,query"
BATCH_SIZE = 100
PAUSE_SECONDS = 4.5   # limite gratuite : 15 requetes/minute
PRIVATE_IP = re.compile(
    r"^(10\.|127\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|169\.254\.|::1$|fe80:|f[cd][0-9a-f]{2}:)",
    re.IGNORECASE,
)


class GeoLocator:
    def __init__(self, cache_path: Path, offline: bool = False) -> None:
        self.cache_path: Path = cache_path
        self.offline: bool = offline
        self.cache: dict[str, str] = self._load_cache()

    # ---------- cache ----------
    def _load_cache(self) -> dict[str, str]:
        cache: dict[str, str] = {}
        try:
            with open(self.cache_path, encoding="utf-8") as f:
                for line in f:
                    ip, sep, country = line.rstrip("\n").partition(";")
                    if sep:
                        cache[ip] = country
        except FileNotFoundError:
            logger.info("Pas encore de cache de geolocalisation")
        except OSError as e:
            logger.error("Lecture du cache impossible : %s", e)
        logger.info("Cache charge : %d IP", len(cache))
        return cache

    def _save_cache(self) -> None:
        try:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.cache_path, "w", encoding="utf-8") as f:
                for ip, country in sorted(self.cache.items()):
                    f.write(f"{ip};{country}\n")
        except OSError as e:
            logger.error("Ecriture du cache impossible : %s", e)

    # ---------- reseau ----------
    def _fetch_batch(self, ips: list[str]) -> dict[str, str]:
        """Interroge l'API pour <= 100 IP. Leve une exception en cas de probleme."""
        body = json.dumps(ips).encode("utf-8")
        request = urllib.request.Request(
            API_URL, data=body, headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(request, timeout=15) as response:
            data = json.loads(response.read().decode("utf-8"))
        result: dict[str, str] = {}
        for item in data:
            if item.get("status") == "success":
                result[item["query"]] = item["country"]
            else:
                logger.warning("IP non geolocalisable : %s", item.get("query"))
                result[item.get("query", "")] = UNKNOWN
        return result

    # ---------- API publique ----------
    def resolve(self, ips: list[str]) -> dict[str, str]:
        """Renvoie {ip: pays} pour toutes les IP demandees."""
        unique = sorted(set(ips))
        for ip in unique:
            if PRIVATE_IP.match(ip):
                self.cache[ip] = LOCAL

        missing = [ip for ip in unique if ip not in self.cache]
        logger.info("%d IP uniques, %d a resoudre", len(unique), len(missing))

        if missing and not self.offline:
            self._resolve_online(missing)
        elif missing:
            logger.warning("Mode hors-ligne : %d IP resteront 'Inconnu'", len(missing))

        return {ip: self.cache.get(ip, UNKNOWN) for ip in unique}

    def _resolve_online(self, missing: list[str]) -> None:
        for start in range(0, len(missing), BATCH_SIZE):
            batch = missing[start:start + BATCH_SIZE]
            try:
                self.cache.update(self._fetch_batch(batch))
            except urllib.error.HTTPError as e:
                logger.error("Erreur HTTP %s de l'API (limite atteinte ?) : arret", e.code)
                break
            except urllib.error.URLError as e:
                logger.error("Reseau indisponible : %s. Arret de la geolocalisation", e.reason)
                break
            except (json.JSONDecodeError, KeyError, TypeError) as e:
                logger.error("Reponse de l'API invalide : %s", e)
                break
            self._save_cache()  # sauvegarde au fur et a mesure
            if start + BATCH_SIZE < len(missing):
                time.sleep(PAUSE_SECONDS)
        self._save_cache()