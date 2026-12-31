# The World Tournament
Optional, and only open once the story is over. The original has nothing like it. It uses the maps of Buu's Fury's own World Tournament, and the rivals come from the story of Legacy of Goku 1. Built in tools/tournament.py and tools/champions.py, and called by one line in tools/start.py. Without that line the rest of the game is as it was, and nothing else depends on it.

## What happens
| Step | Where | What happens |
|---|---|---|
| 1 | Goku's house | Chi-Chi tells Goku about a phone call, the first time he comes home after the end. The journal then lists the tournament. Saves from after the ending get the news too. |
| 2 | Pepper Town, east of the cafe | The announcer takes Goku along in his plane. This also works without the news. Whoever says no can still do his quiz. |
| 3 | The grounds | Bulma stands by the plane, at a save pad. The blue pad next to it takes Goku back into the air, and once he has a title he can land on it too. Past the gate are three stalls and Roshi, then Chi-Chi and Gohan in the courtyard. Gohan knows about Piccolo in the final, and only talks about him after the first title. The food and the infirmary's beds fill his health. |
| 4 | The waiting room | A save pad, Krillin and Yamcha. The announcer calls each round, and Goku starts it with full health. |
| 5 | The arena | Three rounds, below. After each of the first two he is back in the waiting room. |
| 6 | The arena | The champion gets 5 stat points, once. Then the announcer can start another tournament, against the same three or against stronger rivals. |

Someone who loses goes on from the last save, like anywhere else in the game, so the announcer mentions the pad before every round.

## The rounds
| Round | Opponent | How he fights | Song |
|---|---|---|---|
| 1 | Raditz | As in the story | 50 |
| 2 | Nappa | As in the story | 50 |
| 3 | Piccolo, as Ma Junior | Like Nappa and Ginyu, and fires two energy blasts in a row | 51 |

Everyone waits until Goku comes near. Enemy types 86 and 78 copy Raditz and Nappa from the story, with other numbers. Type 90 copies the retail cyborg and has a plan from tools/moves.py.

Raditz, Nappa, Ginyu and Frieza are dead by then. King Yemma gives them one day off for the tournament, which the announcer explains. Vegeta is alive, because the wish brought back everyone Frieza killed.

## Stronger rivals
A champion chooses before each tournament. After the first or second round he can also ask to start over and choose again. Each of these three fights as he does in the story.

| Round | Opponent | How he fights | Song |
|---|---|---|---|
| 1 | Captain Ginyu | As in the story, without the body change | 51 |
| 2 | Vegeta | As in the story, without the Great Ape | 44 |
| 3 | Frieza in his last form | As in the story | 23 |

Whoever beats all three gets 8 stat points and three Senzu Beans, once. Enemy types 91, 10 and 122 copy theirs from the story, with other numbers.

## Maps and flags
- Maps (7, 1) to (7, 6): the landing place, the grounds, the courtyard, the infirmary, the waiting room and the arena. Their retail people and scenes are gone. Three doors are new, because the retail ones lie where nobody can walk or set Goku down inside a wall. The arena has no way out until the round is over.
- Flags 308 to 313 are the talks and wins of the three rounds, and are lowered when a tournament ends. 314 is the news and 315 the first title. 316 is up while the stronger rivals are chosen, and 317 is the title won against them.

## Choices
- The original has no tournament. The owner allows one after the ending, as long as its rivals are villains or people from Legacy of Goku 1, decided on 2026-12-30.
- UNVERIFIED with the owner: the six rivals, their order, King Yemma's day off and the prizes.
- Krillin, Yamcha and Tien have no fighting art in Buu's Fury, so none of them fights.
- The map of the Earth has no mark for the island, but the small map in the air does, once Goku has won.

## Evidence
VERIFIED on Linux with tools/check_tournament.py, straight on from the ending: the news, the journal, the way in and out, the food, a loss and the way back from the save pad, all three rounds, the prize, the lowered flags, the choice of rivals, a loss to Ginyu and starting over. The scripted player, who only punches, won 8 of 8 against Raditz, 8 of 8 against Nappa and 6 of 8 against Piccolo.
VERIFIED from a champion's save with the same functions: the three stronger rounds, their prize and the flight home. He won 6 of 8 against Ginyu, 7 of 8 against Vegeta and 5 of 8 against Frieza, and in longer tries 14 of 20, 15 of 20 and 14 of 22. With 150 to 350 more health and three to five more strength they won most fights.
VERIFIED in long series on Windows, from the start of each round: he won 279 of 360 against Piccolo, 392 of 473 against Ginyu, 296 of 341 against Vegeta and 2234 of 3070 against Frieza. Eight fights can still go badly by chance: tools/check_tournament.py once stopped at 3 of 8 against Frieza.
VERIFIED saves from the waiting room, made when the tournament had other rivals, load there, and Goku can enter all six rounds from them, with the flags of the earlier rounds raised by hand. Flags, maps and enemy type numbers are the same as then.
UNVERIFIED how the fights feel to someone who uses the Super Saiyan.
