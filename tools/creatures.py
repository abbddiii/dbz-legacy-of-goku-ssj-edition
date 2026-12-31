"""The original's wild animals in the woods and on Namek, and the two artifacts that some guard.

In the woods they take the places of Buu's Fury's bandits. On Namek they stand where the original
has them. Only a flying Goku gets to the artifacts there. The third one is inside the temple, see
namek.py.
"""
from atlas import HOME, ISLANDS, NAMEK_LANDING, RIVER, TEMPLE_GATE, VALLEY, WOODS
from cast import (ARTIFACTS, CRAB, DINOSAUR, NAMEK_PTERODACTYL, PTERODACTYL, SMALL_DINOSAUR,
                  SQUIRREL, VIPER, WOLF)
from enemies import (BANDITS, CRAB_TYPE, DINOSAUR_TYPE, PTERODACTYL_TYPE, SQUIRREL_TYPE,
                     VIPER_TYPE, WOODS_DINOSAUR_TYPE, WOODS_PTERODACTYL_TYPE)
from flags import FOUND_ARTIFACTS, SAW_CRAB, SQUAD_DONE
from places import ALWAYS, Place, once, tune, until
from script import FANFARE, play_sound, raise_flag, vanish
from steps import goku

SNAKES, WOLVES, SQUIRRELS = (VIPER_TYPE, VIPER), (BANDITS, WOLF), (SQUIRREL_TYPE, SQUIRREL)
# They keep away from the exits, where their blows would throw Goku out of the clearing.
IN_THE_WOODS = {
    WOODS[0]: {SNAKES: [(272, 176), (296, 208)], (CRAB_TYPE, CRAB): [(400, 90)]},
    WOODS[1]: {SQUIRRELS: [(96, 200), (232, 96)], WOLVES: [(144, 224)]},
    WOODS[2]: {SNAKES: [(176, 256), (144, 136)], WOLVES: [(96, 264), (224, 144)]},
    WOODS[3]: {WOLVES: [(112, 56), (96, 72)], SNAKES: [(128, 56)]},
    WOODS[5]: {WOLVES: [(128, 104), (112, 408)],
               (WOODS_PTERODACTYL_TYPE, PTERODACTYL): [(144, 224)]},
    # Goku can leave these two alone.
    HOME: {(CRAB_TYPE, CRAB): [(440, 260)]},
    RIVER: {(WOODS_DINOSAUR_TYPE, DINOSAUR): [(240, 100)]}}
CRABS_SHORE = (424, 200, 480, 340)
ON_NAMEK = {
    NAMEK_LANDING: ([(896, 280), (560, 48), (304, 160), (600, 456), (496, 128), (56, 312)],
                    [(640, 200), (264, 72), (872, 160)]),
    TEMPLE_GATE: ([(40, 48), (552, 176), (840, 472)], [(448, 48), (904, 96)]),
    VALLEY: ([], [(344, 328), (248, 216), (216, 448), (400, 552)]),
    ISLANDS: ([(320, 352), (96, 72), (632, 504), (472, 232), (832, 536)], [])}
# Red on the ridge, right of the pterodactyl at its west end, and green behind the dinosaur on the
# plateau in the north-east. Goku's words for each.
OUTSIDE = (((176, 56), 'The red artifact! Somebody dropped it and ran.'),
           ((880, 64), 'The green artifact! That big fellow was sleeping on it.'))


def fill_woods(image, text):
    # At level 1 a blow from Goku takes 1 or 2. Fighting most of the woods should bring him to
    # level 3 or 4, where Raditz can be beaten but wins against a careless player.
    tune(image, VIPER_TYPE, like=BANDITS, hp=12, strength=6)
    tune(image, SQUIRREL_TYPE, like=BANDITS, hp=10, experience=20, strength=5)
    tune(image, CRAB_TYPE, like=BANDITS, level=2, hp=30, experience=45, strength=9, endurance=3)
    tune(image, WOODS_PTERODACTYL_TYPE, like=BANDITS, level=3, hp=28, experience=55, strength=10,
         endurance=2)
    tune(image, WOODS_DINOSAUR_TYPE, like=BANDITS, level=5, hp=130, experience=120, strength=12,
         endurance=5)
    for key, animals in IN_THE_WOODS.items():
        place = Place(image, text, key)
        place.remove_enemies()
        for (kind, who), spots in animals.items():
            for spot in spots:
                place.enemy(kind, who, spot)
        if key == HOME:
            place.scene([goku('Gohan has been feeding the crabs too much. That one is huge!'),
                         raise_flag(SAW_CRAB)], until(SAW_CRAB), area=CRABS_SHORE)
        place.save()


def fill_namek(image, text):
    tune(image, PTERODACTYL_TYPE, like=BANDITS, level=8, hp=40, experience=100, strength=9,
         endurance=7)
    tune(image, DINOSAUR_TYPE, like=BANDITS, level=10, hp=160, experience=400, strength=11,
         endurance=9)
    for key, (pterodactyls, dinosaurs) in ON_NAMEK.items():
        place = Place(image, text, key)
        # The Ginyu Squad fights in the valley without them.
        when = once(SQUAD_DONE) if key == VALLEY else ALWAYS
        for spot in pterodactyls:
            place.enemy(PTERODACTYL_TYPE, NAMEK_PTERODACTYL, spot, when)
        for spot in dinosaurs:
            place.enemy(DINOSAUR_TYPE, SMALL_DINOSAUR if key == NAMEK_LANDING else DINOSAUR, spot,
                        when)
        if key == TEMPLE_GATE:
            for artifact, found, (spot, words) in zip(ARTIFACTS, FOUND_ARTIFACTS, OUTSIDE):
                place.person(artifact, spot, when=until(found), steps=[
                    play_sound(FANFARE), goku(f'{words} It belongs on its pedestal.'),
                    raise_flag(found) + vanish(artifact)])
        place.save()


def add_creatures(image, text):
    fill_woods(image, text)
    fill_namek(image, text)
