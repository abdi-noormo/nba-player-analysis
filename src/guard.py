"""A subclass of PlayerSeason for guards (point guards and shooting guards)."""

from src.player_season import PlayerSeason


class Guard(PlayerSeason):
    """
    A guard's (PG or SG) 2023-24 season stats with one team.

    Guards handle the ball the most, so besides points and assists they are
    judged by how often they lose the ball. A Guard is a PlayerSeason with
    turnovers per game added.
    """

    def __init__(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        player_name: str,
        team: str,
        points_per_game: float,
        assists_per_game: float,
        turnovers_per_game: float,
    ) -> None:
        """
        Create a Guard.

        Args:
            player_name: the player's name, e.g. "Stephen Curry"
            team: the team abbreviation, e.g. "GSW"
            points_per_game: average points per game that season
            assists_per_game: average assists per game that season
            turnovers_per_game: average turnovers per game that season

        Raises:
            ValueError: if any per-game stat is negative, or team is not a
                three-letter abbreviation
        """
        super().__init__(player_name, team, points_per_game, assists_per_game)
        if turnovers_per_game < 0:
            raise ValueError("turnovers per game cannot be negative")
        self.turnovers_per_game = turnovers_per_game

    def assist_to_turnover_ratio(self) -> float:
        """
        Return assists per turnover, the usual way to rate a ball handler.

        Returns:
            assists_per_game / turnovers_per_game, or infinity if the
            guard averaged no turnovers
        """
        if self.turnovers_per_game == 0:
            return float("inf")
        return self.assists_per_game / self.turnovers_per_game

    def impact_score(self) -> float:
        """
        Return points plus assists, minus turnovers.

        A turnover ends the possession without a shot, so it takes away
        from what a guard adds by scoring and passing.

        Returns:
            points_per_game + assists_per_game - turnovers_per_game
        """
        return super().impact_score() - self.turnovers_per_game
