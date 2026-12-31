# Other World chapter
The chapter after RADITZ.md, from King Yemma's office to Kami's Lookout. It follows The Legacy of Goku and is built in tools/otherworld.py. The original's beats come from the text in the owner's ZIP. The Saiyan fight is the next chapter.

## Scenes
| # | Place | What happens | Goku can move on when |
|---|---|---|---|
| 1 | Snake Way | A long walk. The road repeats once, then Goku mistakes something for a noodle and falls. | He falls |
| 2 | HFIL, landing | Mez, an ogre, says his friend Goz knows a way up, but has no time for losers. The assistant has lost three spirits. Goku leads them back one by one, see SIDEQUESTS.md. In return the assistant will lift the barrier around King Yemma's fruit, if Goku keeps Goz busy. | The spirits are back |
| 3 | HFIL, wilds | Goku challenges Goz to a race. Goz runs off twice and gives up beside the water. | He has caught Goz |
| 4 | HFIL, orchard | The barrier is gone, and Goku picks the fruit. Goz wants it back, so Goku trades it for the way to King Kai. | He has picked the fruit |
| 5 | King Kai's planet | Catch Bubbles, then bop Gregory. Each runs off twice. | Both are caught |
| 6 | King Kai's planet | Goku learns the Kamehameha, the Kaio-ken and the Spirit Bomb, and gets faster and 10 stat points and news of the wish that revives him. Then the original's film of Shenron plays, which any button skips. | The talk ends |
| 7 | Kami's Lookout | The halo is gone. Kami sends him to his friends. | Start of the next chapter |

King Yemma asks whether Goku will make trouble like his brother, and Goku takes the red lake by the bone fence for juice. Both jokes are the original's, in our own words.
A path from the landing leads up through three clearings with zombies and angry spirits, for players who want to grow stronger.
Eleven herbs and a Senzu Bean lie in HFIL and one herb in King Kai's house, as many as in the original. Its HFIL is another map, so the places there are this build's.
Below the orchard is a grove with a save pad, where Raditz waits for a rematch. Beating him alone gives 5 stat points. Goku can leave HFIL without meeting him. Goz mentions him after the race.

## Maps and flags
Princess Snake, Korin and Mr. Popo are optional, see SIDEQUESTS.md.

All maps are native, without their retail people and scenes. Save pads stay, at the landing and the Lookout among others.
| Place | Map group and number |
|---|---|
| Snake Way | (1, 2), then (1, 1) |
| HFIL landing and wilds | (18, 1), (18, 2), (18, 3), (18, 5), (18, 6) |
| HFIL orchard and grove | (18, 9), (18, 11) |
| HFIL side path | (18, 12) to (18, 14) |
| King Kai's planet, number 13 in the original | (1, 14) |
| Inside his house, number 14 in the original | (1, 15) |
| Kami's Lookout | (6, 1) |

Goku can't cross the ledges and walls on (18, 4), (18, 7) and (18, 8), so the exits go around those maps. They also go around the maze on (18, 10), whose spikes and boulders only open in the retail story.
tools/flags.py names the save flags that mark each step. The chapter ends once Goku lands in the wastelands.

## Choices made for the owner to review
- King Kai's planet is the original's map, with its road, car and house. Buu's Fury has none. Colors are the closest ones in Buu's Fury's palette. Walking off one side comes back on the other.
- The rematch with Raditz plays the song of their first fight, and Princess Snake one of her own. MUSIC.md lists all songs. Loading the map after the fight brings back its own song.
- King Kai's house is the original's room. Lunch on the table fills Goku's health and energy, as often as he likes. The original's garage has no room, so Goku only looks inside. He also remarks on the car, as in the original.
- King Kai teaches the Kamehameha, as in the original. Until then Goku has the Energy Blast. A save from an older build, where he had both from the start, keeps them. The 10 stat points come on top and are not in the original.
- The Kaio-ken is new, and the owner decided to keep it. No text of the original names it. It works like Buu's Fury's Super Saiyan in red, made in tools/kaioken.py. Holding B gathers power, and it costs no energy. A full bar takes 1.3 seconds and not 2.9 as in Buu's Fury, for the Super Saiyan too, because the bosses here come at Goku at once. It wears off by itself, or when B is pressed again, and then Goku needs 15 seconds of rest, as in Buu's Fury. It takes the place of Super Saiyan 3, with that skill's icon. After the ending Goku has the Super Saiyan as well, and L switches between them. The Kaio-ken can't be used in the last fight, where he already is a Super Saiyan.
- The Spirit Bomb is an extra that the original does not have. It takes the place of Vegeta's Big Bang, which nobody here can use, with that skill's icon, and is made in tools/spirit_bomb.py. Goku raises his hands and a ball grows above him while B is held. When B is let go it comes down in front of him, rolls away slowly and explodes on the first enemy it meets. It starts at 30 energy and takes in more as it grows, so a full one costs everything he has at that point. It is a last resort: strong when it hits, but a blow while it grows ends it and the energy is lost.
- A save made after King Kai's training in an earlier build gets the Kaio-ken and the Spirit Bomb at the next save pad Goku uses, without a word about them.
- Two enemy types, both tuned for the level 4 Goku who beat Raditz. The zombie (66) is Buu's Fury's. The angry spirit (57), a white cloud, is the only enemy on the original's HFIL map, where there are fourteen. It moves like the bandits, comes close and strikes, and is a little weaker than a zombie. The ledge and the shore have one of each. The first side path has one spirit, the second one of each, and the third a zombie and two spirits. Three zombies on the shore killed Goku in three of four test runs. On the last side path one stood so close to the way in that it could knock Goku back out, so it was moved up. The retail ghost was tried and hit from too far away.
- The rematch is new, and the owner decided to keep it as a side mission. The original has no Raditz in HFIL. He fights exactly as he did on Earth.
- The fruit's story follows the original: the assistant, the lost spirits, the barrier, the race as a distraction and the trade. There Goz stands at the fitness center and Mez at the tree. Here Goz does both parts, and the race goes toward the orchard, so that Goku doesn't have to walk back. How the original draws the barrier was not found out, so the net of light is new.
- The barrier goes as soon as Goz is out of breath. In a save from before the barrier, where Goku has won the race without helping the assistant, it is gone too.
- The fruit has no picture. It hangs in the big tree.
- Dialogue is written fresh.

## Evidence
VERIFIED the fruit in tools/check_otherworld.py. Before the spirits are back, Goz won't race, nobody waits further on and the barrier stops Goku. Afterwards it is gone, and the trade leads to King Kai. One-off checks: Goku can't get to the trunk from any side while the barrier is up, and with the race already won and the spirits still lost, as in an older save, he gets the fruit and goes on to King Kai. The scripted player needs the save pad at the landing once the spirits are back. Without that rest it fell on the shore.
VERIFIED tools/check_otherworld.py in headless mGBA 0.9.3 on Linux, and with the Windows core. A scripted player starts a new game, beats Raditz, and carries the health, stats and experience earned there through every scene above. Apart from one change of health before lunch, it uses the controls alone. Goku arrives with 128 of 128 health, leaves the ledge with 120 of 136 and the shore with 113. He rests on the save pad in the grove, which lies on the way to Raditz, and then beats him alone in four of four fights that each begin differently. Without that rest it depends on how hurt he arrives: from 34 health he won 3 of 48, from 73 health 36 of 48. Lunch in King Kai's house fills his health, which the check first sets to 20 in memory. The stat points arrive and the halo goes. Captures are local/otherworld-*.png.
VERIFIED that King Kai teaches the Kamehameha, the Kaio-ken and the Spirit Bomb, also in tools/check_otherworld.py. One-off check: a Goku who already had the Kamehameha still has it once after the lesson.
VERIFIED the Kaio-ken, also in tools/check_otherworld.py: Goku has the skill after the training, turns red, turns back when it runs out and can walk on. One-off checks: B ends it early, the Kamehameha and the status screen work meanwhile, losing while red ends the game as usual, and a save made while red loads red and then wears off. A battery save made with the build of commit 8ef34a5, before the Kaio-ken, loads and learns it once at a save pad, and tools/check_saiyans.py checks the same with a save changed in memory. A blow takes 1.85 times as much from Nappa with it.
VERIFIED what it does for a scripted player, in one-off tries that each began differently. It gathered nothing, a little from a distance, or a full bar at the start of the fight. Fights in which the change came through were shorter: 12 seconds instead of 16 against Nappa, 15 to 17 instead of 19 against Vegeta and 15 instead of 22 against the Great Ape for the full bar. One hit while gathering ends it, so the wins stay about the same.

| Boss | Tries | Won without | A little | A full bar |
|---|---|---|---|---|
| Nappa | 48 | 43 | 44 | 47 |
| Vegeta | 48 | 36 | 39 | 40 |
| Great Ape | 48 | 46 | 44 | 46 |
| Recoome | 24 | 24 | 20 | 22 |
| Burter with Jeice | 24 | 24 | 22 | 24 |
| Ginyu | 24 | 24 | 23 | 23 |
| Frieza, each of the first three forms, before they were made harder | 24 | 24 | 24 | 24 |

VERIFIED in one-off checks: the side path both ways, every way back from the orchard to the landing, all four edges of King Kai's planet, the way out of King Kai's house from seven spots across the room, and that the fruit can't be taken before Goz is caught. A save made on the pads at the landing and at the Lookout loads back in the same place.
VERIFIED in one-off runs, 24 fights on each side path that each began differently: Goku won all 72 with the angry spirits there. With two of them on the first path he lost 3 of 24, so one stays. From the ledge and from the shore he won 12 of 12 each. The chapter was also played in a second run, straight on from the ending and the first chapter.
VERIFIED before the angry spirits came, in one-off runs with different timing, from the landing with that same Goku: four of four cleared the ledge and the shore and had 85 of 124 left, and four of four cleared the side path, where health fell as low as 68 before the last zombie brought level 5.
VERIFIED in one-off fights: a Goku who comes to Raditz with 43 of 124 health, without using the pad, wins five of eight.
VERIFIED the Spirit Bomb. tools/check_saiyans.py throws a full one at Vegeta from six different starts. It took more than 100 of his 400 health each time, and the check asks for that in at least half. A save pad teaches it once to a Goku from an older save. One-off checks, eight throws each, on an earlier build with the same attack: a full one took about 125 health from Vegeta and 145 of the Great Ape's 600, as much as a Kamehameha that hits for long, and a half-grown one about two thirds of that. Vegeta was hit every time and the ape four times in eight, and Recoome and Frieza's first and last form always struck Goku out of it or got out of its way. By eye, it grows without shrinking back in between, and rolls right in all four directions.
VERIFIED on Linux that attacks thrown off a map no longer freeze the game. The game removes a ball that leaves the screen, and a Spirit Bomb that Goku still held above the top edge was removed too. Now it stays until he throws it. tools/check_namek.py uses his attacks at all four edges of the village, and stops on a build without the fix. One-off checks did the same on nine more maps, two of them small rooms, with bosses shooting back on some.
UNVERIFIED how the Spirit Bomb feels to a player.
UNVERIFIED the planet's name on screen, how much a player enjoys the chases, and how its music seems to a listener.
