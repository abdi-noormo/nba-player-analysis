"""A class representing one row of the NBA 2023-24 player stats dataset."""

from functools import total_ordering

from src.impact_rated import ImpactRated


@total_ordering
class PlayerSeason(ImpactRated):
    """
    One NBA player's 2023-24 season stats with one team.

    Each row of the dataset is one player on one team for the 2023-24
    season, so one PlayerSeason object represents one row. A player who was
    traded mid-season has a row for each team, plus a "TOT" row for their
    combined stats.

    PlayerSeason is the superclass for players at every position. Forwards
    (SF and PF) use it directly; Guard and Center are subclasses that add
    the stats that matter most for their position.

    PlayerSeasons can be compared and sorted (the comparison protocol).
    They are ordered by points per game, then by name and team to break
    ties, so sorted(players) runs from the lowest scorer to the highest.
    @total_ordering fills in <=, >, and >= from __eq__ and __lt__.
    """

    # The setters let a player's team and points change, so the value
    # __eq__ uses could change while the object is in a set or dict key.
    # Python already turns off hashing when __eq__ is defined; this says so.
    __hash__ = None  # type: ignore[assignment]

    def __init__(
        self,
        player_name: str,
        team: str,
        points_per_game: float,
        assists_per_game: float,
    ) -> None:
        """
        Create a PlayerSeason.

        Args:
            player_name: the player's name, e.g. "Stephen Curry"
            team: the team abbreviation, e.g. "GSW" ("TOT" for a traded
                player's combined stats)
            points_per_game: average points per game that season
            assists_per_game: average assists per game that season

        Raises:
            ValueError: if points_per_game or assists_per_game is negative
                (or, from the team setter, if team is not a three-letter
                abbreviation)
        """
        if points_per_game < 0 or assists_per_game < 0:
            raise ValueError("points and assists per game cannot be negative")
        self.player_name = player_name
        # These go through the property setters below, so the same checks
        # apply when an object is created and whenever it is changed later.
        self.team = team
        self.points_per_game = points_per_game
        self.assists_per_game = assists_per_game

    @property
    def points_per_game(self) -> float:
        """
        Average points per game that season.

        Returns:
            the points per game, never negative
        """
        return self._points_per_game

    @points_per_game.setter
    def points_per_game(self, value: float) -> None:
        """
        Change the points per game, e.g. after the league corrects a stat.

        Args:
            value: the new points per game

        Raises:
            ValueError: if value is negative
        """
        if value < 0:
            raise ValueError("points per game cannot be negative")
        self._points_per_game = value

    @property
    def team(self) -> str:
        """
        The team abbreviation, e.g. "GSW", or "TOT" for combined stats.

        Returns:
            a three-letter, uppercase team abbreviation
        """
        return self._team

    @team.setter
    def team(self, value: str) -> None:
        """
        Change the team, e.g. when the player is traded.

        The abbreviation is stored in uppercase, so "gsw" and "GSW" are
        treated as the same team.

        Args:
            value: the new team abbreviation

        Raises:
            ValueError: if value is not three letters
        """
        cleaned = value.strip().upper()
        if len(cleaned) != 3 or not cleaned.isalpha():
            raise ValueError(f"team must be a three-letter abbreviation, got {value!r}")
        self._team = cleaned

    def points_plus_assists(self) -> float:
        """
        Return points per game plus assists per game.

        This is a simple way to measure how much a player contributed to
        the offense: points they scored themselves plus passes that led
        directly to a teammate scoring.

        Returns:
            points_per_game + assists_per_game
        """
        return self.points_per_game + self.assists_per_game

    def is_combined_total(self) -> bool:
        """
        Return whether this row is a traded player's combined ("TOT") stats.

        A traded player has one row per team plus a "TOT" row, so this lets
        a program avoid counting the same player twice.

        Returns:
            True if team is "TOT", otherwise False
        """
        return self.team == "TOT"

    def impact_score(self) -> float:
        """
        Return a single number for how much the player helped per game.

        For a general player this is points plus assists. Subclasses
        override it to also count the stats their position is judged by.

        Returns:
            the player's impact per game
        """
        return self.points_plus_assists()

    def __str__(self) -> str:
        """
        Return a short description of the player.

        Returns:
            the name, team, and impact score, e.g.
            "Stephen Curry (GSW): impact 31.7"
        """
        return f"{self.player_name} ({self.team}): impact {self.impact_score():.1f}"

    def _sort_key(self) -> tuple[float, str, str]:
        """
        Return the values used to compare and sort players.

        Returns:
            (points_per_game, player_name, team)
        """
        return (self.points_per_game, self.player_name, self.team)

    def __eq__(self, other: object) -> bool:
        """
        Return whether two objects are the same player row.

        Two rows are equal when they have the same points per game, name,
        and team, the same values __lt__ compares, so a == b exactly when
        neither a < b nor b < a.

        Args:
            other: the object to compare with

        Returns:
            True if other is a PlayerSeason with the same sort key;
            NotImplemented if other is not a PlayerSeason
        """
        if not isinstance(other, PlayerSeason):
            return NotImplemented
        return self._sort_key() == other._sort_key()

    def __lt__(self, other: object) -> bool:
        """
        Return whether this player scored fewer points per game than other.

        Points per game is the NBA's official scoring ranking and means the
        same thing at every position, unlike impact_score, which counts
        extra stats for guards and centers. Ties are broken by name, then
        team, so the order is always the same.

        Args:
            other: the player to compare with

        Returns:
            True if this player comes first in sorted order;
            NotImplemented if other is not a PlayerSeason
        """
        if not isinstance(other, PlayerSeason):
            return NotImplemented
        return self._sort_key() < other._sort_key()

    @staticmethod
    def main_position(position: str) -> str:
        """
        Return the main position from the dataset's "Pos" value.

        A few players are listed at two positions, like "SG-PG". The first
        one listed is the one they played most, so "SG-PG" becomes "SG".

        This is a static method because it only works with the string it
        is given: it needs no player (self) and no class (cls). It belongs
        in PlayerSeason because it is about how the dataset describes
        players, and it can be called before any player object exists, as
        make_player does to decide which class to create.

        Args:
            position: the "Pos" value, e.g. "PG" or "C-PF"

        Returns:
            the first position listed, e.g. "C" for "C-PF"
        """
        return position.strip().split("-", maxsplit=1)[0]
