"""A subclass of PlayerSeason for centers."""

from src.player_season import PlayerSeason


class Center(PlayerSeason):
    """
    A center's (C) 2023-24 season stats with one team.

    Centers play near the basket, so much of their value comes from
    rebounds and blocked shots rather than scoring or passing. A Center is a
    PlayerSeason with rebounds and blocks per game added.
    """

    def __init__(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        player_name: str,
        team: str,
        points_per_game: float,
        assists_per_game: float,
        rebounds_per_game: float,
        blocks_per_game: float,
    ) -> None:
        """
        Create a Center.

        Args:
            player_name: the player's name, e.g. "Bam Adebayo"
            team: the team abbreviation, e.g. "MIA"
            points_per_game: average points per game that season
            assists_per_game: average assists per game that season
            rebounds_per_game: average total rebounds per game that season
            blocks_per_game: average blocked shots per game that season

        Raises:
            ValueError: if any per-game stat is negative, or team is not a
                three-letter abbreviation
        """
        super().__init__(player_name, team, points_per_game, assists_per_game)
        if rebounds_per_game < 0 or blocks_per_game < 0:
            raise ValueError("rebounds and blocks per game cannot be negative")
        self.rebounds_per_game = rebounds_per_game
        self.blocks_per_game = blocks_per_game

    def rebounds_plus_blocks(self) -> float:
        """
        Return rebounds plus blocks per game, a center's defensive work.

        Returns:
            rebounds_per_game + blocks_per_game
        """
        return self.rebounds_per_game + self.blocks_per_game

    def impact_score(self) -> float:
        """
        Return points plus assists plus rebounds plus blocks.

        A rebound wins the ball back and a block stops a shot, so for a
        center these count alongside scoring and passing.

        Returns:
            points_per_game + assists_per_game + rebounds_per_game
            + blocks_per_game
        """
        return super().impact_score() + self.rebounds_plus_blocks()
