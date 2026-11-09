"""Point d'entree : ingestion -> process -> serving.

Usage :
    python main.py            # geolocalisation en ligne (avec cache)
    python main.py offline    # sans reseau : pays inconnus sauf cache
"""
import sys
from pathlib import Path

from ingestion import raw
from logger_config import get_logger
from process import extract_transforme, stats
from process.extract_transforme import FAILED
from process.geolocation import GeoLocator
from serving import dashboard

logger = get_logger("main")

BASE = Path(__file__).parent


def main(offline: bool = False) -> None:
    logger.info("Demarrage du pipeline (offline=%s)", offline)

    # 1. Ingestion
    data_dir = BASE / "data"
    rows = raw.to_rows(str(data_dir))
    if not rows:
        logger.error("Aucune ligne de log trouvee : arret")
        logger.error("Verifiez que le dossier 'data' existe et contient un fichier auth.log")
        return

    # 2. Process
    events = extract_transforme.extract_all(rows)
    failed_ips = [e.ip for e in events if e.kind == FAILED]
    geo = GeoLocator(BASE / "storage" / "ip_country.csv", offline=offline)
    countries = geo.resolve(failed_ips)
    result = stats.compute(events, countries)

    # 3. Serving
    dashboard.show(result, BASE / "storage" / "dashboard.txt")
    logger.info("Pipeline termine")


if __name__ == "__main__":
    main(offline="offline" in sys.argv[1:])