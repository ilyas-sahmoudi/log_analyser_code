"""Process : calcule les 3 compteurs demandes pour le dashboard."""
from logger_config import get_logger
from process.extract_transforme import FAILED, SUCCESS, SecurityEvent

logger = get_logger(__name__)


class LogStats:
    def __init__(self) -> None:
        self.failed_by_country: dict[str, int] = {}
        self.success_by_user: dict[str, int] = {}
        self.failed_invalid_user: dict[str, int] = {}   # par nom d'utilisateur
        self.total_failed: int = 0
        self.total_success: int = 0

    @staticmethod
    def _add(counter: dict[str, int], key: str, n: int) -> None:
        counter[key] = counter.get(key, 0) + n

    def add(self, event: SecurityEvent, country: str) -> None:
        if event.kind == FAILED:
            self.total_failed += event.count
            self._add(self.failed_by_country, country, event.count)
            if event.invalid_user:
                self._add(self.failed_invalid_user, event.user or "(vide)", event.count)
        elif event.kind == SUCCESS:
            self.total_success += event.count
            self._add(self.success_by_user, event.user, event.count)

    @property
    def total_failed_invalid_user(self) -> int:
        return sum(self.failed_invalid_user.values())


def compute(events: list[SecurityEvent], countries: dict[str, str]) -> LogStats:
    stats = LogStats()
    for event in events:
        stats.add(event, countries.get(event.ip, "Inconnu"))
    logger.info("Stats : %d echecs, %d succes, %d echecs 'invalid user'",
                stats.total_failed, stats.total_success, stats.total_failed_invalid_user)
    return stats
