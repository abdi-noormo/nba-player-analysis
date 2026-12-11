"""A team's roster: an iterable collection of PlayerSeason objects."""

from collections.abc import Iterable, Iterator

import pandas as pd

from src.player_season import PlayerSeason
from src.players import make_players


class Roster(Iterable[PlayerSeason]):
    """
    The players who played for one team in 2023-24.

    A Roster implements the Iterable interface, so it can be used in a for
    loop, list(), sum(), and anything else that takes an iterable. It
    inherits from collections.abc.Iterable to make that explicit, and it
    provides the one method that interface requires: __iter__.

    Iterating gives the players from the highest to the lowest scorer,
    using PlayerSeason's comparison protocol.
    """

    def __init__(self, team: str, players: Iterable[PlayerSeason]) -> None:
        """
        Create a Roster.

        Args:
            team: the team abbreviation, e.g. "BOS"
            players: the team's players (a copy is stored, so changing the
                original list later does not change the roster)

        Raises:
            ValueError: if any player is not on this team
        """
        self.team = team.strip().upper()
        self._players = list(players)
        for player in self._players:
            if player.team != self.team:
                raise ValueError(f"{player.player_name} plays for {player.team}, "
                                 f"not {self.team}")

    @classmethod
    def from_data(cls, data: pd.DataFrame, team: str) -> "Roster":
        """
        Build the roster of one team from the dataset.

        This is a class method because it is another way to construct a
        Roster: it starts from the dataset instead of a list of players,
        does the filtering, then calls cls(...). Using cls instead of
        writing Roster means a subclass of Roster would get an object of
        the subclass. It can't be an instance method because there is no
        Roster yet when it is called.

        A traded player's "TOT" row is not a team, so it never matches;
        the player appears on each team's roster with that team's row.

        Args:
            data: the dataset, one row per player per team
            team: the team abbreviation, e.g. "BOS"

        Returns:
            a Roster with one player for each row of that team
        """
        code = team.strip().upper()
        return cls(code, make_players(data[data["Tm"] == code]))

    def __iter__(self) -> Iterator[PlayerSeason]:
        """
        Return an iterator over the players, highest scorer first.

        Each call sorts the players and returns a new iterator, so a Roster
        can be looped over again and again (every loop starts at the
        beginning). The roster itself is not an iterator: it has no
        __next__, and it doesn't remember a position.

        Returns:
            an iterator giving each player once, by points per game from
            highest to lowest
        """
        return iter(sorted(self._players, reverse=True))

    def __len__(self) -> int:
        """
        Return how many players are on the roster.

        Returns:
            the number of players
        """
        return len(self._players)

    def __str__(self) -> str:
        """
        Return a short description of the roster.

        Returns:
            the team and number of players, e.g. "BOS: 17 players"
        """
        return f"{self.team}: {len(self)} players"
