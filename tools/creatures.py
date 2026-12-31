"""Namek's wild animals, and the two artifacts of the temple that lie near them.

They stand where the original has them. Only a flying Goku gets to the artifacts. The third one is
inside the temple, see namek.py.
"""
from atlas import ISLANDS, NAMEK_LANDING, TEMPLE_GATE, VALLEY
from cast import ARTIFACTS, DINOSAUR, PTERODACTYL
from enemies import BANDITS, DINOSAUR_TYPE, PTERODACTYL_TYPE
from flags import FOUND_ARTIFACTS, SQUAD_DONE
from places import ALWAYS, Place, once, tune, until
from script import FANFARE, play_sound, raise_flag, vanish
from steps import goku

ANIMALS = {
    NAMEK_LANDING: ([(896, 280), (560, 48), (304, 160), (600, 456), (496, 128), (56, 312)],
                    [(640, 200), (264, 72), (872, 160)]),
    TEMPLE_GATE: ([(40, 48), (552, 176), (840, 472)], [(448, 48), (904, 96)]),
    VALLEY: ([], [(344, 328), (248, 216), (216, 448), (400, 552)]),
    ISLANDS: ([(320, 352), (96, 72), (632, 504), (472, 232), (832, 536)], [])}
# Red on the ridge, right of the pterodactyl at its west end, and green behind the dinosaur on the
# plateau in the north-east. Goku's words for each.
OUTSIDE = (((176, 56), 'The red artifact! Somebody dropped it and ran.'),
           ((880, 64), 'The green artifact! That big fellow was sleeping on it.'))


def add_creatures(image, text):
    tune(image, PTERODACTYL_TYPE, like=BANDITS, level=8, hp=40, experience=100, strength=9,
         endurance=7)
    tune(image, DINOSAUR_TYPE, like=BANDITS, level=10, hp=160, experience=400, strength=14,
         endurance=9)
    for key, (pterodactyls, dinosaurs) in ANIMALS.items():
        place = Place(image, text, key)
        # The Ginyu Squad fights in the valley without them.
        when = once(SQUAD_DONE) if key == VALLEY else ALWAYS
        for spot in pterodactyls:
            place.enemy(PTERODACTYL_TYPE, PTERODACTYL, spot, when)
        for spot in dinosaurs:
            place.enemy(DINOSAUR_TYPE, DINOSAUR, spot, when)
        if key == TEMPLE_GATE:
            for artifact, found, (spot, words) in zip(ARTIFACTS, FOUND_ARTIFACTS, OUTSIDE):
                place.person(artifact, spot, when=until(found), steps=[
                    play_sound(FANFARE), goku(f'{words} It belongs on its pedestal.'),
                    raise_flag(found) + vanish(artifact)])
        place.save()
