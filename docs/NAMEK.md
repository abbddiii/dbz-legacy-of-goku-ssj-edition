# Namek chapter
The chapter after SAIYANS.md, from Goku's trip to the fight with Frieza. It follows The Legacy of Goku and is built in tools/namek.py. The original's beats come from the text in the owner's ZIP.

## Plan
| Part | Original maps | What happens | State |
|---|---|---|---|
| 1. The trip and the ruined village | 24 to 28 | Dr. Brief's ship, King Kai's news, the elder's plea and the way to the temple. | Built |
| 2. The temple | 29 | Three artifacts go back on their pedestals. | Built |
| 3. The Ginyu Squad | 30 | Recoome, Burter, Jeice and Ginyu, with Krillin, Gohan and Vegeta. | Planned, in tools/ginyu.py |
| 4. Frieza's ship | 31 to 39 | Saiyan armor, the healing chamber and the news of Vegeta. | Planned |
| 5. Frieza | 40, 41 | All of Frieza's forms, and the Super Saiyan. | Planned, in tools/frieza.py |

## Scenes
| # | Place | What happens | Goku can move on when |
|---|---|---|---|
| 1 | Capsule Corporation's lab | Dr. Brief tells Goku that Bulma, Krillin and Gohan left for Namek. | He asks to take off |
| 2 | The ship | King Kai trains Goku's friends, and warns of Frieza. | The talk ends |
| 3 | Landing and ruined village | Frieza's soldiers patrol among the houses. A save pad is next to the ship's landing place. | Any time |
| 4 | Three houses | The elder asks Goku to put three artifacts back. Two children hide in the others. | Any time |
| 5 | Outside the temple | More soldiers, and a second save pad. | Any time |
| 6 | The temple | A maze of rooms joined by warp pads, with 21 looters. Three of them carry the red, green and blue artifacts. | All three are on their pedestals around the throne |
| 7 | The north hall | The temple shakes, and Goku stands in the hall that leads north. | Part 3 |

## Maps and flags
| Place | Map group and number |
|---|---|
| Lab and ship | (4, 31) and (4, 25), native, with their exits closed |
| Landing, number 24 in the original | (21, 2) |
| Elder's house, roofless house and broken house, 25 to 27 | (21, 3), (21, 5) and (21, 7) |
| Outside the temple, 28 | (21, 8) |
| The temple, 29 | (21, 9) |

Namek takes the place of the maps inside a monster, which this story does not use. Rows with moving parts, such as (21, 1), (21, 4) and (21, 6), show those parts on the new map, so they are left out. The later parts have (21, 10), (21, 12), (21, 13), (21, 15) to (21, 19), (21, 21), (21, 23) and (21, 25).
Story flags 400 to 410 and 419 are used, named in tools/namek.py. 419 goes up when the temple opens its north hall. Flags 230 to 250 remember each beaten looter, because every warp pad loads the map again. Set aside for the next parts: the Ginyu Squad has 251 to 260, Frieza's ship 430 to 444, and Frieza 261 to 299.
Enemy types 92 to 94 are the three looks of Frieza's soldiers. They fight like the retail cyborg.

## Choices made for the owner to review
- Namek uses the original's own maps, because Buu's Fury has no Namek. Grass and sky use the closest colors in its palette.
- The original opens with Goku in the hospital. Dr. Brief mentions it instead.
- The original has no save pads. One from Buu's Fury is drawn beside the landing place.
- Frieza's soldiers stand where the original has them. They are weak for their level, because they follow Goku across the whole map and shoot.
- The temple and its warp pads are the original's. Its map has more different tiles than fit, so the rarest ones look like their most similar neighbors.
- Soldiers looting the temple carry the artifacts, and they stay beaten.
- The artifacts are new drawings, round jewels in a gold ring.
- The elder dies in his sleep once the artifacts are back, as in the original.
- The eight wall tablets in the temple keep the original's sayings in new words.
- The gardener asks about saplings, as in the original. That side quest is not built.
- Dialogue is written fresh.

## Evidence
VERIFIED tools/check_namek.py in headless mGBA 0.9.3 on Linux. A scripted player starts a new game and plays all chapters by the controls alone, to the end of the temple. Goku leaves Earth at 180 health, reaches the temple in 4 of 4 walks past the soldiers with 104 to 135 left, and ends the temple with 109 of 193. In each walk he takes the soldiers on at a different distance, because they stand still until he comes near. Captures are local/namek-*.png.
VERIFIED in one-off checks: all three houses both ways, the way between the landing and the temple both ways, and the save pad, which fills Goku's health.
VERIFIED by tracing the temple's walls and its 34 warp pads: every looter, tablet and pedestal can be reached, and every room a pad leads to has a way back out.
UNVERIFIED two strips at the top corners outside the temple, which Goku can't reach on foot, the soldiers' energy attacks up close, and how much a player enjoys the walk.
