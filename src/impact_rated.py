"""An interface for anything that can be rated with a single impact number."""

from abc import ABC, abstractmethod


class ImpactRated(ABC):  # pylint: disable=too-few-public-methods
    """
    Something whose value per game can be summed up as one number.

    This is an interface: it has no data and no concrete methods, only the
    one abstract method every implementing class must provide. PlayerSeason
    implements it, so Guard and Center do too. Code that only needs a
    score (like ImpactRanking or top_by_impact) can rely on this interface
    instead of on a particular class.
    """

    @abstractmethod
    def impact_score(self) -> float:
        """
        Return a single number for how much this helped per game.

        It is abstract because there is no sensible general formula: each
        kind of player is judged by different stats (turnovers for guards,
        rebounds and blocks for centers), so each class has to decide for
        itself. Making it abstract means Python refuses to create an object
        of a class that forgot to define it.

        Returns:
            the impact per game; higher is better
        """
