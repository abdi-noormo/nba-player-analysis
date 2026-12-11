"""Tests for the ImpactRated interface and the Ranking classes."""

import pytest

from src.center import Center
from src.guard import Guard
from src.impact_rated import ImpactRated
from src.player_season import PlayerSeason
from src.rankings import (BallHandlingRanking, ImpactRanking,
                          InteriorDefenseRanking, Ranking)
from src.roster import Roster

CURRY = Guard("Stephen Curry", "GSW", 26.7, 5.0, 3.0)
TYUS = Guard("Tyus Jones", "WAS", 12.0, 7.5, 1.0)
BAM = Center("Bam Adebayo", "MIA", 21.4, 4.4, 10.6, 1.0)
GOBERT = Center("Rudy Gobert", "MIN", 13.7, 1.3, 12.6, 2.0)
TATUM = PlayerSeason("Jayson Tatum", "BOS", 27.0, 4.4)
PLAYERS = [CURRY, TYUS, BAM, GOBERT, TATUM]


def test_cannot_create_interface() -> None:
    """ImpactRated is abstract."""
    with pytest.raises(TypeError):
        ImpactRated()  # type: ignore[abstract]  # pylint: disable=abstract-class-instantiated


def test_players_are_impact_rated() -> None:
    """PlayerSeason and its subclasses implement ImpactRated."""
    assert all(isinstance(player, ImpactRated) for player in PLAYERS)


def test_class_missing_method_cannot_be_created() -> None:
    """A subclass that doesn't define impact_score can't be created."""
    class Incomplete(ImpactRated):  # pylint: disable=too-few-public-methods
        """Forgot impact_score."""
    with pytest.raises(TypeError):
        Incomplete()  # type: ignore[abstract]  # pylint: disable=abstract-class-instantiated


def test_cannot_create_ranking() -> None:
    """Ranking is abstract."""
    with pytest.raises(TypeError):
        Ranking()  # type: ignore[abstract]  # pylint: disable=abstract-class-instantiated


def test_impact_ranking() -> None:
    """Everyone is ranked by their own impact_score."""
    # Bam 37.4, Tatum 31.4, Gobert 29.6, Curry 28.7, Tyus 18.5
    assert ImpactRanking().top(PLAYERS, 3) == [BAM, TATUM, GOBERT]
    assert ImpactRanking().score(TATUM) == pytest.approx(31.4)


def test_ball_handling_ranking() -> None:
    """Only guards with enough assists, ranked by assists per turnover."""
    ranking = BallHandlingRanking()
    assert ranking.top(PLAYERS) == [TYUS, CURRY]
    assert ranking.score(TYUS) == pytest.approx(7.5)
    assert not ranking.is_eligible(BAM)


def test_ball_handling_minimum() -> None:
    """A higher minimum leaves out guards below it."""
    assert BallHandlingRanking(min_assists=6.0).top(PLAYERS) == [TYUS]


def test_interior_defense_ranking() -> None:
    """Only centers, ranked by rebounds plus blocks."""
    ranking = InteriorDefenseRanking()
    assert ranking.top(PLAYERS) == [GOBERT, BAM]
    assert ranking.score(GOBERT) == pytest.approx(14.6)
    assert not ranking.is_eligible(TATUM)


def test_top_count_and_empty() -> None:
    """top returns at most count players and handles no players."""
    assert len(ImpactRanking().top(PLAYERS, 2)) == 2
    assert not ImpactRanking().top([])


def test_top_takes_a_roster() -> None:
    """top works on any iterable, including a Roster."""
    roster = Roster("GSW", [CURRY])
    assert ImpactRanking().top(roster) == [CURRY]
