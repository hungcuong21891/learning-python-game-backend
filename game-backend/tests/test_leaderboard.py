from pathlib import Path
import json
import pytest
from gameutil import leaderboard
from gameutil.leaderboard import BadRowError, summarize_scores


def test_summarize_scores_valid():
    summary = leaderboard.summarize_scores(Path("data/scores.csv"), 0)
    assert summary == {
        "cuong": 500,
        "bob": 1500,
        "ngoc": 1200,
        "linh": 420,
        "vinh": 3000,
        "jane": 1000,
    }


def test_summarize_scores_threshold_filters_low_max(tmp_path: Path):
    csv_path = tmp_path / "scores.csv"
    csv_path.write_text(
        "player,score\nalice,50\nalice,90\nbob,200\n",
        encoding="utf-8",
    )
    assert summarize_scores(csv_path, min_score=100) == {"bob": 200}


def test_summarize_scores_raises_bad_row_on_non_integer(tmp_path: Path):
    csv_path = tmp_path / "scores.csv"
    csv_path.write_text(
        "player,score\nalice,42\nbob,abc\n",
        encoding="utf-8",
    )
    with pytest.raises(BadRowError) as exc_info:
        summarize_scores(csv_path, min_score=0)
    assert isinstance(exc_info.value.__cause__, ValueError)


def test_write_summary(tmp_path: Path):
    csv_path = tmp_path / "scores.csv"
    csv_path.write_text(
        "player,score\nalice,50\nalice,90\nbob,200\n",
        encoding="utf-8",
    )
    summary = summarize_scores(csv_path, 0)
    path = tmp_path / "out" / "summary.json"
    leaderboard.write_summary(path, summary)
    assert json.loads(path.read_text(encoding="utf-8")) == summary
