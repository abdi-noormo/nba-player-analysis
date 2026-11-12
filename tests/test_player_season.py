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


def test_impact_score_is_points_plus_assists() -> None:
    """Jayson Tatum, BOS 2023-24 (a forward): 27.0 + 4.4 = 31.4."""
    tatum = PlayerSeason("Jayson Tatum", "BOS", 27.0, 4.4)
    assert tatum.impact_score() == pytest.approx(31.4)


def test_str_shows_name_team_and_impact() -> None:
    """The string form gives the name, team, and impact score."""
    curry = PlayerSeason("Stephen Curry", "GSW", 26.7, 5.0)
    assert str(curry) == "Stephen Curry (GSW): impact 31.7"


def test_points_per_game_setter_changes_value() -> None:
    """Setting points_per_game to a valid value updates it."""
    curry = PlayerSeason("Stephen Curry", "GSW", 26.7, 5.0)
    curry.points_per_game = 27.1
    assert curry.points_per_game == 27.1
    assert curry.points_plus_assists() == pytest.approx(32.1)


def test_points_per_game_setter_allows_zero() -> None:
    """Zero points per game is allowed (the edge of the valid range)."""
    curry = PlayerSeason("Stephen Curry", "GSW", 26.7, 5.0)
    curry.points_per_game = 0.0
    assert curry.points_per_game == 0.0


def test_points_per_game_setter_rejects_negative() -> None:
    """Setting a negative points_per_game raises and keeps the old value."""
    curry = PlayerSeason("Stephen Curry", "GSW", 26.7, 5.0)
    with pytest.raises(ValueError):
        curry.points_per_game = -1.0
    assert curry.points_per_game == 26.7


def test_team_setter_after_trade() -> None:
    """Precious Achiuwa was traded from TOR to NYK."""
    achiuwa = PlayerSeason("Precious Achiuwa", "TOR", 7.7, 1.8)
    achiuwa.team = "NYK"
    assert achiuwa.team == "NYK"


def test_team_setter_cleans_input() -> None:
    """Lowercase and extra spaces are cleaned up."""
    curry = PlayerSeason("Stephen Curry", " gsw ", 26.7, 5.0)
    assert curry.team == "GSW"


def test_team_setter_cleaned_tot_is_combined_total() -> None:
    """A lowercase "tot" still counts as a combined total once cleaned."""
    achiuwa = PlayerSeason("Precious Achiuwa", "tot", 6.6, 1.3)
    assert achiuwa.is_combined_total()


def test_team_setter_rejects_full_name() -> None:
    """A full team name instead of an abbreviation raises a ValueError."""
    curry = PlayerSeason("Stephen Curry", "GSW", 26.7, 5.0)
    with pytest.raises(ValueError):
        curry.team = "Warriors"
    assert curry.team == "GSW"


def test_constructor_rejects_bad_team() -> None:
    """The constructor uses the team setter, so it checks the team too."""
    with pytest.raises(ValueError):
        PlayerSeason("Test Player", "B5", 10.0, 2.0)
