"""Places on Namek that only flying reaches: two Senzu Beans and two herbs.

The story needs none of it. docs/NAMEK.md says why Goku can fly on some maps and not on others.
"""
from atlas import (EMPTY_HOUSE, ISLANDS, NAMEK_LANDING, ORIGINALS, SHIP_CRATER, TEMPLE_GATE,
                   VALLEY)
from cast import HERB, SENZU_BAG, SMALL_HERB
from flags import (ATE_ISLAND_HERB, FOUND_BEANS, LEARNED_TO_FLY, MET_ELDER, PICKED_NAMEK_HERB,
                   REGROUPED, SAW_SHIP, SQUAD_DONE)
from flying import Sky
from frieza import FRIEZA_IN_SIGHT
from lessons import flying_lesson
from log1 import read_map
from maps import open_air
from places import Place
from script import (FANFARE, HERBS, SENZU_BEAN, both, flag, give_item, heal, play_sound,
                    raise_flag, unset, vanish)
from ship import CROSSINGS, WAYS_BACK
from steps import goku

# The original has Senzu Beans at the same spots, and herbs at the others.
BEAN_SPOTS = {TEMPLE_GATE: (920, 64), VALLEY: (232, 280)}
HERB_SPOTS = {TEMPLE_GATE: (456, 56)}  # herbs.py has one more on the islands.
BIG_HERB = 840, 520  # On an island without a bridge.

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
    islands.save()


def fill_house(house):
    house.desk([goku("Nobody is home. I hope they got away before Frieza's soldiers came.")],
               (24, 80, 220, 144))
    house.save()
