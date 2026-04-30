from gameutil.models import Player
from typing import Protocol


class Scorer(Protocol):
    def compute(self, player: Player) -> int: ...


class KillScorer:
    def compute(self, player: Player) -> int:
        return player.level * 10


class TimeScorer:
    def compute(self, player: Player) -> int:
        return 60


def calculate_score(player: Player, scorer: Scorer) -> int:
    return scorer.compute(player)
