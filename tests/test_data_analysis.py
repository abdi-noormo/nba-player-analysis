"""Tests for the data analysis functions."""

import math

import pandas as pd
import pytest

from src.data_analysis import (
    age_group,
    categorical_summary,
    correlation,
    group_means,
    is_starter,
    load_data,
    main,
    missing_value_report,
    missing_with_no_attempts,
    numeric_summary,
    one_row_per_player,
    primary_position,
    strongest_correlations,
    text_histogram,
)


def make_rows() -> pd.DataFrame:
    """
    Make a small dataset with one traded player (Achiuwa) and one who
    wasn't (Adebayo).
    """
    return pd.DataFrame(
        {
            "Player": ["Precious Achiuwa", "Precious Achiuwa",
                       "Precious Achiuwa", "Bam Adebayo"],
            "Pos": ["C-PF", "C", "PF", "C"],
            "Age": [24, 24, 24, 26],
            "Tm": ["TOT", "TOR", "NYK", "MIA"],
            "G": [37, 25, 12, 34],
            "GS": [0, 0, 0, 34],
            "3PA": [1.4, 1.9, 0.5, 0.0],
            "3P%": [0.264, 0.277, 0.167, None],
            "PTS": [6.6, 7.7, 4.3, 21.4],
        }
    )


def test_load_data_real_file() -> None:
    """The real dataset has 575 rows and starts with Precious Achiuwa."""
    data = load_data()
    assert len(data) == 575
    assert data.loc[0, "Player"] == "Precious Achiuwa"


def test_one_row_per_player_keeps_tot_row() -> None:
    """A traded player keeps only their TOT row; others keep their row."""
    players = one_row_per_player(make_rows())
    assert list(players["Tm"]) == ["TOT", "MIA"]


def test_one_row_per_player_real_file() -> None:
    """The real dataset has 533 different players."""
    players = one_row_per_player(load_data())
    assert len(players) == 533
    assert players["Player"].is_unique


def test_missing_value_report() -> None:
    """Only 3P% is missing, in 1 of the 4 rows."""
    report = missing_value_report(make_rows())
    assert list(report.index) == ["3P%"]
    assert report.loc["3P%", "missing"] == 1
    assert report.loc["3P%", "rate"] == pytest.approx(0.25)


def test_missing_with_no_attempts_real_file() -> None:
    """Every missing shooting percentage belongs to a player with ~0 attempts."""
    fractions = missing_with_no_attempts(load_data())
    assert (fractions == 1.0).all()


def test_numeric_summary() -> None:
    """The summary of PTS matches values worked out by hand."""
    summary = numeric_summary(make_rows())
    assert summary.loc["PTS", "mean"] == pytest.approx(10.0)
    assert summary.loc["PTS", "min"] == pytest.approx(4.3)
    assert summary.loc["PTS", "max"] == pytest.approx(21.4)
    assert summary.loc["PTS", "median"] == pytest.approx(7.15)
    assert summary.loc["PTS", "variance"] == pytest.approx(
        make_rows()["PTS"].var()
    )


def test_numeric_summary_skips_text_columns() -> None:
    """Text columns like Player and Tm aren't summarized."""
    summary = numeric_summary(make_rows())
    assert "Player" not in summary.index
    assert "Tm" not in summary.index


def test_text_histogram_counts() -> None:
    """Each value lands in one bar, and missing values are skipped."""
    values = pd.Series([1.0, 1.0, 1.0, 9.0, None])
    lines = text_histogram(values, bins=2, width=10).splitlines()
    assert len(lines) == 2
    assert lines[0].endswith("########## 3")
    assert lines[1].endswith("### 1")


def test_categorical_summary() -> None:
    """Counts and shares are sorted with the most common category first."""
    summary = categorical_summary(pd.Series(["C", "PG", "C", "C"]))
    assert list(summary.index) == ["C", "PG"]
    assert summary.loc["C", "count"] == 3
    assert summary.loc["PG", "share"] == pytest.approx(0.25)


def test_primary_position() -> None:
    """A two-position listing becomes its first position."""
    positions = primary_position(make_rows())
    assert list(positions) == ["C", "C", "PF", "C"]


def test_age_group_boundaries() -> None:
    """Ages at the edges of each group land in the right group."""
    data = pd.DataFrame({"Age": [19, 22, 23, 26, 27, 30, 31, 39]})
    assert list(age_group(data)) == [
        "19-22", "19-22", "23-26", "23-26", "27-30", "27-30", "31+", "31+"
    ]


def test_is_starter() -> None:
    """Starting exactly half your games counts as a starter."""
    data = pd.DataFrame({"G": [10, 10, 10], "GS": [0, 5, 4]})
    assert list(is_starter(data)) == [False, True, False]


def test_correlation_perfect() -> None:
    """Columns that rise together have r = 1; opposite ones have r = -1."""
    data = pd.DataFrame({"a": [1, 2, 3], "b": [2, 4, 6], "c": [3, 2, 1]})
    assert correlation(data, "a", "b") == pytest.approx(1.0)
    assert correlation(data, "a", "c") == pytest.approx(-1.0)


@pytest.mark.filterwarnings("ignore:invalid value encountered")
def test_correlation_constant_column() -> None:
    """A column that never changes has no correlation (NaN)."""
    data = pd.DataFrame({"a": [1, 2, 3], "b": [5, 5, 5]})
    assert math.isnan(correlation(data, "a", "b"))


def test_strongest_correlations_order() -> None:
    """Pairs are sorted by strength, counting negative correlations too."""
    data = pd.DataFrame(
        {"a": [1, 2, 3, 4], "b": [4, 3, 2, 1], "c": [1, 3, 2, 5]}
    )
    pairs = strongest_correlations(data, count=2)
    assert len(pairs) == 2
    assert (pairs.loc[0, "first"], pairs.loc[0, "second"]) == ("a", "b")
    assert pairs.loc[0, "r"] == pytest.approx(-1.0)


def test_group_means() -> None:
    """Each group gets its average and a count of its players."""
    data = make_rows()
    means = group_means(data, data["Player"], ["PTS"])
    assert means.loc["Precious Achiuwa", "PTS"] == pytest.approx(6.2)
    assert means.loc["Precious Achiuwa", "players"] == 3
    assert means.loc["Bam Adebayo", "players"] == 1


def test_main_prints_all_parts(capsys: pytest.CaptureFixture[str]) -> None:
    """Running the whole analysis prints all three parts."""
    main()
    output = capsys.readouterr().out
    assert "PART 1" in output
    assert "PART 2" in output
    assert "PART 3" in output
