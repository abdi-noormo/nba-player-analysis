# Stakeholder-Value Matrix

**The software:** a program that loads the NBA 2023-24 player stats dataset (one row per player per team, plus a "TOT" row for traded players) and lets users look up and compare players by points and assists per game.

## Stakeholders

1. **Fans**: people who follow the NBA and use the program to look up and compare their favorite players.
2. **Fantasy basketball players**: people who pick real players for fantasy teams and use the stats to decide who to draft or trade for.
3. **NBA players**: the people whose stats are in the dataset. They don't use the program, but it describes them.
4. **Coaches and scouts**: team staff who judge players' performance when deciding on signings, trades, and playing time.
5. **Sports journalists**: writers who use stats to back up articles and rankings that many people read.

## Values

1. **Accuracy**: the stats are correct and the program calculates with them correctly.
2. **Privacy**: personal details about players (like their age) are handled respectfully, and the program doesn't link the stats to more personal information than it needs, even though the data is public.
3. **Fairness**: the program doesn't make players look better or worse than they really are.
4. **Transparency**: users can see where the numbers come from and how any total or ranking is calculated.
5. **Usability**: people can find and understand the information they want without being stats experts.

## Matrix

| Stakeholder | Accuracy | Privacy | Fairness | Transparency | Usability |
|---|---|---|---|---|---|
| **Fans** | Fans repeat these numbers in arguments and on social media, so a wrong stat spreads misinformation about a player. | Fans want stats, not personal details; pairing stats with personal details like age could invite unfair "washed up" or "too old" attacks on players. | Fans comparing a starter to a bench player should see that a points-plus-assists total doesn't account for minutes played or role. | Fans should be able to see that the totals are simply points + assists, so they know what the number means. | Most fans aren't analysts, so search by name and plain labels ("points per game") matter more than advanced stats. |
| **Fantasy basketball players** | Fantasy players make draft and trade decisions (sometimes with money on the line) based on these numbers, so errors cost them directly. | Fantasy players mostly need stats, so the program doesn't need to show personal details to serve them. | A season with few games played can look better or worse than it really was; fantasy players need that context so they aren't misled. | Knowing which team and how many games a stat covers (a traded player's team row vs. their TOT row) lets fantasy players judge how much to trust it. | Fantasy players compare many players quickly, so the program should make side-by-side comparisons easy. |
| **NBA players** | Players' reputations and contracts can be affected by how their stats are reported; a wrong number misrepresents their work. | Players are in the data without being asked; the program should only show what's needed and avoid personal details that aren't about basketball. | A points-plus-assists total ignores defense and rebounding, so defensive players can look worse than they are. | Players (and their agents) should be able to see exactly how a total was calculated if it's used to judge them. | Players don't use the program directly, so usability matters less to them, but clear labels prevent their stats from being misread. |
| **Coaches and scouts** | Scouts use stats to decide who to sign or play; bad data could lead to a poor decision about someone's career. | Scouts may want more personal detail, like age or injury history, which creates tension with players' privacy; the program should keep personal details limited. | Scouts need to know the totals don't capture defense or team role, so they don't overlook valuable players. | Scouts need to know the data source and that a traded player has multiple rows so they can check it against their own information. | Scouts are experts, so they care more about sorting and filtering than about simplified explanations. |
| **Sports journalists** | Journalists publish to large audiences, so a wrong stat in an article misleads many people at once. | Journalists should report on performance, not personal details, unless it's relevant to the story. | A ranking built only on points and assists can produce unfair headlines ("worst player") about players whose value is elsewhere. | Journalists need to cite where the numbers came from and explain how a ranking was made so readers can trust it. | Journalists work on deadlines, so the program should make it fast to find a specific player and team. |
