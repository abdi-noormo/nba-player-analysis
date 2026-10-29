"""
Exploratory data analysis of the NBA 2023-24 player stats dataset.

Run from the repository root with: python3 -m src.data_analysis

Every stat is a per-game average, and the data covers about the first half
of the season (the most games anyone played is 45 of 82).
"""

import textwrap
from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).resolve().parent.parent / "res" / "Nba 23-24 data cs2100.csv"

# Each shooting percentage and the attempts column it is calculated from.
PERCENT_ATTEMPTS = {"FG%": "FGA", "3P%": "3PA", "2P%": "2PA", "eFG%": "FGA", "FT%": "FTA"}

# Players under this many minutes take too few shots for their shooting
# percentages to mean much, so shooting comparisons skip them.
MIN_MINUTES = 15.0

# Pairs whose relationship says something about basketball (unlike FG and
# PTS, where one is mostly made of the other).
PAIRS_OF_INTEREST = [("MP", "PTS"), ("AST", "TOV"), ("TRB", "BLK"), ("3PA", "FT%"),
                     ("FGA", "FG%"), ("Age", "MP"), ("Age", "PTS")]


def load_data(path: Path = DATA_PATH) -> pd.DataFrame:
    """
    Load the dataset from a CSV file.

    Args:
        path: the CSV file to read (defaults to the NBA dataset in res/)

    Returns:
        a DataFrame with one row per player per team
    """
    return pd.read_csv(path)


def one_row_per_player(data: pd.DataFrame) -> pd.DataFrame:
    """
    Keep one row per player.

    A traded player has a row for each team plus a "TOT" row for their
    combined stats, so only the "TOT" row is kept to avoid double counting.

    Args:
        data: the full dataset

    Returns:
        the rows that describe each player's whole season
    """
    traded = data.loc[data["Tm"] == "TOT", "Player"]
    keep = (data["Tm"] == "TOT") | ~data["Player"].isin(traded)
    return data[keep].reset_index(drop=True)


def missing_value_report(data: pd.DataFrame) -> pd.DataFrame:
    """
    Count the missing values in each column that has any.

    Args:
        data: the dataset

    Returns:
        a DataFrame indexed by column name with the number of missing
        values ("missing") and the fraction of rows missing ("rate")
    """
    missing = data.isna().sum()
    missing = missing[missing > 0]
    return pd.DataFrame({"missing": missing, "rate": missing / len(data)})


def missing_with_no_attempts(data: pd.DataFrame) -> "pd.Series[float]":
    """
    Check whether missing shooting percentages come from players who didn't shoot.

    Args:
        data: the dataset

    Returns:
        a Series indexed by percentage column (e.g. "FT%") giving the
        fraction of its missing values from players whose attempts per game
        round to zero; 1.0 means every missing value is explained that way
    """
    fractions = {}
    for percent, attempts in PERCENT_ATTEMPTS.items():
        missing = data[data[percent].isna()]
        if len(missing) > 0:
            fractions[percent] = float((missing[attempts] == 0).mean())
    return pd.Series(fractions, dtype=float)


def numeric_summary(data: pd.DataFrame) -> pd.DataFrame:
    """
    Summarize each numerical column, skipping missing values.

    Args:
        data: the dataset

    Returns:
        a DataFrame indexed by column name with the mean, variance, std,
        min, median, max, and skew of each numerical column (positive skew
        means a long tail of high values)
    """
    numbers = data.select_dtypes(include="number")
    return pd.DataFrame({
        "mean": numbers.mean(), "variance": numbers.var(), "std": numbers.std(),
        "min": numbers.min(), "median": numbers.median(), "max": numbers.max(),
        "skew": numbers.skew(),
    })


def text_histogram(values: "pd.Series[float]", bins: int = 8, width: int = 40) -> str:
    """
    Draw a histogram of a numerical column as text.

    Args:
        values: the values to plot; missing values are skipped
        bins: the number of equal-width bars
        width: the number of "#" characters in the longest bar

    Returns:
        one line per bar showing its range, a bar of "#"s, and its count
    """
    present = values.dropna()
    counts = pd.cut(present, bins=bins).value_counts(sort=False)
    largest = max(int(counts.max()), 1)
    lines = []
    for interval, count in zip(counts.index, counts):
        # pd.cut starts the first bar a little below the smallest value.
        left = max(float(interval.left), float(present.min()))
        hashes = "#" * round(int(count) / largest * width)
        lines.append(f"  {left:7.2f} to {interval.right:7.2f} | {hashes} {int(count)}")
    return "\n".join(lines)


def categorical_summary(column: "pd.Series[str]") -> pd.DataFrame:
    """
    Count how often each category appears.

    Args:
        column: a categorical column, e.g. positions or teams

    Returns:
        a DataFrame indexed by category with its "count" and its "share"
        of the rows, most common first
    """
    counts = column.value_counts()
    return pd.DataFrame({"count": counts, "share": counts / len(column)})


def primary_position(data: pd.DataFrame) -> "pd.Series[str]":
    """
    Get each player's main position.

    A few players are listed at two positions, like "SG-PG"; the first one
    listed is the one they played most.

    Args:
        data: the dataset

    Returns:
        a Series of positions: "PG", "SG", "SF", "PF", or "C"
    """
    return data["Pos"].str.split("-").str[0]


def age_group(data: pd.DataFrame) -> "pd.Series[str]":
    """
    Put each player in an age group.

    Args:
        data: the dataset

    Returns:
        a Series of labels: "19-22", "23-26", "27-30", or "31+"
    """
    return pd.cut(data["Age"], bins=[0, 22, 26, 30, 100],
                  labels=["19-22", "23-26", "27-30", "31+"]).astype(str)


def is_starter(data: pd.DataFrame) -> "pd.Series[bool]":
    """
    Decide whether each player is a starter.

    Args:
        data: the dataset

    Returns:
        a Series of booleans, True for players who started at least half
        the games they played
    """
    return data["GS"] >= data["G"] / 2


def correlation(data: pd.DataFrame, first: str, second: str) -> float:
    """
    Find the Pearson correlation between two numerical columns.

    Near 1 means the two go up together, near -1 means one goes down when
    the other goes up, and near 0 means no straight-line relationship.

    Args:
        data: the dataset
        first: the name of one column
        second: the name of the other column

    Returns:
        the correlation, from -1 to 1, skipping rows where either value is
        missing (NaN if a column never changes)
    """
    return float(data[first].corr(data[second]))


def strongest_correlations(data: pd.DataFrame, count: int = 10) -> pd.DataFrame:
    """
    Find the pairs of numerical columns with the strongest correlations.

    Args:
        data: the dataset
        count: how many pairs to return

    Returns:
        a DataFrame with columns "first", "second", and "r", sorted from
        the strongest relationship (positive or negative) to the weakest
    """
    columns = list(data.select_dtypes(include="number").columns)
    pairs = pd.DataFrame([
        {"first": first, "second": second, "r": correlation(data, first, second)}
        for i, first in enumerate(columns) for second in columns[i + 1:]
    ])
    order = pairs["r"].abs().sort_values(ascending=False).index
    return pairs.loc[order].head(count).reset_index(drop=True)


def group_means(data: pd.DataFrame, groups: "pd.Series[str]",
                columns: list[str]) -> pd.DataFrame:
    """
    Average some columns within each group.

    Args:
        data: the dataset
        groups: the group of each row, lined up with data's rows
        columns: the names of the columns to average

    Returns:
        a DataFrame with one row per group: a "players" column counting the
        rows in the group, then the average of each requested column
    """
    means = data[columns].groupby(groups).mean()
    means.insert(0, "players", groups.value_counts())
    return means


def show(title: str, table: pd.DataFrame, decimals: int = 2) -> None:
    """
    Print a table under a heading.

    Args:
        title: the heading to print above the table
        table: the table to print
        decimals: how many decimal places to round to
    """
    print(f"\n--- {title} ---")
    print(table.round(decimals).to_string())


def analyze_variables(rows: pd.DataFrame, players: pd.DataFrame) -> None:
    """
    Print the analysis of each variable on its own.

    Args:
        rows: the full dataset, one row per player per team
        players: one row per player
    """
    print("\n===== PART 1: EACH VARIABLE ON ITS OWN =====")
    print(f"{len(rows)} rows but {len(players)} players: traded players have a row per "
          "team plus a 'TOT' row,\nso each player is counted once using their 'TOT' row.")
    show("Missing values", missing_value_report(players), 3)
    print("Fraction of those from players with ~0 attempts:")
    print(missing_with_no_attempts(players).to_string())
    show("Numerical variables", numeric_summary(players), 3)
    for column in ["PTS", "MP", "Age", "AST", "FT%"]:
        print(f"\nDistribution of {column}:\n{text_histogram(players[column])}")
    for column in ["Pos", "Tm"]:
        show(f"Categories of {column}", categorical_summary(players[column]).head(12), 3)


def analyze_relationships(players: pd.DataFrame) -> None:
    """
    Print the analysis of how the variables are related.

    Args:
        players: one row per player
    """
    print("\n===== PART 2: HOW THE VARIABLES ARE RELATED =====")
    show("Strongest correlations (mostly built in, e.g. PTS comes from FG)",
         strongest_correlations(players), 3)
    print("\n--- Selected pairs ---")
    for first, second in PAIRS_OF_INTEREST:
        print(f"  {first:>4} vs {second:<4} r = {correlation(players, first, second):6.3f}")
    regulars = players[players["MP"] >= MIN_MINUTES]
    print(f"  FGA vs FG% ({MIN_MINUTES:.0f}+ min only) r = "
          f"{correlation(regulars, 'FGA', 'FG%'):6.3f}")
    show("Averages by position", group_means(
        players, primary_position(players),
        ["MP", "PTS", "AST", "TRB", "ORB", "BLK", "STL", "3PA"]))
    show(f"Shooting by position ({MIN_MINUTES:.0f}+ min only)", group_means(
        regulars, primary_position(regulars), ["3PA", "3P%", "FG%", "FT%"]), 3)
    show("Averages by age group",
         group_means(players, age_group(players), ["G", "GS", "MP", "PTS"]), 1)
    starters = is_starter(players).map({True: "starter", False: "bench"})
    show("Starters vs. bench",
         group_means(players, starters, ["Age", "MP", "PTS", "AST", "TRB", "FG%"]))


def print_interpretations(players: pd.DataFrame) -> None:
    """
    Print what the analysis means for real basketball.

    Args:
        players: one row per player
    """
    print("\n===== PART 3: WHAT IT MEANS IN THE REAL WORLD =====")
    pts = numeric_summary(players).loc["PTS"]
    pos = group_means(players, primary_position(players), ["AST", "TRB", "BLK", "3PA"])
    minutes = group_means(players, age_group(players), ["MP"])["MP"]
    regulars = players[players["MP"] >= MIN_MINUTES]
    findings = [
        f"Scoring is very unequal: the median player scores {pts['median']:.1f} points, "
        f"the mean is {pts['mean']:.1f}, and the max is {pts['max']:.1f}. A few stars "
        "carry the scoring while most players have supporting roles.",
        f"Playing time drives the counting stats (minutes vs. points r = "
        f"{correlation(players, 'MP', 'PTS'):.2f}), so comparing a starter to a bench "
        "player fairly needs a per-minute stat.",
        f"Positions are different jobs. Centers average {pos.loc['C', 'TRB']:.1f} rebounds "
        f"and {pos.loc['C', 'BLK']:.1f} blocks but {pos.loc['C', '3PA']:.1f} threes; point "
        f"guards average {pos.loc['PG', 'AST']:.1f} assists. Centers shoot close to the "
        "basket, so they have the best FG% but the worst FT%.",
        f"Players who shoot more threes make more free throws (r = "
        f"{correlation(players, '3PA', 'FT%'):.2f}): both reflect pure shooting skill.",
        f"Ball handlers create and lose the ball the most (assists vs. turnovers r = "
        f"{correlation(players, 'AST', 'TOV'):.2f}).",
        f"Shooting a lot doesn't hurt accuracy: among regulars, attempts vs. FG% r = "
        f"{correlation(regulars, 'FGA', 'FG%'):.2f}.",
        f"Players aged 27-30 get the most minutes ({minutes['27-30']:.1f} vs. "
        f"{minutes['19-22']:.1f} for ages 19-22), fitting the idea that players peak "
        "in their late 20s, though age alone only weakly predicts any stat.",
        "Missing values only mean a player never took that kind of shot, and players "
        "with few shots can show 0% or 100%, so only compare percentages between "
        "players with enough attempts.",
        "This is a half-season snapshot, so injuries, trades, and streaks matter more "
        "than they would over a full season.",
    ]
    for number, finding in enumerate(findings, start=1):
        print("\n" + textwrap.fill(f"{number}. {finding}", width=80,
                                   subsequent_indent="   ", break_on_hyphens=False))


def main() -> None:
    """Run the whole analysis and print the results."""
    rows = load_data()
    players = one_row_per_player(rows)
    analyze_variables(rows, players)
    analyze_relationships(players)
    print_interpretations(players)


if __name__ == "__main__":
    main()
