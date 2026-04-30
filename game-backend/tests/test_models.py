import pytest
from dataclasses import FrozenInstanceError
from gameutil.models import Player, Score
from datetime import datetime


def test_score_creation():
    score = Score("Cuong", 80, datetime.now())
    with pytest.raises(FrozenInstanceError):
        setattr(score, "value", 100)


def test_player_level_up():
    player = Player("Cuong", 1)
    player.level_up()
    assert player.level == 2
