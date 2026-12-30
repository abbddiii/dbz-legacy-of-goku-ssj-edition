"""The forest village of The Legacy of Goku, north of the woods on the way to Raditz.

Everything here is optional. docs/SIDEQUESTS.md lists its quests.
"""
from cast import (APRON_MOTHER, BOAT, CORY, FLOWERS, GOKU, LOST_BOY, MOTHER, SUE, SUES_FATHER,
                  WOLF)
from log1 import read_map
from maps import door, replace_map
from places import NAME_FIELD, name_place, once, open_place, until
from script import (DOWN, FANFARE, PLAYER, RIGHT, UP, When, both, face, first_choice, flag, heal,
                    play_sound, raise_flag, say, travel, unset)
from sidequests import reward

# These maps are not used by the rest of the story, and neither is the name of the last one.
VILLAGE, SUES_HOUSE, BOYS_HOUSE, SPARE_NAME = (2, 17), (2, 18), (2, 19), (4, 20)
LOG1_VILLAGE, LOG1_SUES_HOUSE, LOG1_BOYS_HOUSE = 5, 7, 8
ENTRANCE, SUES_DOOR, BOYS_DOOR = (1144, 368), (976, 712), (264, 688)
HOLLOW, ISLET = (112, 112), (384, 744)  # Only the Flying Nimbus gets there.

WOLVES_BEATEN = range(346, 349)
FOUND_SUE, SUE_HOME, PICKED_FLOWERS, GAVE_FLOWERS, FOUND_BOAT, RETURNED_BOAT = range(349, 355)


def add_village(image, text, alge, clearing, way_back, wolf):
    """Fill the village. It leads back to a clearing of the woods, at the spot `way_back`."""
    village = open_place(image, text, VILLAGE)
    village.copy(NAME_FIELD, SPARE_NAME)
    name_place(image, VILLAGE, 'Forest Village')
    replace_map(image, village, read_map(alge, LOG1_VILLAGE), [
        door((1168, 336, 1200, 408), RIGHT, clearing, way_back),
        door((960, 672, 1000, 696), UP, SUES_HOUSE, (156, 136)),
        door((248, 648, 288, 672), UP, BOYS_HOUSE, (156, 136))])
    add_sue(village, wolf)
    add_brothers(village)
    village.save()

    kitchen = open_room(image, text, alge, SUES_HOUSE, LOG1_SUES_HOUSE, SUES_DOOR)
    kitchen.person(MOTHER, (64, 128), [
        When(flag(SUE_HOME), say(MOTHER, 'There is always a plate for you here, Goku. Eat!')),
        When(unset(SUE_HOME),
             say(MOTHER, 'I baked a chocolate cake for Sue, and she has not come home. You look '
                         'hungry. Here, have the first slice.')),
        heal(), say(GOKU, 'Mmm! Thank you!')])
    kitchen.save()
    room = open_room(image, text, alge, BOYS_HOUSE, LOG1_BOYS_HOUSE, BOYS_DOOR)
    room.person(APRON_MOTHER, (112, 128), [
        say(APRON_MOTHER, 'Oh! You startled me. Are you looking for my boys?'),
        say(GOKU, "I'm looking for mine. His name is Gohan."),
        say(APRON_MOTHER, 'He has not been here, I am sorry. Mine are outside. Cory sighs all '
                          'day, and his little brother cries about a boat.')])
    room.save()


def open_room(image, text, alge, key, source, outside):
    room = open_place(image, text, key)
    room.regions = []
    replace_map(image, room, read_map(alge, source), [
        door((128, 144, 200, 160), DOWN, VILLAGE, outside)])
    return room


def add_sue(village, wolf):
    """Wolves keep her on the meadow above the village."""
    father, sue = (936, 720), (1008, 720)
    for beaten, spot in zip(WOLVES_BEATEN, ((752, 128), (696, 104), (832, 152))):
        village.enemy(wolf, WOLF, spot, until(beaten), defeated=raise_flag(beaten))
    safe = both(*map(flag, WOLVES_BEATEN))
    village.person(SUE, (800, 64), when=until(FOUND_SUE), steps=[
        When(safe,
             say(SUE, 'You beat them all! Can you take me home, mister?'),
             say(GOKU, 'Sure! Hold on tight. Flying Nimbus!'),
             raise_flag(FOUND_SUE), travel(VILLAGE, 976, 736)),
        When(unset(FOUND_SUE),
             say(SUE, 'I only wanted to pick flowers, and now there are wolves everywhere! Please '
                      'make them go away!'))])
    village.scene([
        face(PLAYER, UP),
        say(SUES_FATHER, 'Sue! Where have you been? I was worried sick!'),
        say(SUE, 'Goku saved me, Papa! He punched the wolves and we flew on a cloud!'),
        say(SUES_FATHER, 'Then we owe you everything. I was a fighter once. Let me show you how I '
                         'used to train.'),
        raise_flag(SUE_HOME), *reward(2)], both(flag(FOUND_SUE), unset(SUE_HOME)))
    village.person(SUES_FATHER, father, [
        When(flag(SUE_HOME),
             say(SUES_FATHER, 'If you ever have a daughter, you will understand.'),
             say(GOKU, 'I have a son. He is as much as I can handle right now!')),
        When(unset(SUE_HOME),
             say(SUES_FATHER, 'Have you seen my daughter Sue? She went to pick flowers by the '
                              'pond up on the hill. That was hours ago, and I heard wolves!'))])
    village.person(SUE, sue, when=once(FOUND_SUE), steps=[
        When(flag(GAVE_FLOWERS), say(SUE, 'Cory gave me flowers! They smell wonderful!')),
        When(unset(GAVE_FLOWERS), say(SUE, 'Hi, Goku! I am not allowed up the hill anymore.'))])


def add_brothers(village):
    village.person(CORY, (1056, 656), [
        When(flag(GAVE_FLOWERS), say(CORY, 'She smiled at me! Did you see that?')),
        When(both(flag(PICKED_FLOWERS), unset(GAVE_FLOWERS)),
             say(CORY, "Wow! Those are Sue's favorite color! I am going to give them to her right "
                       'now. Well... in a minute.'),
             say(GOKU, 'You can do it!'),
             raise_flag(GAVE_FLOWERS), *reward(1)),
        When(both(flag(SUE_HOME), unset(PICKED_FLOWERS)),
             say(CORY, 'I want to give Sue something. Girls like flowers, right? The best ones '
                       'grow in a hollow no path leads to. Can you get there?\n'
                       '- On my cloud, easy!\n- Maybe later.'),
             When(first_choice(), travel(VILLAGE, *HOLLOW))),
        When(unset(SUE_HOME),
             say(CORY, 'I thought Sue would come out to see me. I wonder where she is.'))])
    village.person(FLOWERS, (112, 80), when=until(PICKED_FLOWERS), steps=[
        play_sound(FANFARE), say(GOKU, "They're pretty! Cory will like these."),
        raise_flag(PICKED_FLOWERS), travel(VILLAGE, 1056, 688)])

    village.person(LOST_BOY, (456, 728), [
        When(flag(RETURNED_BOAT),
             say(LOST_BOY, 'My brother only talks about girls. Boats are much better.')),
        When(both(flag(FOUND_BOAT), unset(RETURNED_BOAT)),
             say(LOST_BOY, 'You got my boat! Yay! You are the best, mister!'),
             raise_flag(RETURNED_BOAT), *reward(1)),
        When(unset(FOUND_BOAT),
             say(LOST_BOY, 'It is not fair! My brother Cory threw my boat onto the island in the '
                           'pond, and I cannot swim that far. Can you get it?\n'
                           '- Sure!\n- Not right now.'),
             When(first_choice(), travel(VILLAGE, *ISLET)))])
    village.person(BOAT, (384, 736), when=until(FOUND_BOAT))
    x, y = ISLET
    village.scene([
        play_sound(FANFARE), say(GOKU, 'Got it! It still floats.'),
        raise_flag(FOUND_BOAT), travel(VILLAGE, 456, 760)],
        until(FOUND_BOAT), area=(x - 24, y - 24, x + 32, y + 24))
