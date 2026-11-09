"""Process : extrait des evenements de securite des lignes auth.log avec `re`."""
import re

from logger_config import get_logger

logger = get_logger(__name__)

FAILED = "failed"          # Failed password ...
SUCCESS = "success"        # Accepted password / publickey ...
INVALID_USER = "invalid"   # Invalid user xxx from ip  (info seulement)

# Ligne complete : "May 24 00:26:51 ns sshd[1351208]: message"
HEADER = re.compile(
    r"^(?P<month>[A-Z][a-z]{2})\s+(?P<day>\d{1,2})\s+"
    r"(?P<time>\d{2}:\d{2}:\d{2})\s+(?P<host>\S+)\s+"
    r"(?P<process>[\w\-/]+)(\[(?P<pid>\d+)\])?:\s+(?P<message>.*)$"
)
# "message repeated 4 times: [ Failed password for root from 1.2.3.4 port 1 ssh2]"
REPEATED = re.compile(r"^message repeated (?P<n>\d+) times: \[ (?P<inner>.*)\]$")
FAILED_PASSWORD = re.compile(
    r"Failed password for (?P<invalid>invalid user )?(?P<user>.*?) "
    r"from (?P<ip>\S+) port (?P<port>\d+)"
)
ACCEPTED = re.compile(
    r"Accepted (?P<method>\w+) for (?P<user>\S+) from (?P<ip>\S+) port (?P<port>\d+)"
)
INVALID = re.compile(r"^Invalid user (?P<user>.*?) from (?P<ip>\S+)")


class LogEntry:
    """Une ligne de log decoupee en champs."""

    def __init__(self, month: str, day: int, time: str, host: str,
                 process: str, message: str) -> None:
        self.month: str = month
        self.day: int = day
        self.time: str = time
        self.host: str = host
        self.process: str = process
        self.message: str = message


class SecurityEvent:
    """Un evenement utile pour le dashboard (echec, succes...)."""

    def __init__(self, kind: str, user: str, ip: str,
                 count: int = 1, invalid_user: bool = False) -> None:
        self.kind: str = kind
        self.user: str = user
        self.ip: str = ip
        self.count: int = count            # >1 pour "message repeated N times"
        self.invalid_user: bool = invalid_user


def parse_header(row: str) -> LogEntry | None:
    match = HEADER.match(row.rstrip("\n"))
    if not match:
        return None
    return LogEntry(
        month=match.group("month"),
        day=int(match.group("day")),
        time=match.group("time"),
        host=match.group("host"),
        process=match.group("process"),
        message=match.group("message"),
    )


def parse_message(message: str, count: int = 1) -> SecurityEvent | None:
    """Transforme le message en evenement, ou None si ce n'est pas un evenement suivi."""
    repeated = REPEATED.match(message)
    if repeated:
        return parse_message(repeated.group("inner"), count=int(repeated.group("n")))

    match = FAILED_PASSWORD.search(message)
    if match:
        return SecurityEvent(FAILED, match.group("user"), match.group("ip"),
                             count, invalid_user=match.group("invalid") is not None)
    match = ACCEPTED.search(message)
    if match:
        return SecurityEvent(SUCCESS, match.group("user"), match.group("ip"), count)
    match = INVALID.match(message)
    if match:
        return SecurityEvent(INVALID_USER, match.group("user"), match.group("ip"),
                             count, invalid_user=True)
    return None


def extract_from_row(row: str) -> SecurityEvent | None:
    """Une ligne brute -> un SecurityEvent (ou None)."""
    if not row.strip():
        return None
    entry = parse_header(row)
    if entry is None:
        logger.error("Ligne de log mal formee : %r", row.rstrip()[:120])
        return None
    event = parse_message(entry.message)
    if event is None:
        logger.debug("Ligne ignoree (%s) : %s", entry.process, entry.message[:80])
    return event


def extract_all(rows: list[str]) -> list[SecurityEvent]:
    events: list[SecurityEvent] = []
    malformed = 0
    for row in rows:
        try:
            event = extract_from_row(row)
        except Exception as e:  # une ligne bizarre ne doit pas arreter le programme
            logger.exception("Erreur inattendue sur la ligne %r : %s", row[:80], e)
            continue
        if event is not None:
            events.append(event)
        elif row.strip() and parse_header(row) is None:
            malformed += 1
    logger.info("%d lignes -> %d evenements (%d lignes mal formees)",
                len(rows), len(events), malformed)
    return events
