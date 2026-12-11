"""
Build PlayerSeason, Guard, and Center objects from the dataset.

Run from the repository root with: python3 -m src.players

This shows all three classes and both properties working on the real
NBA 2023-24 data.
"""

from typing import Any

import pandas as pd

from src.center import Center
from src.data_analysis import load_data, one_row_per_player
from src.guard import Guard
from src.player_season import PlayerSeason


def make_player(row: "pd.Series[Any]") -> PlayerSeason:
    """
    Create the right kind of object for one row of the dataset.

    A few players are listed at two positions, like "SG-PG". The first
    listed position is used as the player's main position (so "SG-PG"
    counts as SG).

    Args:
        row: one row of the dataset

    Returns:
        a Guard for PG and SG, a Center for C, and a plain PlayerSeason
        for forwards (SF and PF)
    """
    name, team = str(row["Player"]), str(row["Tm"])
    points, assists = float(row["PTS"]), float(row["AST"])
    position = PlayerSeason.main_position(str(row["Pos"]))
    if position in ("PG", "SG"):
        return Guard(name, team, points, assists, float(row["TOV"]))
    if position == "C":
        return Center(name, team, points, assists,
                      float(row["TRB"]), float(row["BLK"]))
    return PlayerSeason(name, team, points, assists)


def make_players(data: pd.DataFrame) -> list[PlayerSeason]:
    """
    Create an object for every row of the dataset.

    Args:
        data: the dataset (or part of it)

    Returns:
        one PlayerSeason, Guard, or Center per row, in the same order
    """
    return [make_player(row) for _, row in data.iterrows()]


def top_by_impact(players: list[PlayerSeason], count: int = 5) -> list[PlayerSeason]:
    """
    Find the players with the highest impact scores.

    Each object uses its own class's impact_score, so guards lose points
    for turnovers and centers gain points for rebounds and blocks.

    Args:
        players: the players to rank
        count: how many to return

    Returns:
        the top players, highest impact first
    """
    return sorted(players, key=lambda player: player.impact_score(), reverse=True)[:count]


def main() -> None:
    """Build objects from the real data and show the classes and properties."""
    players = make_players(one_row_per_player(load_data()))
    guards = [p for p in players if isinstance(p, Guard)]
    centers = [p for p in players if isinstance(p, Center)]
    forwards = [p for p in players if not isinstance(p, (Guard, Center))]
    print(f"{len(players)} players: {len(guards)} Guards, {len(centers)} Centers, "
          f"{len(forwards)} forwards (plain PlayerSeason)")

    print("\n--- Top 5 by impact, all positions (each uses its own impact_score) ---")
    for player in top_by_impact(players):
        print(f"  {type(player).__name__:<12} {player}")

    print("\n--- Best ball-handling guards (assists per turnover, 5+ assists) ---")
    passers = [g for g in guards if g.assists_per_game >= 5]
    for guard in sorted(passers, key=Guard.assist_to_turnover_ratio, reverse=True)[:5]:
        print(f"  {guard.player_name:<22} {guard.assist_to_turnover_ratio():.2f}")

    print("\n--- Top centers by rebounds + blocks ---")
    for center in sorted(centers, key=Center.rebounds_plus_blocks, reverse=True)[:5]:
        print(f"  {center.player_name:<22} {center.rebounds_plus_blocks():.1f}")

    print("\n--- Property: team (setter cleans and checks it) ---")
    player = players[0]
    print(f"  Before trade: {player}")
    player.team = " nyk "
    print(f"  After player.team = ' nyk ': {player}")
    try:
        player.team = "Knicks"
    except ValueError as error:
        print(f"  player.team = 'Knicks' rejected: {error}")

    print("\n--- Property: points_per_game (setter blocks negatives) ---")
    print(f"  {player.player_name} scores {player.points_per_game} per game")
    player.points_per_game = 7.0
    print(f"  After a stat correction to 7.0: {player}")
    try:
        player.points_per_game = -3.0
    except ValueError as error:
        print(f"  player.points_per_game = -3.0 rejected: {error}")


if __name__ == "__main__":
    main()
