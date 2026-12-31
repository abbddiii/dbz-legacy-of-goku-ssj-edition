# The World Tournament
Optional, and only open once the story is over. The original has nothing like it. It uses the maps and most of the fighters of Buu's Fury's own World Tournament, which this story had no other use for. Built in tools/tournament.py and tools/champions.py, and called by one line in tools/start.py. Without that line the rest of the game is as it was, and nothing else depends on it.

## What happens
| Step | Where | What happens |
|---|---|---|
| 1 | Goku's house | Chi-Chi tells Goku about a phone call, the first time he comes home after the end. The journal then lists the tournament. Saves from after the ending get the news too. |
| 2 | Pepper Town, east of the cafe | The announcer takes Goku along in his plane. This also works without the news. Whoever says no can still do his quiz. |
| 3 | The grounds | Bulma stands by the plane, at a save pad. The blue pad next to it takes Goku back into the air, and once he has a title he can land on it too. Past the gate are three stalls and Roshi, then Chi-Chi and Gohan in the courtyard. Gohan knows who the third opponent is, and only talks about him after the first title. The food and the infirmary's beds fill his health. |
| 4 | The waiting room | A save pad, Krillin and Yamcha. The announcer calls each round, and Goku starts it with full health. |
| 5 | The arena | Three rounds, below. After each of the first two he is back in the waiting room. |
| 6 | The arena | The champion gets 5 stat points, once. Then the announcer can start another tournament, against the same three or against stronger rivals. |

Someone who loses goes on from the last save, like anywhere else in the game, so the announcer mentions the pad before every round.

## The rounds
| Round | Opponent | How he fights | Song |
|---|---|---|---|
| 1 | A contestant | Punches and kicks | 50 |
| 2 | A ninja without a name | Keeps away and throws stars | 50 |
| 3 | Piccolo, as Ma Junior | Like Nappa and Ginyu, and fires two energy blasts in a row | 51 |

Everyone waits until Goku comes near. Enemy types 86 and 78 are the retail ones with other numbers. Type 90 copies the retail cyborg and has a plan from tools/moves.py.

## Stronger rivals
A champion chooses before each tournament. After the first or second round he can also ask to start over and choose again. Each of these three keeps the behavior that Buu's Fury gave him.

| Round | Opponent | How he fights | Song |
|---|---|---|---|
| 1 | Pikkon, on a day off from the Other World | Fast. Runs up for a few blows, backs off and fires small shots | 44 |
| 2 | Broly | Jumps out of sight. His shadow follows Goku, and he comes down on it. Step aside, then strike | 45 |
| 3 | Janemba | Falls to pieces and puts himself together again next to Goku | 23 |

Whoever beats all three gets 8 stat points and three Senzu Beans, once. Enemy types 91, 10 and 122 are the retail ones with other numbers.

## Maps and flags
- Maps (7, 1) to (7, 6): the landing place, the grounds, the courtyard, the infirmary, the waiting room and the arena. Their retail people and scenes are gone. Three doors are new, because the retail ones lie where nobody can walk or set Goku down inside a wall. The arena has no way out until the round is over.
- Flags 308 to 313 are the talks and wins of the three rounds, and are lowered when a tournament ends. 314 is the news and 315 the first title. 316 is up while the stronger rivals are chosen, and 317 is the title won against them.

## Choices made for the owner to review
- The whole tournament is this build's own addition, and so are all six opponents and the prizes.
- Broly and Janemba come from films set in later years, so their rounds are a "what if". Goku doesn't know Broly, and nobody mentions the fights elsewhere.
- Krillin, Yamcha and Tien have no fighting art in Buu's Fury, so none of them fights.
- Hercule, Videl and the others of the retail tournament stay away, because the story is years too early for them.
- The map of the Earth has no mark for it, but the small map in the air does, once Goku has won.

## Evidence
VERIFIED in tools/check_tournament.py, from a save made after the ending of an earlier build and straight on from the ending of this one: the news, the journal, the way in and out, the food, a loss and the way back from the save pad, all three rounds, the prize, the lowered flags and the flight home. In both, the scripted player, who only punches, won 8 of 8 against the contestant, 8 of 8 against the ninja and 7 of 8 against Piccolo. With 800 health and strength 19 Piccolo lost every time.
VERIFIED there too: the choice of rivals, a loss to Pikkon, starting over, the three stronger rounds and their prize. The scripted player won 8 of 8 against Pikkon, 5 of 8 against Broly and 6 of 8 against Janemba, and in longer tries 16 of 16 against Broly and 13 of 16 against Janemba. He steps out from under Broly's shadow. When he didn't, he lost to him every time, with 900 health and strength 20.
VERIFIED in one-off runs: a second tournament of each kind, won to the end, pays nothing.
UNVERIFIED how the fights feel to someone who uses the Super Saiyan.
