"""The forest between the cliffs and the pond, and the old man who is stuck across the river.

It belongs to the forest village and is optional. docs/SIDEQUESTS.md lists its quest.
"""
from cast import GOKU, STEPPING_STONE, WISE_MAN
from places import ALWAYS, ON_ARRIVAL, once, open_place, until
from script import (FANFARE, UP, When, both, face, flag, play_sound, raise_flag, say, travel, unset,
                    vanish, walk)
from sidequests import reward

RIVER, FURTHER_EAST = (15, 9), (15, 10)
STONES = {354: ((15, 5), (256, 72)), 355: ((15, 6), (248, 88)), 356: ((15, 8), (96, 208))}
STONES_LAID, CROSSED = 357, 358
BRIDGE, BANK = (240, 186), (136, 208, 272, 280)


def add_river(image, text):
    for found, (key, spot) in STONES.items():
        clearing = open_place(image, text, key)
        clearing.person(STEPPING_STONE, spot, when=until(found), steps=[
            play_sound(FANFARE), say(GOKU, 'A big flat stone! This could be useful.'),
            raise_flag(found) + vanish(STEPPING_STONE)])
        clearing.save()

    river = open_place(image, text, RIVER)
    river.close_exits_to(FURTHER_EAST)
    river.region([
        say(GOKU, 'That only leads deeper into the forest. Gohan is the other way!'),
        travel(RIVER, 336, 320)], ALWAYS, ON_ARRIVAL, (360, 256, 385, 376))
    add_old_man(river)
    river.save()


def add_old_man(river):
    across, ashore = (240, 272), (184, 280)
    all_found = both(*map(flag, STONES))
    river.person(WISE_MAN, BRIDGE, when=until(CROSSED))
    river.desk([
        When(all_found,
             say(GOKU, 'Hey, mister! Stand back! I have some stones for you!'),
             raise_flag(STONES_LAID), travel(RIVER, 280, 288)),
        When(unset(STONES_LAID),
             say(WISE_MAN, 'You there, boy! The bridge broke behind me, and I hate water!'),
             say(GOKU, 'I can fly you over on my cloud!'),
             say(WISE_MAN, 'In the air? That is even worse! Something flat to step on would do. '
                           'Three big stones, I would say.'))], BANK, until(STONES_LAID))
    for y in 192, 208, 224:
        river.person(STEPPING_STONE, (240, y), when=once(STONES_LAID))
    river.scene([
        say(WISE_MAN, 'Well, look at that! Stones, just like a garden path!'),
        walk(WISE_MAN, *across), walk(WISE_MAN, *ashore), face(WISE_MAN, UP),
        say(WISE_MAN, 'Thank you, boy! My brother has a cat to keep him company. All I have is my '
                      'old training. Let me teach you some of it.'),
        raise_flag(CROSSED), *reward(1)], both(flag(STONES_LAID), unset(CROSSED)))
    river.person(WISE_MAN, ashore, when=once(CROSSED), steps=[
        say(WISE_MAN, 'I am staying on this side from now on!')])
