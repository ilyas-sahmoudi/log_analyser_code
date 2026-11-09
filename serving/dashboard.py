"""Serving : affiche le dashboard dans le terminal et le sauvegarde dans storage/."""
from pathlib import Path

from logger_config import get_logger
from process.stats import LogStats

logger = get_logger(__name__)

BAR_WIDTH = 30
TOP_N = 15


def _section(title: str, counter: dict[str, int], top: int = TOP_N) -> list[str]:
    lines = ["", title, "-" * len(title)]
    if not counter:
        return lines + ["(aucune donnee)"]
    ranked = sorted(counter.items(), key=lambda item: (-item[1], item[0]))
    biggest = ranked[0][1]
    width = max(len(str(name)) for name, _ in ranked[:top])
    for name, value in ranked[:top]:
        bar = "#" * max(1, round(value / biggest * BAR_WIDTH))
        lines.append(f"{str(name):<{width}} | {value:>6} {bar}")
    if len(ranked) > top:
        rest = sum(value for _, value in ranked[top:])
        lines.append(f"... {len(ranked) - top} autres ({rest} tentatives)")
    return lines


def render(stats: LogStats) -> str:
    lines = [
        "=" * 60,
        "DASHBOARD - ANALYSE DES LOGS SSH (auth.log)",
        "=" * 60,
        f"Tentatives echouees : {stats.total_failed}",
        f"Tentatives reussies : {stats.total_success}",
        f"Echouees avec invalid user : {stats.total_failed_invalid_user}",
    ]
    lines += _section("1) Tentatives echouees par pays", stats.failed_by_country)
    lines += _section("2) Tentatives reussies par user", stats.success_by_user)
    lines += _section("3) Tentatives echouees avec invalid user (par nom)",
                      stats.failed_invalid_user)
    return "\n".join(lines) + "\n"


def show(stats: LogStats, output_path: Path) -> None:
    text = render(stats)
    print(text)
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(text, encoding="utf-8")
        logger.info("Dashboard sauvegarde dans %s", output_path)
    except OSError as e:
        logger.error("Impossible d'ecrire %s : %s", output_path, e)
