"""Leaderboards that rank players by different stats."""

from abc import ABC, abstractmethod
from collections.abc import Iterable

from src.center import Center
from src.guard import Guard
from src.player_season import PlayerSeason


class Ranking(ABC):
    """
    An abstract leaderboard: which players count, and how they are scored.

    Every leaderboard does the same steps: keep the eligible players, score
    them, and sort from the best score down. top() does those steps once
    for every subclass. A subclass only fills in the two parts that differ
    between leaderboards: is_eligible() and score().

    Ranking is an abstract class, not an interface, because besides its
    abstract methods it has a concrete method (top) that subclasses share.
    """

    @abstractmethod
    def is_eligible(self, player: PlayerSeason) -> bool:
        """
        Return whether a player belongs on this leaderboard.

        It is abstract because each leaderboard has its own rule, e.g. only
        guards with 5+ assists for ball handling, and only centers for
        rebounds and blocks. Scoring a forward's turnovers wouldn't make
        sense, so score() can assume the player passed this check.

        Args:
            player: the player to check

        Returns:
            True if the player should be ranked
        """

    @abstractmethod
    def score(self, player: PlayerSeason) -> float:
        """
        Return the number this leaderboard ranks a player by.

        It is abstract because what "best" means is the whole point of a
        leaderboard and differs for each one, so there is no general version
        Ranking could provide.

        Args:
            player: an eligible player

        Returns:
            the player's score; higher ranks first
        """

    def top(self, players: Iterable[PlayerSeason], count: int = 5) -> list[PlayerSeason]:
        """
        Return the best eligible players, best first.

        Args:
            players: the players to rank (a list, a Roster, ...)
            count: how many to return

        Returns:
            up to count eligible players, by score from highest to lowest
        """
        eligible = [player for player in players if self.is_eligible(player)]
        return sorted(eligible, key=self.score, reverse=True)[:count]


class ImpactRanking(Ranking):
    """Every player, ranked by their own class's impact_score()."""

    def is_eligible(self, player: PlayerSeason) -> bool:
        """
        Every player is eligible.

        Args:
            player: the player to check

        Returns:
            True
        """
        return True

    def score(self, player: PlayerSeason) -> float:
        """
        Return the player's impact score.

        Args:
            player: the player to score

        Returns:
            player.impact_score()
        """
        return player.impact_score()


class BallHandlingRanking(Ranking):
    """Guards who pass a lot, ranked by assists per turnover."""

    def __init__(self, min_assists: float = 5.0) -> None:
        """
        Create a BallHandlingRanking.

        Args:
            min_assists: the fewest assists per game a guard needs to be
                ranked (a guard with 1 assist and 0.1 turnovers isn't a
                great passer, just a rare one)
        """
        self.min_assists = min_assists

    def is_eligible(self, player: PlayerSeason) -> bool:
        """
        Only guards with at least min_assists assists per game.

        Args:
            player: the player to check

        Returns:
            True for a Guard with enough assists
        """
        return isinstance(player, Guard) and player.assists_per_game >= self.min_assists

    def score(self, player: PlayerSeason) -> float:
        """
        Return assists per turnover.

        Args:
            player: an eligible player (a Guard)

        Returns:
            the guard's assist-to-turnover ratio
        """
        assert isinstance(player, Guard)
        return player.assist_to_turnover_ratio()


class InteriorDefenseRanking(Ranking):
    """Centers, ranked by rebounds plus blocks."""

    def is_eligible(self, player: PlayerSeason) -> bool:
        """
        Only centers.

        Args:
            player: the player to check

        Returns:
            True for a Center
        """
        return isinstance(player, Center)

    def score(self, player: PlayerSeason) -> float:
        """
        Return rebounds plus blocks per game.

        Args:
            player: an eligible player (a Center)

        Returns:
            the center's rebounds_plus_blocks()
        """
        assert isinstance(player, Center)
        return player.rebounds_plus_blocks()
