"""The Old Wise Man in his tree stump, who opens the way to Raditz as in the original.

He sends Goku to quiet the forest first. That takes the same four good deeds as there: a boy's
boat, Sue's way home, Cory's flowers for her, and the old man's cat Neko.
"""
from atlas import ORIGINALS, STUMP, WISE_MANS_HOUSE, WOODS
from cast import NEKO, WISE_MAN
from flags import (ASKED_FOR_NEKO, FOREST_QUIET, FOUND_NEKO, FOUND_RADITZ, GAVE_FLOWERS,
                   MET_WISE_MAN, RETURNED_BOAT, RETURNED_NEKO, SUE_HOME, TAUGHT_FLARE)
from lessons import key
from log1 import crop, read_map
from maps import door, replace_map
from places import ON_ARRIVAL, Place, name_place, once, open_place
from script import (DOWN, FANFARE, HERBS, LEFT, PLAYER, RIGHT, SOLAR_FLARE, UP, Say, When, both,
                    either, flag, give_item, learn_skill, play_sound, raise_flag, reload,
                    say, travel, unset, wait, walk)
from steps import goku, reward, until_home

GLADE, LAST_CLEARING = WOODS[4:]
# The corner of the original's forest village with the stump, in tiles: left, top, right, bottom.
CORNER = 119, 0, 150, 50
FROM_GLADE, OUTSIDE, INSIDE = (20, 368), (160, 112), (80, 128)
BACK_IN_GLADE, FROM_HOUSE = (192, 116), (24, 292)
FRONT_DOOR, WAY_OUT = (152, 72, 176, 104), (49, 145, 119, 167)
# In the original, walls around the skull go away once the forest is quiet.
SKULL, UNDER_SKULL = (176, 16, 224, 40), (136, 84)
OPENED = (136, 40, 176, 64), (176, 16, 224, 64)

QUIETED = both(*map(flag, (RETURNED_NEKO, SUE_HOME, GAVE_FLOWERS, RETURNED_BOAT)))
# Older saves can be past him already.
WAY_OPEN = either(flag(FOREST_QUIET), flag(FOUND_RADITZ))
WAY_CLOSED = both(unset(FOREST_QUIET), unset(FOUND_RADITZ))


def add_wise_man(image, text, alge):
    """His house stands between the last two clearings, so the way to Raditz goes through it."""
    Place(image, text, GLADE).reroute(LAST_CLEARING, STUMP, FROM_GLADE)
    Place(image, text, LAST_CLEARING).reroute(GLADE, WISE_MANS_HOUSE, UNDER_SKULL)

    outside = open_place(image, text, STUMP)
    corner = crop(read_map(alge, ORIGINALS[STUMP]), *CORNER)
    width, height = 8*corner.width, 8*corner.height
    edges = ((0, 336, 9, height), LEFT), ((width - 24, 336, width, height), RIGHT), (
        (0, height - 16, width, height), DOWN)
    replace_map(image, outside, corner, [
        door(FRONT_DOOR, UP, WISE_MANS_HOUSE, INSIDE),
        *(door(edge, facing, GLADE, BACK_IN_GLADE) for edge, facing in edges)])
    outside.save()

    name_place(image, WISE_MANS_HOUSE, "Old Wise Man's House")
    house = open_place(image, text, WISE_MANS_HOUSE)
    room = read_map(alge, ORIGINALS[WISE_MANS_HOUSE])
    for left, top, right, bottom in OPENED:
        for y in range(top//8, bottom//8):
            for x in range(left//8, right//8):
                room.walk[y*room.width + x] = True
    replace_map(image, house, room, [door(WAY_OUT, DOWN, STUMP, OUTSIDE)])
    house.region([travel(LAST_CLEARING, *FROM_HOUSE)], WAY_OPEN, ON_ARRIVAL, SKULL)
    house.region([
        say(WISE_MAN, 'Not that way, boy. Not yet. The forest is still restless.'),
        walk(PLAYER, *UNDER_SKULL)], WAY_CLOSED, ON_ARRIVAL, SKULL)
    house.person(WISE_MAN, (152, 120), CONVERSATION)
    house.person(NEKO, (40, 116), when=once(RETURNED_NEKO), steps=[say(NEKO, 'Meow!')])
    house.save()


# Later steps come first, so that none runs right after the one that unlocks it.
CONVERSATION = [
    When(flag(FOREST_QUIET),
         *until_home(
             [say(WISE_MAN, 'Your enemy is past the skull, Goku. Find your son.')],
             [say(WISE_MAN, 'You found your son, I hear. Neko never doubted it.')])),
    When(unset(MET_WISE_MAN),
         goku('NORTH STAR!'),
         say(WISE_MAN, 'No need to shout, boy. The door was open. What troubles you?'),
         *until_home(
             [goku("I'm looking for my son. My own brother took him, and he is very dangerous."),
              say(WISE_MAN, 'I can help you. But you are not ready to go on.'),
              goku('Not ready? What do I have to do?')],
             [goku('Nothing! I just never saw a house in a tree before.'),
              say(WISE_MAN, 'Ha! Then you have time to do an old man a favor.')]),
         say(WISE_MAN, 'Something disturbs this forest. I hear it in every tree. Make it quiet '
                       'again, and you shall be ready.'),
         raise_flag(MET_WISE_MAN)),
    When(both(flag(FOUND_NEKO), unset(RETURNED_NEKO)),
         say(WISE_MAN, 'Neko! There you are, you little rascal!'),
         say(NEKO, 'Purrr...'),
         say(WISE_MAN, 'You stopped to help a cat while others need you, too. Let me show you how '
                       'to use that strength.'),
         raise_flag(RETURNED_NEKO), *reward(2),
         say(WISE_MAN, 'Take these herbs along. The road gets rough from here.'),
         give_item(HERBS) + wait(60) + give_item(HERBS)),
    # What is left to do. All of it is north of the third clearing, except the cat.
    When(unset(FOUND_NEKO),
         say(WISE_MAN, 'My little black cat, Neko, wandered off to the ledges by the river, two '
                       'clearings back.'),
         raise_flag(ASKED_FOR_NEKO)),
    When(unset(SUE_HOME),
         say(WISE_MAN, 'In the village north of there, a father worries about his little girl.')),
    When(both(flag(SUE_HOME), unset(GAVE_FLOWERS)),
         say(WISE_MAN, 'In the village, Cory sighs all day over a girl. He needs flowers.')),
    When(unset(RETURNED_BOAT),
         say(WISE_MAN, 'And past the village, a boy cries by the pond. He lost his boat.')),
    When(both(QUIETED, unset(FOREST_QUIET)),
         say(WISE_MAN, 'Listen... The forest is at peace. It thanks you, and so do I.'),
         *until_home(
             [goku('Then you can help me find Gohan?'),
              say(WISE_MAN, 'I know who you are, Goku. Behind me is a skull. Climb up to it, and '
                            'it will lead you to your enemy.')],
             [goku('It does sound happy!'),
              say(WISE_MAN, 'The skull behind me is the short way through the woods. It is open '
                            'to you now.')]),
         When(unset(TAUGHT_FLARE),
              say(WISE_MAN, 'One more thing! Fingers wide, eyes shut, and... SOLAR FLARE!'),
              learn_skill(SOLAR_FLARE) + raise_flag(TAUGHT_FLARE) + play_sound(FANFARE),
              Say(0, f'Goku learned the Solar Flare! {key("L")} chooses it and {key("B")} uses '
                     'it. It blinds every enemy in sight.')),
         raise_flag(FOREST_QUIET) + reload(WISE_MANS_HOUSE))]
