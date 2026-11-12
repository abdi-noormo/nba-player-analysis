"""Tests for building player objects from the dataset."""

import pandas as pd
import pytest

from src.center import Center
from src.guard import Guard
from src.player_season import PlayerSeason
from src.players import main, make_player, make_players, top_by_impact

ROWS = pd.DataFrame({
    "Player": ["Stephen Curry", "Bam Adebayo", "Jayson Tatum", "Precious Achiuwa"],
    "Pos": ["PG", "C", "PF", "C-PF"],
    "Tm": ["GSW", "MIA", "BOS", "TOT"],
    "PTS": [26.7, 21.4, 27.0, 6.6],
    "AST": [5.0, 4.4, 4.4, 1.3],
    "TOV": [3.0, 2.5, 2.5, 1.0],
    "TRB": [4.2, 10.6, 8.4, 5.2],
    "BLK": [0.4, 1.0, 0.5, 0.5],
})


def test_make_player_guard() -> None:
    """A PG row becomes a Guard with its turnovers."""
    curry = make_player(ROWS.iloc[0])
    assert isinstance(curry, Guard)
    assert curry.turnovers_per_game == 3.0


def test_make_player_center() -> None:
    """A C row becomes a Center with its rebounds and blocks."""
    bam = make_player(ROWS.iloc[1])
    assert isinstance(bam, Center)
    assert bam.rebounds_per_game == 10.6
    assert bam.blocks_per_game == 1.0


def test_make_player_forward() -> None:
    """A PF row becomes a plain PlayerSeason."""
    tatum = make_player(ROWS.iloc[2])
    assert isinstance(tatum, PlayerSeason)
    assert not isinstance(tatum, (Guard, Center))


def test_make_player_two_positions_uses_first() -> None:
    """A "C-PF" row uses the first position, so it becomes a Center."""
    assert isinstance(make_player(ROWS.iloc[3]), Center)


def test_make_players_one_per_row() -> None:
    """make_players makes one object per row, in order."""
    players = make_players(ROWS)
    assert [p.player_name for p in players] == list(ROWS["Player"])


def test_top_by_impact_order() -> None:
    """Players are ranked by their own class's impact score."""
    players = make_players(ROWS)
    # Bam 37.4, Tatum 31.4, Curry 28.7, Achiuwa 13.6
    top = top_by_impact(players, 3)
    assert [p.player_name for p in top] == ["Bam Adebayo", "Jayson Tatum", "Stephen Curry"]


def test_top_by_impact_count_larger_than_list() -> None:
    """Asking for more players than exist returns them all."""
    assert len(top_by_impact(make_players(ROWS), 10)) == 4


def test_main_runs_on_real_data(capsys: pytest.CaptureFixture[str]) -> None:
    """The demo runs on the real dataset and uses every class."""
    main()
    output = capsys.readouterr().out
    assert "Guards" in output and "Centers" in output and "forwards" in output
    assert "rejected" in output
