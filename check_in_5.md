# Check-in 5: Comparison, Iteration, Abstract Classes, Static and Class Methods

Run the demo from the repository root:

```
python3 -m src.check_in_5
```

It loads the NBA 2023-24 dataset, builds the same `PlayerSeason` / `Guard` /
`Center` objects as check-in 4, and runs one section for each requirement
below. Outputs quoted here are from that run.

| Requirement | Where |
|---|---|
| Comparison protocol | `PlayerSeason.__eq__`, `__lt__`, `@total_ordering` in [src/player_season.py](src/player_season.py) |
| Iterable | `Roster` in [src/roster.py](src/roster.py) |
| Interface | `ImpactRated` in [src/impact_rated.py](src/impact_rated.py) |
| Abstract class | `Ranking` in [src/rankings.py](src/rankings.py) |
| Static method | `PlayerSeason.main_position` in [src/player_season.py](src/player_season.py) |
| Class method | `Roster.from_data` in [src/roster.py](src/roster.py) |

## 1. Comparison protocol: `PlayerSeason`

`PlayerSeason` defines `__eq__` and `__lt__`, and the `@functools.total_ordering`
decorator fills in `<=`, `>`, and `>=` from them. `Guard` and `Center` inherit
all of it. Players are ordered by **points per game**, with ties broken by
**name** and then **team**.

### Why this implementation is appropriate

- **Points per game is the natural order for players.** It's how the NBA
  ranks its scoring leaders, and it means the same thing at every position.
  I didn't use `impact_score()`. Each class computes it differently (centers
  get rebounds and blocks added), so it isn't a fair way to compare a guard
  with a center. My check-in 4 demo showed this: four of the top five by
  impact were centers. The leaderboards in section 3 handle those
  position-specific rankings instead.
- **`__eq__` and `__lt__` use the same key, `(points, name, team)`.** That
  keeps them consistent: `a == b` exactly when neither `a < b` nor `b < a`.
  If I compared only points, Curry and some other 26.7 ppg player would be
  "equal" without being the same player. The tie-breakers also make
  `sorted()` give the same order every time.
- **Team is in the key because of traded players.** Precious Achiuwa has a
  TOR row and an NYK row with the same name. Without the team, two
  different rows with the same points would count as equal.
- **Comparing with a non-player returns `NotImplemented`.** Then
  `player == "Curry"` is just `False`, and `player < 5` raises `TypeError`
  the way Python's built-in types do, instead of crashing inside my code.
- **`__hash__ = None`.** Defining `__eq__` already turns off hashing in
  Python. I set it explicitly because the `team` and `points_per_game`
  setters can change the values `__eq__` uses. A player stored in a set
  would end up under the wrong hash after a trade.

### Running it

```
curry < tatum:  True
curry >= tatum: False   (>= comes from @total_ordering)
curry == a new PlayerSeason with the same name, team, points: True
max(players): Joel Embiid (the league's top scorer)
sorted(players, reverse=True)[:5], top scorers at any position:
  Center       Joel Embiid              36.1 ppg
  Guard        Luka Dončić              33.6 ppg
  PlayerSeason Giannis Antetokounmpo    31.3 ppg
  Guard        Shai Gilgeous-Alexander  31.1 ppg
  PlayerSeason Kevin Durant             29.1 ppg
```

`sorted()` and `max()` don't need a `key=` argument because the objects
know how to compare themselves. Guards, centers, and forwards sort together
in one list.

## 2. Iterable: `Roster`

A `Roster` is one team's players. It inherits from `collections.abc.Iterable`
and implements that interface's one required method, `__iter__`, which
returns the players **from highest to lowest scorer**. It also has `__len__`
and `__str__`.

```python
def __iter__(self) -> Iterator[PlayerSeason]:
    return iter(sorted(self._players, reverse=True))
```

`sorted()` here uses the comparison protocol from section 1.

**How the iteration works.** A `Roster` is an *iterable*, not an *iterator*.
It has no `__next__` and doesn't keep track of a position. Every call to
`iter(roster)`, which every `for` loop makes, creates a **new** iterator
over a freshly sorted list. So:

- you can loop over the same roster any number of times, and each loop
  starts from the top scorer;
- two loops over the same roster (even nested ones) don't interfere;
- the iterator itself is used up after one pass (`list(it)` a second time
  is empty), but the roster isn't;
- because it sorts on every call, a stat correction made through the
  `points_per_game` setter shows up in the next loop.

### Running it

```
BOS: 17 players
 1. Jayson Tatum              27.0 ppg
 2. Jaylen Brown              23.1 ppg
 3. Kristaps Porziņģis        19.5 ppg
 ...
17. Jordan Walsh               0.0 ppg
first loop's first player: Jayson Tatum, second loop's: Jayson Tatum
sum of points per game over the roster: 147.6
```

The demo loops over the roster with `for ... in enumerate(celtics)`, loops
again with `next(iter(...))`, and passes it to `sum(...)` and to
`Ranking.top()`. All of those accept any iterable.

## 3. Abstract classes

### `ImpactRated` (an interface)

`ImpactRated` has no data and no concrete methods, only one abstract
method. `PlayerSeason` now inherits from it, so `Guard` and `Center` do too.

- **`impact_score()` (abstract).** Its purpose is to require every kind of
  player to give a single number for how much they helped per game. There's
  no general formula for that: guards are judged with turnovers, centers
  with rebounds and blocks. So the interface only states that the method
  must exist, and each class supplies the formula. If a class forgets it,
  Python refuses to create objects of that class (`TypeError: Can't
  instantiate abstract class ...`). Code like `ImpactRanking` and
  `top_by_impact()` only depends on "has an `impact_score()`", not on a
  particular class.

### `Ranking` (an abstract class)

`Ranking` is a leaderboard. Every leaderboard follows the same steps: keep
the eligible players, score them, and sort best first. The concrete method
`top(players, count)` does those steps once for all leaderboards. It is an
abstract *class* rather than an interface because it contains this shared,
concrete code. There are three subclasses: `ImpactRanking`,
`BallHandlingRanking`, and `InteriorDefenseRanking`. They replace the
separate sorting code I wrote for each list in check-in 4.

- **`is_eligible(player)` (abstract).** Decides who belongs on the board.
  Each leaderboard has its own rule (only guards with 5+ assists, only
  centers, everyone), and `score()` can rely on the player having passed
  it. For example, the ball-handling score can assume the player is a
  `Guard` with a turnover stat.
- **`score(player)` (abstract).** Decides what "best" means for the board:
  assists per turnover, rebounds plus blocks, or impact. This is the whole
  difference between leaderboards, so `Ranking` can't provide a general
  version.

### Running it

```
Every player is an ImpactRated: True
ImpactRated() refused: Can't instantiate abstract class ImpactRated with abstract method impact_score
Ranking() refused: Can't instantiate abstract class Ranking with abstract methods is_eligible, score
Assists per turnover (guards, 5+ assists):
  Tyus Jones               7.50
  Chris Paul               6.00
  Mike Conley              5.82
Rebounds + blocks (centers):
  Anthony Davis            14.60
  Rudy Gobert              14.60
  Joel Embiid              13.50
```

## 4. Static and class methods

### Static method: `PlayerSeason.main_position(position)`

It turns the dataset's `Pos` value into the main position:
`"SG-PG"` → `"SG"` and `"C-PF"` → `"C"`. `make_player()` in
[src/players.py](src/players.py) calls it on every row to decide whether to
create a `Guard`, `Center`, or `PlayerSeason`.

**Why static:** it only uses the string it's given. It needs no player
(`self`) and no class (`cls`). It has to work *before* any player object
exists, because its answer decides which class to create. It still belongs
in `PlayerSeason` because it's about how the dataset describes players.

```
PlayerSeason.main_position('SG-PG') = 'SG'
PlayerSeason.main_position('C-PF') = 'C'
```

### Class method: `Roster.from_data(data, team)`

It builds a team's roster straight from the dataset. It keeps the rows
where `Tm` matches the team, turns them into player objects, and calls
`cls(team, players)`. The demo calls `Roster.from_data(rows, "BOS")`.

**Why a class method:** it is an alternative constructor, another way to
create a `Roster`. There's no `Roster` yet when it's called, so it can't be
an instance method. It receives the class as `cls` and builds the object
with `cls(...)` instead of naming `Roster` directly, so a subclass of
`Roster` gets an object of the subclass back (a test checks this). A static
method would have to hard-code `Roster` and lose that.

## Tests

`python3 -m pytest` runs 96 tests (37 of them new):

- [tests/test_comparison.py](tests/test_comparison.py): `<`, the operators
  from `@total_ordering`, tie-breaking by name and team, equality,
  comparing with other types, sorting a mix of subclasses, ordering after a
  setter changes points, hashing being off, and `main_position`
- [tests/test_roster.py](tests/test_roster.py): iteration order, iterating
  twice, a fresh iterator each time, an empty roster, `from_data` (classes,
  cleaned team code, traded players, subclasses), and the constructor's
  checks
- [tests/test_rankings.py](tests/test_rankings.py): the abstract classes
  can't be created, a class missing `impact_score` can't be created, each
  leaderboard's eligibility and score, and `top` on a list and a `Roster`
- [tests/test_check_in_5.py](tests/test_check_in_5.py): the demo runs on
  the real data

Every new class has 100% test coverage, pylint scores 10/10, and
`mypy --strict` passes.
