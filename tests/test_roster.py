"""Tests for the Roster class."""

from collections.abc import Iterable

import pandas as pd
import pytest

from src.center import Center
from src.guard import Guard
from src.player_season import PlayerSeason
from src.roster import Roster

ROWS = pd.DataFrame({
    "Player": ["Jrue Holiday", "Jayson Tatum", "Al Horford", "Precious Achiuwa",
               "Precious Achiuwa", "Precious Achiuwa"],
    "Pos": ["PG", "PF", "C", "C-PF", "C", "PF-C"],
    "Tm": ["BOS", "BOS", "BOS", "TOT", "TOR", "NYK"],
    "PTS": [13.2, 27.0, 7.9, 6.6, 7.7, 5.0],
    "AST": [5.0, 4.4, 2.6, 1.3, 1.8, 0.6],
    "TOV": [1.8, 2.5, 0.6, 1.0, 1.2, 0.7],
    "TRB": [5.3, 8.4, 6.3, 5.2, 5.4, 4.9],
    "BLK": [0.9, 0.5, 1.0, 0.5, 0.5, 0.6],
})


def test_is_iterable() -> None:
    """A Roster is an Iterable."""
    assert isinstance(Roster("BOS", []), Iterable)


def test_iterates_highest_scorer_first() -> None:
    """A for loop gives the players by points per game, highest first."""
    roster = Roster.from_data(ROWS, "BOS")
    names = [player.player_name for player in roster]
    assert names == ["Jayson Tatum", "Jrue Holiday", "Al Horford"]


def test_can_iterate_twice() -> None:
    """Each loop over a roster starts from the beginning."""
    roster = Roster.from_data(ROWS, "BOS")
    assert list(roster) == list(roster)
    assert next(iter(roster)) is next(iter(roster))


def test_iter_returns_new_iterator() -> None:
    """__iter__ returns a fresh iterator, not the roster itself."""
    roster = Roster.from_data(ROWS, "BOS")
    iterator = iter(roster)
    assert iterator is not roster  # type: ignore[comparison-overlap]
    assert len(list(iterator)) == 3
    assert not list(iterator)


def test_empty_roster() -> None:
    """An empty roster has no players to loop over."""
    roster = Roster("BOS", [])
    assert not list(roster)
    assert len(roster) == 0


def test_from_data_makes_right_classes() -> None:
    """from_data uses make_player, so positions get their own classes."""
    by_name = {p.player_name: p for p in Roster.from_data(ROWS, "BOS")}
    assert isinstance(by_name["Jrue Holiday"], Guard)
    assert isinstance(by_name["Al Horford"], Center)
    assert not isinstance(by_name["Jayson Tatum"], (Guard, Center))


def test_from_data_cleans_team() -> None:
    """The team code is cleaned the same way as PlayerSeason.team."""
    roster = Roster.from_data(ROWS, " bos ")
    assert roster.team == "BOS"
    assert len(roster) == 3


def test_from_data_traded_player() -> None:
    """A traded player is on each team with that team's row, never "TOT"."""
    toronto = list(Roster.from_data(ROWS, "TOR"))
    assert len(toronto) == 1
    assert toronto[0].points_per_game == 7.7


def test_from_data_class_method_uses_cls() -> None:
    """A subclass's from_data returns the subclass."""
    class TestRoster(Roster):  # pylint: disable=too-few-public-methods
        """A subclass, only for this test."""
    assert isinstance(TestRoster.from_data(ROWS, "BOS"), TestRoster)


def test_constructor_copies_players() -> None:
    """Changing the original list doesn't change the roster."""
    players = [PlayerSeason("A", "BOS", 1.0, 0.0)]
    roster = Roster("BOS", players)
    players.append(PlayerSeason("B", "BOS", 2.0, 0.0))
    assert len(roster) == 1


def test_constructor_rejects_other_team() -> None:
    """A player from another team raises a ValueError."""
    with pytest.raises(ValueError):
        Roster("BOS", [PlayerSeason("Stephen Curry", "GSW", 26.7, 5.0)])


def test_str() -> None:
    """str gives the team and size."""
    assert str(Roster.from_data(ROWS, "BOS")) == "BOS: 3 players"
