"""Goku wakes up in a hospital between the fight with Vegeta and the flight to Namek.

The room is the infirmary of Buu's Fury's tournament, which tournament.py opens for the fighters.
"""
from atlas import INFIRMARY, LAB
from cast import NURSE
from flags import MET_BRIEF, VEGETA_GONE
from namek import ARRIVAL
from places import NAME_FIELD, Place, name_place
from script import (DOWN, FANFARE, LEFT, PLAYER, RIGHT, both, face, flag, heal, lie_down,
                    play_sound, say, stand_up, travel, unset, wait, walk)
from steps import goku

LIGHTHOUSE = 9, 9  # Its name is free, because nobody goes there.
BESIDE_BED, BED, NURSE_SPOT = (236, 104), (204, 84), (268, 104)


def add_hospital(image, text):
    """Comes after the tournament, which clears the room."""
    room = Place(image, text, INFIRMARY)
    here = both(flag(VEGETA_GONE), unset(MET_BRIEF))
    room.person(NURSE, NURSE_SPOT, when=here)
    room.scene([
        # The beds are solid, so nobody can arrive on one.
        walk(PLAYER, *BED, 2000) + lie_down(), wait(90),
        say(NURSE, 'You are awake! You slept for nine whole days.'),
        goku("Nine DAYS? That's... twenty-seven meals!"),
        say(NURSE, 'Do not move! You broke almost every bone you have. No walking, no lifting, and '
                   'no fighting until spring!'),
        say(NURSE, 'Oh, and a round man with a sword left this bag of beans. He said they are '
                   'from a cat.'),
        goku('Senzu Beans! Thank you, Korin!'),
        play_sound(FANFARE) + heal() + stand_up() + wait(20),
        walk(PLAYER, *BESIDE_BED, 200) + face(PLAYER, RIGHT) + wait(20),
        goku('All better! What do I owe you?'),
        say(NURSE, 'But... That is not how bones work!'),
        face(PLAYER, DOWN),
        goku("Gohan and the others must be on their way to Namek. I'll ask Bulma's dad for a "
             'ship!'),
        travel(LAB, *ARRIVAL)], here)
    room.copy(NAME_FIELD, LIGHTHOUSE)
    name_place(image, INFIRMARY, 'Infirmary')
    room.save()
