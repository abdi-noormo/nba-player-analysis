"""A class representing one row of the NBA 2023-24 player stats dataset."""


class PlayerSeason:
    """
    One NBA player's 2023-24 season stats with one team.

    Each row of the dataset is one player on one team for the 2023-24
    season, so one PlayerSeason object represents one row. A player who was
    traded mid-season has a row for each team, plus a "TOT" row for their
    combined stats.

    PlayerSeason is the superclass for players at every position. Forwards
    (SF and PF) use it directly; Guard and Center are subclasses that add
    the stats that matter most for their position.
    """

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
