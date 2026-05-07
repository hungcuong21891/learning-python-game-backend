from pathlib import Path
import csv
import json


class BadRowError(Exception):
    """Raised when a CSV row cannot be parsed."""


def summarize_scores(path: Path, min_score: int) -> dict[str, int]:
    players_to_scores: dict[str, list[int]] = {}
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                score = int(row["score"])
            except ValueError as e:
                raise BadRowError(f"row {reader.line_num}: {row}") from e
            players_to_scores.setdefault(row["player"], []).append(score)
    return {
        player: max_score
        for player, scores in players_to_scores.items()
        if (max_score := max(scores)) > min_score
    }


def write_summary(path: Path, summary: dict[str, int]) -> None:
    path.parent.mkdir(exist_ok=True, parents=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
