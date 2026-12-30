"""The forest village of The Legacy of Goku, north of the woods on the way to Raditz.

It stands on Buu's Fury's own village and forest maps. Everything here is optional, and
docs/SIDEQUESTS.md lists its quests.
"""
from cast import (APRON_MOTHER, BOAT, CORY, FLOWERS, GOKU, LOST_BOY, MOTHER, SUE, SUES_FATHER,
                  WOLF)
from places import ALWAYS, NAME_FIELD, ON_ARRIVAL, name_place, once, open_place, until
from script import (FANFARE, PLAYER, UP, When, both, face, first_choice, flag, heal, play_sound,
                    raise_flag, say, travel, unset, vanish, walk)
from sidequests import reward

VILLAGE, HUT, HOLLOW = (15, 1), (15, 33), (1, 13)
FOREST, FORK, CLIFFS, POND = (15, 2), (15, 3), (15, 4), (15, 7)
DEEPER = {CLIFFS: ((15, 5), (176, 0, 305, 24)), POND: ((15, 8), (104, 0, 161, 24))}
ENTRANCE, WAY_OUT = (400, 660), (288, 696, 512, 712)
HOME_FROM_CLIFFS, HOME_FROM_HOLLOW = (160, 264), (272, 356)

WOLVES_BEATEN = range(346, 349)
FOUND_SUE, SUE_HOME, PICKED_FLOWERS, GAVE_FLOWERS, RETURNED_BOAT = range(349, 354)


def add_village(image, text, clearing, way_back, wolf):
    """Fill the village. It leads back to a clearing of the woods, at the spot `way_back`."""
    name_place(image, VILLAGE, 'Forest Village')
    village = open_place(image, text, VILLAGE)
    village.warp(WAY_OUT, clearing, way_back)
    add_sue(village)
    add_cory(village)
    village.person(APRON_MOTHER, (272, 504), [
        say(APRON_MOTHER, 'Oh! You startled me. Are you looking for my boys?'),
        say(GOKU, "I'm looking for mine. His name is Gohan."),
        say(APRON_MOTHER, 'He has not been here, I am sorry. Mine are outside. Cory sighs all '
                          'day, and his little brother cries about a boat.')])
    village.save()

    hut = open_place(image, text, HUT)
    hut.person(MOTHER, (112, 72), [
        When(flag(SUE_HOME), say(MOTHER, 'There is always a plate for you here, Goku. Eat!')),
        When(unset(SUE_HOME),
             say(MOTHER, 'I baked a chocolate cake for Sue, and she has not come home. You look '
                         'hungry. Here, have the first slice.')),
        heal(), say(GOKU, 'Mmm! Thank you!')])
    hut.save()
    for key in FOREST, FORK:
        open_place(image, text, key).save()
    cliffs = open_forest_end(image, text, CLIFFS)
    add_wolves(cliffs, wolf)
    cliffs.save()
    pond = open_forest_end(image, text, POND)
    add_boat(pond)
    pond.save()
    hollow = open_place(image, text, HOLLOW)
    hollow.copy(NAME_FIELD, FOREST)  # It shares King Kai's name in Buu's Fury.
    for way_out in (1, 12), (1, 14):
        hollow.reroute(way_out, VILLAGE, HOME_FROM_HOLLOW)
    hollow.person(FLOWERS, (168, 152), when=until(PICKED_FLOWERS), steps=[
        play_sound(FANFARE), say(GOKU, "They're pretty! Cory will like these."),
        raise_flag(PICKED_FLOWERS), travel(VILLAGE, *HOME_FROM_HOLLOW)])
    hollow.save()


def open_forest_end(image, text, key):
    """A clearing where Goku turns back, because the retail forest goes on from there."""
    place = open_place(image, text, key)
    further, area = DEEPER[key]
    place.close_exits_to(further)
    left, _, right, bottom = area
    place.region([
        say(GOKU, 'That only leads deeper into the forest. Gohan is the other way!'),
        travel(key, (left + right)//2, bottom + 40)], ALWAYS, ON_ARRIVAL, area)
    return place


def add_sue(village):
    village.scene([
        face(PLAYER, UP),
        say(SUES_FATHER, 'Sue! Where have you been? I was worried sick!'),
        say(SUE, 'Goku saved me, Papa! He punched the wolves and we flew on a cloud!'),
        say(SUES_FATHER, 'Then we owe you everything. I was a fighter once. Let me show you how I '
                         'used to train.'),
        raise_flag(SUE_HOME), *reward(2)], both(flag(FOUND_SUE), unset(SUE_HOME)))
    village.person(SUES_FATHER, (128, 248), [
        When(flag(SUE_HOME),
             say(SUES_FATHER, 'If you ever have a daughter, you will understand.'),
             say(GOKU, 'I have a son. He is as much as I can handle right now!')),
        When(unset(SUE_HOME),
             say(SUES_FATHER, 'Have you seen my daughter Sue? She went to pick flowers up on the '
                              'cliffs, north of here. That was hours ago, and I heard wolves!'))])
    village.person(SUE, (192, 248), when=once(FOUND_SUE), steps=[
        When(flag(GAVE_FLOWERS), say(SUE, 'Cory gave me flowers! They smell wonderful!')),
        When(unset(GAVE_FLOWERS),
             say(SUE, 'Hi, Goku! I am not allowed up the cliffs anymore.'))])


def add_wolves(cliffs, wolf):
    """Wolves keep Sue on the cliffs."""
    for beaten, spot in zip(WOLVES_BEATEN, ((120, 104), (176, 144), (232, 72))):
        cliffs.enemy(wolf, WOLF, spot, until(beaten), defeated=raise_flag(beaten))
    cliffs.person(SUE, (56, 72), when=until(FOUND_SUE), steps=[
        When(both(*map(flag, WOLVES_BEATEN)),
             say(SUE, 'You beat them all! Can you take me home, mister?'),
             say(GOKU, 'Sure! Hold on tight. Flying Nimbus!'),
             raise_flag(FOUND_SUE), travel(VILLAGE, *HOME_FROM_CLIFFS)),
        When(unset(FOUND_SUE),
             say(SUE, 'I only wanted to pick flowers, and now there are wolves everywhere! Please '
                      'make them go away!'))])


def add_cory(village):
    village.person(CORY, (272, 328), [
        When(flag(GAVE_FLOWERS), say(CORY, 'She smiled at me! Did you see that?')),
        When(both(flag(PICKED_FLOWERS), unset(GAVE_FLOWERS)),
             say(CORY, "Wow! Those are Sue's favorite color! I am going to give them to her right "
                       'now. Well... in a minute.'),
             say(GOKU, 'You can do it!'),
             raise_flag(GAVE_FLOWERS), *reward(1)),
        When(both(flag(SUE_HOME), unset(PICKED_FLOWERS)),
             say(CORY, 'I want to give Sue something. Girls like flowers, right? The best ones '
                       'grow in a hollow far from here. Can you get there?\n'
                       '- On my cloud, easy!\n- Maybe later.'),
             When(first_choice(), travel(HOLLOW, 168, 184))),
        When(unset(SUE_HOME),
             say(CORY, 'I thought Sue would come out to see me. I wonder where she is.'))])


def add_boat(pond):
    """Goku floats over the water to get it, and back."""
    shore, afloat = (248, 224), (120, 232)
    pond.person(LOST_BOY, (264, 200), [
        When(flag(RETURNED_BOAT),
             say(LOST_BOY, 'My brother only talks about girls. Boats are much better.')),
        When(unset(RETURNED_BOAT),
             say(LOST_BOY, 'It is not fair! My brother Cory threw my boat into the pond, and I '
                           'cannot swim that far. Can you get it?\n- Sure!\n- Not right now.'),
             When(first_choice(),
                  say(GOKU, 'Flying Nimbus!'),
                  walk(PLAYER, *afloat, 200), play_sound(FANFARE) + vanish(BOAT),
                  walk(PLAYER, *shore, 200),
                  say(LOST_BOY, 'You got my boat! Yay! You are the best, mister!'),
                  raise_flag(RETURNED_BOAT), *reward(1)))])
    pond.person(BOAT, afloat, when=until(RETURNED_BOAT))
