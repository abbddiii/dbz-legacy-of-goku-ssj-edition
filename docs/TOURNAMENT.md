# The World Tournament
Optional, and only open once the story is over. The original has nothing like it. It uses the maps and most of the fighters of Buu's Fury's own World Tournament, which this story had no other use for. Built in tools/tournament.py and called by one line in tools/start.py. Without that line the rest of the game is as it was, and nothing else depends on it.

## What happens
| Step | Where | What happens |
|---|---|---|
| 1 | Goku's house | Chi-Chi tells Goku about a phone call, the first time he comes home after the end. The journal then lists the tournament. Saves from after the ending get the news too. |
| 2 | Pepper Town, east of the cafe | The announcer takes Goku along in his plane. This also works without the news. Whoever says no can still do his quiz. |
| 3 | The grounds | Bulma stands by the plane, at a save pad, and calls Nimbus when Goku wants to leave. Past the gate are three stalls and Roshi, then Chi-Chi and Gohan in the courtyard. The food and the infirmary's beds fill his health. |
| 4 | The waiting room | A save pad, Krillin and Yamcha. The announcer calls each round, and Goku starts it with full health. |
| 5 | The arena | Three rounds, below. After each of the first two he is back in the waiting room. |
| 6 | The arena | The champion gets 5 stat points, once. Then the announcer can start another tournament. |

Someone who loses goes on from the last save, like anywhere else in the game, so the announcer mentions the pad before every round.

## The rounds
| Round | Opponent | How he fights | Song |
|---|---|---|---|
| 1 | A contestant | Punches and kicks | 50 |
| 2 | A ninja without a name | Keeps away and throws stars | 50 |
| 3 | Piccolo, as Ma Junior | Like Nappa and Ginyu, and fires two energy blasts in a row | 51 |

Everyone waits until Goku comes near. Enemy types 86 and 78 are the retail ones with other numbers. Type 90 copies the retail cyborg and has a plan from tools/moves.py.

## Maps and flags
- Maps (7, 1) to (7, 6): the landing place, the grounds, the courtyard, the infirmary, the waiting room and the arena. Their retail people and scenes are gone. Three doors are new, because the retail ones lie where nobody can walk or set Goku down inside a wall. The arena has no way out until the round is over.
- Flags 308 to 313 are the talks and wins of the three rounds, and are lowered when a tournament ends. 314 is the news and 315 the first title.

## Choices made for the owner to review
- The whole tournament is this build's own addition, and so are the three opponents. Broly and Janemba are left for a possible second step, because they come from later films.
- Krillin, Yamcha and Tien have no fighting art in Buu's Fury, so none of them fights.
- Hercule, Videl and the others of the retail tournament stay away, because the story is years too early for them.
- The map of the Earth has no mark for it.

## Evidence
VERIFIED in tools/check_tournament.py, from a save made after the ending of an earlier build and straight on from the ending of this one: the news, the journal, the way in and out, the food, a loss and the way back from the save pad, all three rounds, the prize, the lowered flags and the flight home. In both, the scripted player, who only punches, won 8 of 8 against the contestant, 8 of 8 against the ninja and 7 of 8 against Piccolo. With 800 health and strength 19 Piccolo lost every time.
UNVERIFIED a second tournament played to its end, and how the fights feel to someone who uses the Super Saiyan.
