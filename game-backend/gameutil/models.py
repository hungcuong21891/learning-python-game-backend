from datetime import datetime
from dataclasses import dataclass


@dataclass
class Player:
    name: str
    level: int

    def level_up(self):
        self.level += 1


@dataclass(frozen=True)
class Score:
    player_name: str
    value: int
    submitted_at: datetime
