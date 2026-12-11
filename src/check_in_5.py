"""
Demo for check-in 5, run on the real NBA 2023-24 data.

Run from the repository root with: python3 -m src.check_in_5

It shows the comparison protocol, the Iterable Roster, the ImpactRated
interface and Ranking abstract class, and the static and class methods.
"""

import pandas as pd

from src.data_analysis import load_data, one_row_per_player
from src.guard import Guard
from src.impact_rated import ImpactRated
from src.player_season import PlayerSeason
from src.players import make_players
from src.rankings import (BallHandlingRanking, ImpactRanking,
                          InteriorDefenseRanking, Ranking)
from src.roster import Roster


def show_comparisons(players: list[PlayerSeason]) -> None:
    """
    Compare and sort players with the comparison protocol.

    Args:
        players: one PlayerSeason per player
    """
    print("--- 1. Comparison protocol (ordered by points per game) ---")
    by_name = {player.player_name: player for player in players}
    curry, tatum = by_name["Stephen Curry"], by_name["Jayson Tatum"]
    print(f"  Curry {curry.points_per_game} ppg, Tatum {tatum.points_per_game} ppg")
    print(f"  curry < tatum:  {curry < tatum}")
    print(f"  curry >= tatum: {curry >= tatum}   (>= comes from @total_ordering)")
    copy = PlayerSeason("Stephen Curry", "GSW", curry.points_per_game, 0.0)
    print(f"  curry == a new PlayerSeason with the same name, team, points: {curry == copy}")
    print(f"  max(players): {max(players).player_name} (the league's top scorer)")
    print("  sorted(players, reverse=True)[:5], top scorers at any position:")
    for player in sorted(players, reverse=True)[:5]:
        print(f"    {type(player).__name__:<12} {player.player_name:<24} "
              f"{player.points_per_game} ppg")


def show_roster(rows_data: pd.DataFrame) -> None:
    """
    Build a Roster with the class method and iterate over it.

    Args:
        rows_data: the full dataset (one row per player per team)
    """
    print("\n--- 2. Iterable: Roster.from_data(data, 'BOS') (class method) ---")
    celtics = Roster.from_data(rows_data, "BOS")
    print(f"  {celtics}")
    for number, player in enumerate(celtics, start=1):
        print(f"  {number:>2}. {player.player_name:<24} {player.points_per_game:>5} ppg")
    print("  The same roster can be looped over again; each loop starts over:")
    print(f"  first loop's first player: {next(iter(celtics)).player_name}, "
          f"second loop's: {next(iter(celtics)).player_name}")
    total = sum(player.points_per_game for player in celtics)
    print(f"  sum of points per game over the roster: {total:.1f}")
    print("  Rankings take any iterable, so a Roster works too. Top 3 on the "
          "Celtics by impact:")
    for player in ImpactRanking().top(celtics, 3):
        print(f"    {player}")


def show_abstract_classes(players: list[PlayerSeason]) -> None:
    """
    Use the ImpactRated interface and the Ranking abstract class.

    Args:
        players: one PlayerSeason per player
    """
    print("\n--- 3. Abstract classes ---")
    print(f"  Every player is an ImpactRated: "
          f"{all(isinstance(player, ImpactRated) for player in players)}")
    for abstract in (ImpactRated, Ranking):
        try:
            abstract()  # type: ignore[abstract]  # pylint: disable=abstract-class-instantiated
        except TypeError as error:
            print(f"  {abstract.__name__}() refused: {error}")
    leaderboards: list[tuple[str, Ranking]] = [
        ("Impact (all players)", ImpactRanking()),
        ("Assists per turnover (guards, 5+ assists)", BallHandlingRanking()),
        ("Rebounds + blocks (centers)", InteriorDefenseRanking()),
    ]
    for title, ranking in leaderboards:
        print(f"  {title}:")
        for player in ranking.top(players, 3):
            print(f"    {player.player_name:<24} {ranking.score(player):.2f}")


def show_static_method() -> None:
    """Call the static method PlayerSeason.main_position."""
    print("\n--- 4. Static method: PlayerSeason.main_position ---")
    for position in ["PG", "SG-PG", "C-PF"]:
        print(f"  PlayerSeason.main_position({position!r}) = "
              f"{PlayerSeason.main_position(position)!r}")
    print("  make_player uses it to choose the class: 'SG-PG' rows become a "
          f"{Guard.__name__}.")


def main() -> None:
    """Run every part of the check-in 5 demo on the real data."""
    rows = load_data()
    players = make_players(one_row_per_player(rows))
    show_comparisons(players)
    show_roster(rows)
    show_abstract_classes(players)
    show_static_method()


if __name__ == "__main__":
    main()
