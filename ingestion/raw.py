"""Ingestion : lit tous les fichiers auth.log* du dossier data (txt ou .gz)."""
import gzip
import os
import re

from logger_config import get_logger

logger = get_logger(__name__)

# auth.log, auth.log.1, auth.log.3.gz ...
LOG_FILE = re.compile(r"^auth\.log(\.(?P<num>\d+))?(\.gz)?$")


def list_log_files(path: str) -> list[str]:
    """Liste les fichiers de logs, du plus ancien (numero le plus grand) au plus recent."""
    try:
        names = os.listdir(path)
    except FileNotFoundError:
        logger.error("Dossier de logs introuvable : %s", path)
        logger.error("-> Creez le dossier 'data' a la racine du projet et ajoutez-y un fichier auth.log")
        return []
    except PermissionError:
        logger.error("Acces refuse au dossier de logs : %s", path)
        return []

    files: list[tuple[int, str]] = []
    for name in names:
        match = LOG_FILE.match(name)
        if match:
            num = int(match.group("num") or 0)
            files.append((num, name))
        else:
            logger.debug("Fichier ignore (nom inattendu) : %s", name)

    files.sort(reverse=True)
    return [os.path.join(path, name) for _, name in files]


def read_file(file_path: str) -> list[str]:
    """Lit un fichier de logs, compresse ou non. Renvoie [] si erreur."""
    try:
        if file_path.endswith(".gz"):
            opener = gzip.open(file_path, mode="rt", encoding="utf-8", errors="replace")
        else:
            opener = open(file_path, mode="r", encoding="utf-8", errors="replace")
        with opener as f:
            rows = f.readlines()
    except FileNotFoundError:
        logger.error("Fichier introuvable : %s", file_path)
        return []
    except PermissionError:
        logger.error("Acces refuse : %s", file_path)
        return []
    except (gzip.BadGzipFile, EOFError) as e:
        logger.error("Archive gzip corrompue %s : %s", file_path, e)
        return []
    except OSError as e:
        logger.error("Erreur de lecture %s : %s", file_path, e)
        return []

    logger.info("%s : %d lignes lues", file_path, len(rows))
    return rows


def to_rows(path: str) -> list[str]:
    """Renvoie les lignes de TOUS les fichiers du dossier (et pas seulement le dernier)."""
    rows: list[str] = []
    files = list_log_files(path)
    if not files:
        logger.warning("Aucun fichier de logs trouve dans %s", path)
    for file_path in files:
        rows.extend(read_file(file_path))
    logger.info("Total : %d lignes dans %d fichiers", len(rows), len(files))
    return rows


if __name__ == "__main__":
    print(to_rows("./data")[:10])