"""Places on Namek that only flying reaches: a lost boy, two Senzu Beans and two herbs.

The story needs none of it. docs/NAMEK.md says why Goku can fly on some maps and not on others.
"""
from atlas import (EMPTY_HOUSE, ISLANDS, NAMEK_LANDING, ORIGINALS, SHIP_CRATER, TEMPLE_GATE,
                   VALLEY)
from cast import HERB, NAMEKIAN, SENZU_BAG, SMALL_HERB, YOUNG_NAMEKIAN
from flags import (ATE_ISLAND_HERB, FOUND_BEANS, FOUND_NAMEK_BOY, LEARNED_TO_FLY, MET_ELDER,
                   MISSED_NAMEK_BOY, NAMEK_BOY_HOME, PICKED_NAMEK_HERB, REGROUPED, SAW_SHIP,
                   SQUAD_DONE)
from flying import Sky
from frieza import FRIEZA_IN_SIGHT
from lessons import flying_lesson
from log1 import read_map
from maps import open_air
from places import Place, once
from script import (FANFARE, HERBS, LEFT, PLAYER, RIGHT, SENZU_BEAN, both, face, flag, give_item,
                    heal, play_sound, raise_flag, reload, say, travel, unset, vanish, wait)
from ship import CROSSINGS, WAYS_BACK
from steps import goku, reward

# The original has Senzu Beans at the same spots, and herbs at the others.
BEAN_SPOTS = {TEMPLE_GATE: (920, 64), VALLEY: (232, 280)}
HERB_SPOTS = {TEMPLE_GATE: (456, 56)}  # herbs.py has one more on the islands.
BIG_HERB, BOY_SPOT = (840, 520), (112, 40)  # On two islands without a bridge.

LESSONS = {TEMPLE_GATE: "There's a ridge above those cliffs. Good thing I can fly!",
           VALLEY: 'It got quiet. I could fly up and look around!',
           ISLANDS: 'So much water! Good thing I can fly!'}


def around(area, shore=24):
    left, top, right, bottom = area
    return left - shore, top - shore, right + shore, bottom + shore


# The flag that lets Goku fly over a map, and where he can't, as a scene would stop him in the air.
# Once he has done a map's story on foot, all of it is open. Before that he can't fly past every
# soldier, so on the islands not from the middle to the east. The first sky that fits counts.
SKIES = [
    (NAMEK_LANDING, MET_ELDER, []),
    (TEMPLE_GATE, LEARNED_TO_FLY, []),
    (VALLEY, SQUAD_DONE, [around((0, 0, 208, 136))]),  # The way on to the islands.
    (ISLANDS, SAW_SHIP, []),
    (ISLANDS, LEARNED_TO_FLY, [around(shore) for shore, _ in CROSSINGS + WAYS_BACK] + [
        (560, 110, 672, 376), (640, 0, 672, 110), (672, 336, 776, 376), (728, 376, 776, 640)]),
    (SHIP_CRATER, REGROUPED, [around(FRIEZA_IN_SIGHT)])]


def when_calm(key, when):
    """Nobody flies in the valley while the Ginyu Squad fights there."""
    return both(flag(SQUAD_DONE), when) if key == VALLEY else when


def namek_skies(image, text, alge):
    return [Sky(key, opens, open_air(
                image, Place(image, text, key), read_map(alge, ORIGINALS[key]).air, closed))
            for key, opens, closed in SKIES]


def add_heights(image, text):
    for flags, spots, what, item in ((FOUND_BEANS, BEAN_SPOTS, SENZU_BAG, SENZU_BEAN),
                                     ((PICKED_NAMEK_HERB,), HERB_SPOTS, SMALL_HERB, HERBS)):
        for taken, (key, spot) in zip(flags, spots.items()):
            place = Place(image, text, key)
            place.person(what, spot, when=when_calm(key, unset(taken)), steps=[
                raise_flag(taken) + give_item(item) + vanish(what)])
            place.save()
    for key, words in LESSONS.items():
        place = Place(image, text, key)
        place.scene(flying_lesson(words), when_calm(key, unset(LEARNED_TO_FLY)))
        place.save()
    fill_islands(Place(image, text, ISLANDS))
    fill_house(Place(image, text, EMPTY_HOUSE))


def fill_islands(islands):
    islands.person(HERB, BIG_HERB, when=unset(ATE_ISLAND_HERB), steps=[
        play_sound(FANFARE), goku('A big healing herb! It pays to look around.'),
        heal(), raise_flag(ATE_ISLAND_HERB) + vanish(HERB)])
    islands.person(YOUNG_NAMEKIAN, BOY_SPOT, when=unset(FOUND_NAMEK_BOY), steps=[
        say(YOUNG_NAMEKIAN, 'Do not hurt me! ...You wear no armor. Are you not one of them?'),
        goku("Nope, I'm Goku. How did you get all the way out here?"),
        say(YOUNG_NAMEKIAN, 'They broke into our house, by the shore in the south-west. I flew '
                            'until I fell down. Now I am too tired to fly home.'),
        goku('Then climb on my back. Hold on tight!'),
        raise_flag(FOUND_NAMEK_BOY), travel(EMPTY_HOUSE, 176, 120)])
    islands.save()


def fill_house(house):
    house.desk([
        goku("Nobody is home. There's a small bed, and somebody left through the window. Did they "
             'fly out over the sea?'), raise_flag(MISSED_NAMEK_BOY)],
        (24, 80, 220, 144), unset(FOUND_NAMEK_BOY))
    house.person(YOUNG_NAMEKIAN, (136, 116), when=once(FOUND_NAMEK_BOY), steps=[
        say(YOUNG_NAMEKIAN, 'One day I will fly as far as you, and I will not fall down.')])
    house.person(NAMEKIAN, (104, 116), when=once(FOUND_NAMEK_BOY), steps=[
        say(NAMEKIAN, 'We stay under the floor until Frieza is gone. Be careful out there.')])
    house.scene([
        face(PLAYER, LEFT) + face(YOUNG_NAMEKIAN, LEFT) + face(NAMEKIAN, RIGHT) + wait(30),
        say(YOUNG_NAMEKIAN, 'Brother! You can come out! I am home!'),
        say(NAMEKIAN, 'You are alive! I sat under this floor and thought I was the last one.'),
        goku("He was on an island in the far north-west. He's a great flier!"),
        say(NAMEKIAN, 'Then we are both in your debt. Take what strength I can give you.'),
        raise_flag(MISSED_NAMEK_BOY) + raise_flag(NAMEK_BOY_HOME), *reward(2), reload(EMPTY_HOUSE)],
        both(flag(FOUND_NAMEK_BOY), unset(NAMEK_BOY_HOME)))
    house.save()
