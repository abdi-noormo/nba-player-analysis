"""Tests for the PlayerSeason class."""

import pytest

from src.player_season import PlayerSeason


def test_constructor_sets_fields() -> None:
    """The constructor stores every value it is given."""
    curry = PlayerSeason("Stephen Curry", "GSW", 26.7, 5.0)
    assert curry.player_name == "Stephen Curry"
    assert curry.team == "GSW"
    assert curry.points_per_game == 26.7
    assert curry.assists_per_game == 5.0


def test_constructor_rejects_negative_points() -> None:
    """Negative points per game raises a ValueError."""
    with pytest.raises(ValueError):
        PlayerSeason("Test Player", "BOS", -1.0, 3.0)


def test_constructor_rejects_negative_assists() -> None:
    """Negative assists per game raises a ValueError."""
    with pytest.raises(ValueError):
        PlayerSeason("Test Player", "BOS", 10.0, -2.0)


def test_points_plus_assists_real_row() -> None:
    """Stephen Curry, GSW 2023-24: 26.7 points + 5.0 assists = 31.7."""
    curry = PlayerSeason("Stephen Curry", "GSW", 26.7, 5.0)
    assert curry.points_plus_assists() == pytest.approx(31.7)


def test_points_plus_assists_zero() -> None:
    """A player who didn't score or assist has a total of 0."""
    bench = PlayerSeason("Bench Player", "BOS", 0.0, 0.0)
    assert bench.points_plus_assists() == pytest.approx(0.0)


def test_is_combined_total_tot_row() -> None:
    """Precious Achiuwa's 2023-24 "TOT" row is a combined total."""
    achiuwa = PlayerSeason("Precious Achiuwa", "TOT", 6.6, 1.3)
    assert achiuwa.is_combined_total()


def test_is_combined_total_team_row() -> None:
    """Precious Achiuwa's TOR row is not a combined total."""
    achiuwa = PlayerSeason("Precious Achiuwa", "TOR", 7.7, 1.8)
    assert not achiuwa.is_combined_total()
