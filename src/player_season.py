"""A class representing one row of the NBA 2023-24 player stats dataset."""


class PlayerSeason:
    """
    One NBA player's 2023-24 season stats with one team.

    Each row of the dataset is one player on one team for the 2023-24
    season, so one PlayerSeason object represents one row. A player who was
    traded mid-season has a row for each team, plus a "TOT" row for their
    combined stats.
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
        """
        if points_per_game < 0 or assists_per_game < 0:
            raise ValueError("points and assists per game cannot be negative")
        self.player_name = player_name
        self.team = team
        self.points_per_game = points_per_game
        self.assists_per_game = assists_per_game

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
