"""Tests for PlayerSeason's comparison protocol and static method."""

import pytest

from src.center import Center
from src.guard import Guard
from src.player_season import PlayerSeason


def test_less_than_by_points() -> None:
    """Curry (26.7 ppg) is less than Tatum (27.0 ppg)."""
    curry = Guard("Stephen Curry", "GSW", 26.7, 5.0, 3.0)
    tatum = PlayerSeason("Jayson Tatum", "BOS", 27.0, 4.4)
    assert curry < tatum
    assert (tatum < curry) is False


def test_total_ordering_fills_in_other_operators() -> None:
    """<=, >, and >= work from __eq__ and __lt__."""
    curry = Guard("Stephen Curry", "GSW", 26.7, 5.0, 3.0)
    tatum = PlayerSeason("Jayson Tatum", "BOS", 27.0, 4.4)
    assert tatum > curry
    assert tatum >= curry
    assert curry <= tatum
    assert curry <= Guard("Stephen Curry", "GSW", 26.7, 0.0, 0.0)


def test_ties_broken_by_name() -> None:
    """With equal points, the alphabetically earlier name comes first."""
    brown = PlayerSeason("Brown", "BOS", 10.0, 1.0)
    adams = PlayerSeason("Adams", "BOS", 10.0, 1.0)
    assert adams < brown


def test_ties_broken_by_team() -> None:
    """A traded player's rows with equal points are ordered by team."""
    tor = PlayerSeason("Precious Achiuwa", "TOR", 7.0, 1.0)
    nyk = PlayerSeason("Precious Achiuwa", "NYK", 7.0, 1.0)
    assert nyk < tor
    assert nyk != tor


def test_equal_same_row() -> None:
    """Same name, team, and points are equal, even as different objects."""
    first = PlayerSeason("Stephen Curry", "GSW", 26.7, 5.0)
    second = PlayerSeason("Stephen Curry", "gsw", 26.7, 4.0)
    assert first == second
    assert (first < second) is False
    assert (second < first) is False


def test_not_equal_different_points() -> None:
    """Different points per game means different rows."""
    assert PlayerSeason("A", "BOS", 1.0, 0.0) != PlayerSeason("A", "BOS", 2.0, 0.0)


def test_compare_with_other_type() -> None:
    """Comparing with a non-player is not equal, and < raises TypeError."""
    player = PlayerSeason("A", "BOS", 1.0, 0.0)
    assert player != "A"
    with pytest.raises(TypeError):
        _ = player < 5


def test_sort_across_subclasses() -> None:
    """Guards, Centers, and PlayerSeasons sort together by points."""
    bam = Center("Bam Adebayo", "MIA", 21.4, 4.4, 10.6, 1.0)
    curry = Guard("Stephen Curry", "GSW", 26.7, 5.0, 3.0)
    tatum = PlayerSeason("Jayson Tatum", "BOS", 27.0, 4.4)
    assert sorted([tatum, bam, curry]) == [bam, curry, tatum]
    assert max([tatum, bam, curry]) is tatum


def test_comparison_follows_setter() -> None:
    """Changing points through the property changes the order."""
    first = PlayerSeason("A", "BOS", 5.0, 0.0)
    second = PlayerSeason("B", "BOS", 6.0, 0.0)
    first.points_per_game = 7.0
    assert second < first


def test_not_hashable() -> None:
    """Players can change, so they can't be put in a set."""
    with pytest.raises(TypeError):
        hash(PlayerSeason("A", "BOS", 1.0, 0.0))


@pytest.mark.parametrize("position, expected", [
    ("PG", "PG"), ("SG-PG", "SG"), ("C-PF", "C"), (" SF ", "SF"),
])
def test_main_position(position: str, expected: str) -> None:
    """The first listed position is the main one."""
    assert PlayerSeason.main_position(position) == expected
