# NBA Player Analysis (2023-24)

An object-oriented Python project that loads NBA 2023-24 per-game player
stats, models each player as a typed object, and ranks them with
position-aware leaderboards. It also includes a pandas exploratory data
analysis of the dataset.

Built as the semester project for CS 2100 at Northeastern University.

## What it does

- **Loads and cleans the data.** The dataset has 575 rows for 533
  players. Traded players get one row per team plus a combined `TOT` row,
  and the code handles them without double-counting.
- **Models players by position.** Each row becomes a `Guard`, `Center`,
  or general `PlayerSeason`, chosen from the player's main position. Each
  class has its own idea of "impact":
  - all players: points + assists
  - guards: points + assists − turnovers
  - centers: also credited for rebounds and blocks
- **Ranks players with leaderboards.** These include overall impact,
  ball handling (assist-to-turnover ratio for guards with 5+ assists) and
  interior defense (rebounds + blocks for centers).
- **Builds team rosters** that you can loop over from top scorer down.
- **Explores the data** with missing-value checks, summary statistics,
  text histograms, correlations and group comparisons by position, age and
  starter status.

## Sample output

```
Top scorers at any position:
  Center       Joel Embiid              36.1 ppg
  Guard        Luka Dončić              33.6 ppg
  PlayerSeason Giannis Antetokounmpo    31.3 ppg
  Guard        Shai Gilgeous-Alexander  31.1 ppg
  PlayerSeason Kevin Durant             29.1 ppg

Assists per turnover (guards, 5+ assists):
  Tyus Jones               7.50
  Chris Paul               6.00
  Mike Conley              5.82

Rebounds + blocks (centers):
  Anthony Davis            14.60
  Rudy Gobert              14.60
  Joel Embiid              13.50
```

## Design highlights

| Concept | Where |
|---|---|
| Inheritance and polymorphism (`Guard`, `Center` override `impact_score`) | [src/guard.py](src/guard.py), [src/center.py](src/center.py) |
| Interface (`ImpactRated`, one abstract method) | [src/impact_rated.py](src/impact_rated.py) |
| Abstract base class with a template method (`Ranking.top`) and three concrete leaderboards | [src/rankings.py](src/rankings.py) |
| Comparison protocol with `@functools.total_ordering` (players sort by points per game, ties broken by name and team) | [src/player_season.py](src/player_season.py) |
| Custom iterable (`Roster`) and an alternative constructor (`Roster.from_data` class method) | [src/roster.py](src/roster.py) |
| Properties with validated setters, and a static method for parsing positions | [src/player_season.py](src/player_season.py) |
| Exploratory data analysis with pandas | [src/data_analysis.py](src/data_analysis.py) |

The design reasoning for each part is written up in
[check_in_4.md](check_in_4.md) and [check_in_5.md](check_in_5.md), with a
UML class diagram in [uml_diagram.png](uml_diagram.png). A
[stakeholder-value matrix](stakeholder_value_matrix.md) looks at who is
affected by software like this, from fans to the players themselves.

## Running it

You need Python 3.9+. Install the dependencies, then run everything from
the repository root:

```bash
pip install -r requirements.txt
python3 -m src.check_in_5      # rankings, rosters and leaderboards
python3 -m src.players         # player classes on the real data
python3 -m src.data_analysis   # exploratory data analysis
```

## Quality

- 96 pytest tests, including runs against the real dataset:
  `python3 -m pytest`
- Type-checked with `mypy --strict`
- Pylint score of 10/10

## Data

[`res/Nba 23-24 data cs2100.csv`](res/Nba%2023-24%20data%20cs2100.csv)
holds per-game averages for the 2023-24 NBA season, one row per player per
team. It covers about the first half of the season: the most games anyone
played is 45 of 82.
