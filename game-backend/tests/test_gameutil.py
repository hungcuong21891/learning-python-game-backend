from gameutil.strings import slugify
from gameutil.scores import clamp_score


def test_slugify():
    assert slugify("Hello World") == "hello-world"


def test_clamp_score():
    assert clamp_score(150, 0, 100) == 100
    assert clamp_score(-50, 0, 100) == 0
    assert clamp_score(50, 0, 100) == 50
