from gameutil.scoring import calculate_score, KillScorer, TimeScorer
from gameutil.models import Player


def test_kill_scorer():
    player = Player("Cuong", 1)
    assert calculate_score(player, KillScorer()) == 10


def test_time_scorer():
    player = Player("Cuong", 1)
    assert calculate_score(player, TimeScorer()) == 60
