"""Tests for the Guard class."""

import math

import pytest

from src.guard import Guard
from src.player_season import PlayerSeason


def test_constructor_sets_fields() -> None:
    """Stephen Curry, GSW 2023-24: 26.7 points, 5.0 assists, 3.0 turnovers."""
    curry = Guard("Stephen Curry", "GSW", 26.7, 5.0, 3.0)
    assert curry.player_name == "Stephen Curry"
    assert curry.team == "GSW"
    assert curry.points_per_game == 26.7
    assert curry.assists_per_game == 5.0
    assert curry.turnovers_per_game == 3.0


def test_is_a_player_season() -> None:
    """A Guard is a PlayerSeason, so it has all the superclass methods."""
    curry = Guard("Stephen Curry", "GSW", 26.7, 5.0, 3.0)
    assert isinstance(curry, PlayerSeason)
    assert curry.points_plus_assists() == pytest.approx(31.7)
    assert not curry.is_combined_total()


def test_constructor_rejects_negative_turnovers() -> None:
    """Negative turnovers per game raises a ValueError."""
    with pytest.raises(ValueError):
        Guard("Test Guard", "BOS", 10.0, 3.0, -1.0)


def test_constructor_checks_superclass_rules() -> None:
    """The superclass checks (here, negative points) still apply."""
    with pytest.raises(ValueError):
        Guard("Test Guard", "BOS", -10.0, 3.0, 1.0)


def test_assist_to_turnover_ratio_real_row() -> None:
    """Tyus Jones, WAS 2023-24: 6.0 assists / 0.8 turnovers = 7.5."""
    jones = Guard("Tyus Jones", "WAS", 12.4, 6.0, 0.8)
    assert jones.assist_to_turnover_ratio() == pytest.approx(7.5)


def test_assist_to_turnover_ratio_no_turnovers() -> None:
    """A guard with no turnovers has an infinite ratio instead of crashing."""
    careful = Guard("Careful Guard", "BOS", 2.0, 1.0, 0.0)
    assert math.isinf(careful.assist_to_turnover_ratio())


def test_impact_score_subtracts_turnovers() -> None:
    """Stephen Curry: 26.7 + 5.0 - 3.0 = 28.7."""
    curry = Guard("Stephen Curry", "GSW", 26.7, 5.0, 3.0)
    assert curry.impact_score() == pytest.approx(28.7)


def test_impact_score_overrides_superclass() -> None:
    """The same stats score lower as a Guard than as a plain PlayerSeason."""
    guard = Guard("Stephen Curry", "GSW", 26.7, 5.0, 3.0)
    plain = PlayerSeason("Stephen Curry", "GSW", 26.7, 5.0)
    assert guard.impact_score() < plain.impact_score()


def test_str_uses_guard_impact_score() -> None:
    """The inherited __str__ calls the Guard's impact_score."""
    curry = Guard("Stephen Curry", "GSW", 26.7, 5.0, 3.0)
    assert str(curry) == "Stephen Curry (GSW): impact 28.7"
