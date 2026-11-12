# Check-in 4: Classes and Properties

Run the demo from the repository root:

```
python3 -m src.players
```

It loads the NBA 2023-24 dataset, keeps one row per player (using the same
`one_row_per_player()` function as my check-in 3 analysis), turns every row
into a `PlayerSeason`, `Guard`, or `Center`, and uses all three classes and
both properties.

## The three classes

| Class | File | Rows it represents | Adds |
|---|---|---|---|
| `PlayerSeason` (superclass) | [src/player_season.py](src/player_season.py) | Any player; forwards (SF, PF) use it directly | `team` and `points_per_game` properties, `points_plus_assists()`, `is_combined_total()`, `impact_score()`, `__str__()` |
| `Guard(PlayerSeason)` | [src/guard.py](src/guard.py) | Point guards and shooting guards (PG, SG) | `turnovers_per_game`, `assist_to_turnover_ratio()`, overrides `impact_score()` |
| `Center(PlayerSeason)` | [src/center.py](src/center.py) | Centers (C) | `rebounds_per_game`, `blocks_per_game`, `rebounds_plus_blocks()`, overrides `impact_score()` |

`make_player()` in [src/players.py](src/players.py) picks the class from the
`Pos` column. A few players are listed at two positions, like `"C-PF"`. I
use the first listed position as the player's main position, so `"C-PF"`
becomes a `Center`. When I run the demo, the 533 players split into 220
guards, 95 centers, and 218 forwards.

## UML diagram

![UML class diagram](uml_diagram.png)

The hollow arrows point from `Guard` and `Center` to `PlayerSeason`. That
arrow means inheritance: each subclass "is a" `PlayerSeason`. `impact_score()`
is listed in all three classes because both subclasses override it. `team`
and `points_per_game` are properties: the values are stored in the private
attributes `_team` and `_points_per_game`, and the getters and setters
control access to them.

The same diagram as text, in case the image doesn't show:

```mermaid
classDiagram
    class PlayerSeason {
        +str player_name
        -str _team
        -float _points_per_game
        +float assists_per_game
        +str team «property»
        +float points_per_game «property»
        +points_plus_assists() float
        +is_combined_total() bool
        +impact_score() float
        +__str__() str
    }
    class Guard {
        +float turnovers_per_game
        +assist_to_turnover_ratio() float
        +impact_score() float
    }
    class Center {
        +float rebounds_per_game
        +float blocks_per_game
        +rebounds_plus_blocks() float
        +impact_score() float
    }
    PlayerSeason <|-- Guard
    PlayerSeason <|-- Center
```

### Why Guard and Center are subclasses of PlayerSeason

- **It's an "is-a" relationship.** A guard *is* a player season: like every
  row, it has a name, a team, points, and assists. It also needs everything
  `PlayerSeason` can do (for example, `is_combined_total()` still matters
  for a guard who was traded). Inheriting means none of that is written
  twice.
- **Each position needs its own extra stats.** My check-in 3 analysis
  showed that positions do different jobs. Point guards average the most
  assists (3.66 per game), and centers average the most rebounds (5.52)
  and blocks (0.83). Assists and turnovers also go together
  (r = 0.820). So a guard needs turnovers and an assist-to-turnover ratio,
  and a center needs rebounds and blocks.
- **Why forwards don't get their own class.** Forwards don't have one stat
  that defines the position, the way turnovers define guards and rebounds
  and blocks define centers. So I let forwards use `PlayerSeason` directly
  with its general score. A `Forward` class wouldn't add anything.
- **Why Guard and Center are siblings.** A center isn't a kind of guard,
  and a guard isn't a kind of center. Each one only adds its own stats, so
  both inherit straight from `PlayerSeason`.
- **Overriding `impact_score()` is polymorphism.** Each class answers "how
  much did this player add per game?" with the stats that fit its position:
  - `PlayerSeason`: points + assists
  - `Guard`: points + assists − turnovers (a turnover gives the ball to the
    other team, and assists and turnovers go together)
  - `Center`: points + assists + rebounds + blocks

  Both overrides call `super().impact_score()` and then add or subtract, so
  the shared part is written once. `top_by_impact()` and the inherited
  `__str__()` just call `player.impact_score()` without checking the class,
  and each object runs its own version.

**About the all-positions ranking in the demo:** the "Top 5 by impact" list
is there to show polymorphism, one call giving different results for
different classes. It isn't meant as a fair comparison across positions.
Centers get rebounds and blocks added to their score, so they naturally rank
higher. When I run it, the top 5 are four centers (Joel Embiid, Nikola
Jokić, Anthony Davis, Domantas Sabonis) and one guard (Luka Dončić).

## The two properties (both have setters)

Both properties are in `PlayerSeason`, so `Guard` and `Center` inherit them.
The constructor assigns through the setters (`self.team = team` and
`self.points_per_game = points_per_game`), so the setter checks run when an
object is created and every time the value changes later.

### 1. `points_per_game`

- **Getter:** returns the stored `_points_per_game`.
- **Setter:** raises `ValueError` if the new value is negative.
- **Why:** a player can't score negative points, and every score depends on
  this value (`points_plus_assists()` and all three versions of
  `impact_score()`). The value needs to be changeable, for example if a
  stat gets corrected. My constructor already rejected negative points, but
  with a plain attribute, `player.points_per_game = -3` *after* creation
  would be accepted and break every score. The setter closes that gap. Code
  that reads `player.points_per_game` didn't have to change.

### 2. `team`

- **Getter:** returns the stored `_team`.
- **Setter:** strips spaces, converts to uppercase, and raises `ValueError`
  unless the result is exactly three letters.
- **Why:** players get traded (the dataset has a row for each team plus a
  "TOT" row for traded players), so the team has to be changeable. But
  `is_combined_total()` checks `team == "TOT"`, so a value like `"tot"` or
  `" TOT"` would wrongly give `False`, and the player could be counted
  twice. The setter cleans the value so that check always works, and it
  rejects values that aren't abbreviations, like `"Knicks"`.

The last two sections of the demo use both properties on the first player
in the data (Precious Achiuwa). It changes his team with `" nyk "`, which
becomes `"NYK"`, and shows `"Knicks"` being rejected. Then it corrects his
points to 7.0 (his score updates) and shows `-3.0` being rejected.

## Tests

`python3 -m pytest` runs 59 tests, and every method has at least one:

- [tests/test_player_season.py](tests/test_player_season.py): the
  constructor, both property getters and setters (valid values, the 0
  edge case, rejected values, cleaned input), `points_plus_assists`,
  `is_combined_total`, `impact_score`, `__str__`
- [tests/test_guard.py](tests/test_guard.py): the constructor (including the
  inherited checks), `assist_to_turnover_ratio` (real row and no-turnover
  edge case), the overridden `impact_score`, the inherited `__str__`
- [tests/test_center.py](tests/test_center.py): the constructor,
  `rebounds_plus_blocks`, the overridden `impact_score`
- [tests/test_players.py](tests/test_players.py): `make_player` for each
  class and for dual positions, `make_players`, `top_by_impact`, and the
  demo `main()` on the real data

The tests that say they use real rows (Stephen Curry, Tyus Jones, Bam
Adebayo, Rudy Gobert, Jayson Tatum, and Precious Achiuwa's TOR and TOT rows)
use the exact numbers from the dataset. All three class files have 100%
test coverage, pylint scores 10/10, and `mypy --strict` passes.
