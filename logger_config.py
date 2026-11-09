"""Configuration du logging de l'application (cours log_courses).

Chaque module obtient son propre logger avec `get_logger(__name__)` et son
propre fichier dans storage/logs/ (ex: storage/logs/ingestion.raw.log).
Les fichiers tournent chaque jour a minuit (TimedRotatingFileHandler).
"""
import logging
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

LOG_DIR: Path = Path(__file__).parent / "storage" / "logs"
FORMATTER = logging.Formatter(
    fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%d-%m-%Y | %H:%M:%S",
)


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:  # deja configure : on ne rajoute pas de doublons
        return logger

    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    file_handler = TimedRotatingFileHandler(
        filename=LOG_DIR / f"{name}.log",
        when="midnight",
        backupCount=7,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(FORMATTER)
    logger.addHandler(file_handler)

    # A l'ecran on ne montre que les avertissements et les erreurs
    console = logging.StreamHandler()
    console.setLevel(logging.WARNING)
    console.setFormatter(FORMATTER)
    logger.addHandler(console)
    return logger