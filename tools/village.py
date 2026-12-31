"""The forest village of The Legacy of Goku, north of the woods on the way to Raditz.

It stands on Buu's Fury's own village and forest maps. Everything here is optional, and
docs/SIDEQUESTS.md lists its quests.
"""
from atlas import (CLEARING, CLIFFS, FOREST, FORK, HOLLOW, HUT, KAIS_PLANET, LAIR, NESTING_BANK,
                   POND, RIVER, STONE_CLEARINGS, VILLAGE)
from cast import APRON_MOTHER, BOAT, CORY, FLOWERS, GOKU, LOST_BOY, MOTHER, SUE, SUES_FATHER, WOLF
from enemies import BANDITS
from flags import (ASKED_FOR_BOAT, ASKED_FOR_FLOWERS, ASKED_FOR_SUE, FOUND_SUE, GAVE_FLOWERS,
                   PICKED_FLOWERS, RETURNED_BOAT, SUE_HOME, WOLVES_BEATEN)
from follow import follow
from places import ALWAYS, NAME_FIELD, ON_ARRIVAL, Place, name_place, once, open_place, until
from river import add_river
from script import (EQUAL, FANFARE, PLAYER, When, both, first_choice, flag, heal, play_sound,
                    raise_flag, reload, say, travel, unset, vanish, walk)
from steps import reward, until_home

ENTRANCE, WAY_OUT = (400, 660), (288, 696, 512, 712)
HOME_FROM_HOLLOW = 272, 356

LEADING_SUE = both(flag(FOUND_SUE), unset(SUE_HOME))
NOT_LEADING_SUE = flag(FOUND_SUE) + flag(SUE_HOME) + bytes([EQUAL])
# Everywhere Goku can lead her, besides the cliffs where she waits.
WITH_SUE = [VILLAGE, HUT, FOREST, FORK, *sorted(
    [*STONE_CLEARINGS, POND, RIVER, NESTING_BANK, LAIR])]


def add_village(image, text, clearing, way_back):
    """Fill the village. It leads back to a clearing of the woods, at the spot `way_back`."""
    name_place(image, VILLAGE, 'Forest Village')
    village = open_place(image, text, VILLAGE)
    village.region([
        When(LEADING_SUE,
             say(SUE, 'Not that way, mister! My papa is by our hut, over in the west.'),
             travel(VILLAGE, *ENTRANCE)),
        When(NOT_LEADING_SUE, travel(clearing, *way_back))], ALWAYS, ON_ARRIVAL, WAY_OUT)
    add_sue(village)
    add_cory(village)
    village.person(APRON_MOTHER, (272, 504), [
        say(APRON_MOTHER, 'Oh! You startled me. Are you looking for my boys?'),
        *until_home(
            [say(GOKU, "I'm looking for mine. His name is Gohan."),
             say(APRON_MOTHER, "He hasn't been here, I'm sorry.")],
            [say(GOKU, 'Nope! Mine is at home, doing his homework.'),
             say(APRON_MOTHER, 'Lucky you!')]),
        say(APRON_MOTHER, 'Mine are outside. Cory sighs all day, and his little brother cries '
                          'about a boat.')])
    village.save()

    hut = open_place(image, text, HUT)
    hut.person(MOTHER, (112, 72), [
        When(LEADING_SUE,
             say(MOTHER, 'Sue! My little girl! Go and show yourself to Papa, quick! And you, '
                         'eat something first!')),
        When(flag(SUE_HOME), say(MOTHER, 'There is always a plate for you here, Goku. Eat!')),
        When(unset(FOUND_SUE),
             say(MOTHER, "I baked a chocolate cake for Sue, and she hasn't come home. You look "
                         'hungry. Here, have the first slice.')),
        heal(), say(GOKU, 'Mmm! Thank you!')])
    hut.save()
    for key in FOREST, FORK:
        open_place(image, text, key).save()
    cliffs = open_place(image, text, CLIFFS)
    behind, = follow(image, FOUND_SUE)
    add_wolves(cliffs, behind)
    cliffs.save()
    pond = open_place(image, text, POND)
    add_boat(pond)
    pond.save()
    add_river(image, text)
    for key in WITH_SUE:
        place = Place(image, text, key)
        place.follower(SUE, behind, LEADING_SUE)
        place.save()
    hollow = open_place(image, text, HOLLOW)
    hollow.copy(NAME_FIELD, FOREST)  # It shares King Kai's name in Buu's Fury.
    for way_out in CLEARING, KAIS_PLANET:
        hollow.reroute(way_out, VILLAGE, HOME_FROM_HOLLOW)
    hollow.person(FLOWERS, (168, 152), when=until(PICKED_FLOWERS), steps=[
        play_sound(FANFARE), say(GOKU, "They're pretty! Cory will like these."),
        raise_flag(PICKED_FLOWERS), travel(VILLAGE, *HOME_FROM_HOLLOW)])
    hollow.save()


def add_sue(village):
    village.person(SUES_FATHER, (128, 248), [
        When(flag(SUE_HOME),
             say(SUES_FATHER, 'If you ever have a daughter, you will understand.'),
             say(GOKU, 'I have a son. He climbs everything, too!'),
             *until_home(
                 [say(SUES_FATHER, "The Old Wise Man might know where he is. They say you have to "
                                   "yell 'North Star' at his door. I never dared!")], [])),
        When(LEADING_SUE,
             say(SUES_FATHER, 'Sue! There you are! I nearly went up those cliffs myself!'),
             say(SUE, 'Goku saved me, Papa! He punched the wolves and brought me all the way '
                      'home!'),
             say(SUES_FATHER, 'Then we owe you everything. I was a fighter once. Let me show you '
                              'how I used to train.'),
             raise_flag(SUE_HOME), *reward(2), reload(VILLAGE)),
        When(unset(FOUND_SUE),
             say(SUES_FATHER, 'Have you seen my daughter Sue? She went to pick flowers up on the '
                              'cliffs, north of here. That was hours ago, and I heard wolves!'),
             raise_flag(ASKED_FOR_SUE))])
    village.person(SUE, (192, 248), when=once(SUE_HOME), steps=[
        When(flag(GAVE_FLOWERS), say(SUE, 'Cory gave me flowers! They smell wonderful!')),
        When(unset(GAVE_FLOWERS),
             say(SUE, "Hi, Goku! I'm not allowed up the cliffs anymore."))])


def add_wolves(cliffs, behind):
    """Wolves keep Sue on the cliffs. Then she follows Goku home, as in the original."""
    for beaten, spot in zip(WOLVES_BEATEN, ((120, 104), (176, 144), (184, 72))):
        cliffs.enemy(BANDITS, WOLF, spot, until(beaten), defeated=raise_flag(beaten))
    cliffs.person(SUE, (56, 72), when=until(SUE_HOME), behavior=behind, steps=[
        When(both(*map(flag, WOLVES_BEATEN)),
             say(SUE, 'You beat them all! Can you take me home, mister?'),
             say(GOKU, 'Sure! Stay right behind me.'), raise_flag(FOUND_SUE)),
        When(unset(FOUND_SUE),
             say(SUE, 'I only wanted to pick flowers, and now there are wolves everywhere! Please '
                      'make them go away!'))])


def add_cory(village):
    village.person(CORY, (272, 328), [
        When(flag(GAVE_FLOWERS), say(CORY, 'She smiled at me! Did you see that?')),
        When(both(flag(PICKED_FLOWERS), unset(GAVE_FLOWERS)),
             say(CORY, "Wow! Sue loves that color! I'm going to give them to her right now. "
                       'Well... in a minute.'),
             say(GOKU, 'You can do it!'),
             raise_flag(GAVE_FLOWERS), *reward(1)),
        When(both(flag(SUE_HOME), unset(PICKED_FLOWERS)),
             raise_flag(ASKED_FOR_FLOWERS),
             say(CORY, 'I want to give Sue something. Girls like flowers, right? The best ones '
                       'grow in a hollow far from here. Can you get there?\n'
                       '- On my cloud, easy!\n- Maybe later.'),
             When(first_choice(), travel(HOLLOW, 168, 184))),
        When(LEADING_SUE, say(CORY, "Sue is back! H-hi, Sue! ...She didn't hear me.")),
        When(unset(FOUND_SUE),
             say(CORY, "I've been standing here all day, looking casual. Why isn't Sue outside?"))])


def add_boat(pond):
    """Goku floats over the water to get it, and back."""
    shore, afloat = (248, 224), (120, 232)
    pond.person(LOST_BOY, (264, 200), [
        When(flag(RETURNED_BOAT),
             say(LOST_BOY, 'My brother only talks about girls. Boats are much better.')),
        When(unset(RETURNED_BOAT),
             raise_flag(ASKED_FOR_BOAT),
             say(LOST_BOY, "It's not fair! My brother Cory threw my boat into the pond, and I "
                           "can't swim that far. Can you get it?\n"
                           '- Sure!\n- Not right now.'),
             When(first_choice(),
                  say(GOKU, 'Flying Nimbus!'),
                  walk(PLAYER, *afloat, 200), play_sound(FANFARE) + vanish(BOAT),
                  walk(PLAYER, *shore, 200),
                  say(LOST_BOY, "My boat! It's not even broken! You swim better than a fish, "
                                'mister!'),
                  raise_flag(RETURNED_BOAT), *reward(1)))])
    pond.person(BOAT, afloat, when=until(RETURNED_BOAT))
