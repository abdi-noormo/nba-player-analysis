"""Tests for the Center class."""

import pytest

from src.center import Center
from src.player_season import PlayerSeason


def test_constructor_sets_fields() -> None:
    """Bam Adebayo, MIA 2023-24: 21.4 pts, 4.4 ast, 10.6 reb, 1.0 blk."""
    bam = Center("Bam Adebayo", "MIA", 21.4, 4.4, 10.6, 1.0)
    assert bam.player_name == "Bam Adebayo"
    assert bam.team == "MIA"
    assert bam.points_per_game == 21.4
    assert bam.assists_per_game == 4.4
    assert bam.rebounds_per_game == 10.6
    assert bam.blocks_per_game == 1.0


def test_is_a_player_season() -> None:
    """A Center is a PlayerSeason, so it has all the superclass methods."""
    bam = Center("Bam Adebayo", "MIA", 21.4, 4.4, 10.6, 1.0)
    assert isinstance(bam, PlayerSeason)
    assert bam.points_plus_assists() == pytest.approx(25.8)


def test_constructor_rejects_negative_rebounds() -> None:
    """Negative rebounds per game raises a ValueError."""
    with pytest.raises(ValueError):
        Center("Test Center", "BOS", 10.0, 1.0, -5.0, 1.0)


def test_constructor_rejects_negative_blocks() -> None:
    """Negative blocks per game raises a ValueError."""
    with pytest.raises(ValueError):
        Center("Test Center", "BOS", 10.0, 1.0, 5.0, -1.0)


def test_rebounds_plus_blocks_real_row() -> None:
    """Rudy Gobert, MIN 2023-24: 12.5 rebounds + 2.1 blocks = 14.6."""
    gobert = Center("Rudy Gobert", "MIN", 13.3, 1.2, 12.5, 2.1)
    assert gobert.rebounds_plus_blocks() == pytest.approx(14.6)


def test_rebounds_plus_blocks_zero() -> None:
    """A center with no rebounds or blocks has a total of 0."""
    rookie = Center("Rookie Center", "BOS", 1.0, 0.0, 0.0, 0.0)
    assert rookie.rebounds_plus_blocks() == pytest.approx(0.0)


def test_impact_score_adds_rebounds_and_blocks() -> None:
    """Bam Adebayo: 21.4 + 4.4 + 10.6 + 1.0 = 37.4."""
    bam = Center("Bam Adebayo", "MIA", 21.4, 4.4, 10.6, 1.0)
    assert bam.impact_score() == pytest.approx(37.4)


def test_impact_score_overrides_superclass() -> None:
    """Rudy Gobert scores much higher as a Center than as a plain PlayerSeason."""
    center = Center("Rudy Gobert", "MIN", 13.3, 1.2, 12.5, 2.1)
    plain = PlayerSeason("Rudy Gobert", "MIN", 13.3, 1.2)
    assert center.impact_score() == pytest.approx(plain.impact_score() + 14.6)
