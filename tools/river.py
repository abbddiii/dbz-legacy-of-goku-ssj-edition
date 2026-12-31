"""The river north of the forest village, a stranded old man, and a stolen egg.

Everything here is optional, and docs/SIDEQUESTS.md lists its quests.
"""
from cast import EGG, GOKU, NEST, PTERODACTYL, STEPPING_STONE, WISE_MAN, WOLF
from lessons import key
from maps import fly_inland, keep_in_reach
from places import ALWAYS, ON_ARRIVAL, once, open_place, tune, until
from script import (FANFARE, SOLAR_FLARE, UP, Say, When, both, face, flag, learn_skill, play_sound,
                    raise_flag, reload, say, travel, unset, vanish, walk)
from sidequests import reward, until_home

RIVER, NESTING_BANK, LAIR, DEEPER = (15, 9), (15, 10), (15, 11), (15, 12)
RIVERBANKS = RIVER, NESTING_BANK  # Where Goku can fly.
FAR_BANKS = (15, 18), (15, 17)  # The retail forest goes on there.
STONES = {354: ((15, 5), (256, 72)), 355: ((15, 6), (248, 88)), 356: ((15, 8), (96, 208))}
STONES_LAID, CROSSED, THIEF_BEATEN, FOUND_EGG, EGG_HOME = range(357, 362)
ASKED_FOR_STONES, ASKED_FOR_EGG = 369, 370  # For the journal.
TAUGHT_FLARE = 378
LEARNED_TO_FLY, PUSHED_ROCK = 396, 397
THIEF_TYPE, STRAY_TYPE = 74, 81  # Enemy types that Buu's Fury never places.
# Two wolves prowl around each stone. They come back, so they give little experience.
STRAYS = {(15, 5): ((160, 72), (48, 200)), (15, 6): ((192, 96), (224, 208)),
          (15, 8): ((216, 168), (48, 240))}
BRIDGE, BANK, ROCK = (240, 186), (136, 208, 272, 280), (176, 88, 232, 136)
FLARE_LESSON = [
    say(WISE_MAN, 'Fingers wide, eyes shut, and... SOLAR FLARE! Now nobody can see a thing!'),
    learn_skill(SOLAR_FLARE) + raise_flag(TAUGHT_FLARE) + play_sound(FANFARE),
    Say(0, f'Goku learned the Solar Flare! {key("L")} chooses it and {key("B")} uses it. It '
           'blinds every enemy in sight.')]

TOO_FAR = until_home(
    [say(GOKU, 'That only leads deeper into the forest. Gohan is the other way!')],
    [say(GOKU, "That only leads deeper into the forest. I'd be late for dinner!")])
FLYING_LESSON = [
    say(GOKU, "The bridge is out. Good thing I can fly!"),
    Say(0, f'Tap {key("R")} twice to take off, and once to land on open ground. Moving through '
           'the air uses energy. If it runs out over water, Goku turns back.'),
    raise_flag(LEARNED_TO_FLY)]


def add_river(image, text, wolf):
    tune(image, STRAY_TYPE, like=wolf, experience=10)
    for found, (key, spot) in STONES.items():
        clearing = open_place(image, text, key)
        clearing.person(STEPPING_STONE, spot, when=until(found), steps=[
            play_sound(FANFARE), say(GOKU, 'A big flat stone! This could be useful.'),
            raise_flag(found) + vanish(STEPPING_STONE)])
        for den in STRAYS[key]:
            clearing.enemy(STRAY_TYPE, WOLF, den)
        clearing.save()

    river = open_place(image, text, RIVER)
    add_old_man(river)
    river.scene(FLYING_LESSON, unset(LEARNED_TO_FLY))
    river.close_exits_to(FAR_BANKS[0])
    river.region(TOO_FAR, ALWAYS, ON_ARRIVAL, (120, 0, 232, 16))
    river.save()
    bank = open_place(image, text, NESTING_BANK)
    add_mother(bank)
    add_rock(bank)
    bank.close_exits_to(FAR_BANKS[1])
    bank.region(TOO_FAR, ALWAYS, ON_ARRIVAL, (184, 0, 320, 16))
    bank.save()
    tune(image, THIEF_TYPE, like=wolf, level=4, hp=80, experience=60, strength=10, endurance=3)
    lair = open_place(image, text, LAIR)
    add_thief(lair)
    lair.close_exits_to(DEEPER)
    lair.region([*TOO_FAR, travel(LAIR, 152, 256)], ALWAYS, ON_ARRIVAL, (120, 288, 193, 313))
    lair.save()
    keep_in_reach(image, lair)
    for place in river, bank:
        fly_inland(image, place)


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
                           'Three big stones, I would say. I saw some in the clearings around '
                           'here, but there are wolves!'),
             raise_flag(ASKED_FOR_STONES))], BANK, until(STONES_LAID))
    for y in 192, 208, 224:
        river.person(STEPPING_STONE, (240, y), when=once(STONES_LAID))
    river.scene([
        say(WISE_MAN, 'Ha! Stones, just like a garden path!'),
        walk(WISE_MAN, *across), walk(WISE_MAN, *ashore), face(WISE_MAN, UP),
        say(WISE_MAN, 'Thank you, boy! My brother has a cat to keep him company. All I have is my '
                      'old training. Let me teach you some of it.'),
        raise_flag(CROSSED), *reward(1), *FLARE_LESSON], both(flag(STONES_LAID), unset(CROSSED)))
    river.person(WISE_MAN, ashore, when=once(CROSSED), steps=[
        When(flag(TAUGHT_FLARE), say(WISE_MAN, "I'm staying on this side from now on!")),
        # Games saved before he had this to teach.
        When(unset(TAUGHT_FLARE),
             say(WISE_MAN, 'Wait, boy! I kept the best one for last.'), *FLARE_LESSON)])


def add_mother(bank):
    nest = 160, 240
    bank.person(NEST, nest)
    bank.person(EGG, (160, 241), when=once(EGG_HOME))
    bank.person(PTERODACTYL, (128, 232), [
        When(flag(EGG_HOME), say(PTERODACTYL, 'Shhh! My baby is sleeping. *happy squawk*')),
        When(both(flag(FOUND_EGG), unset(EGG_HOME)),
             say(PTERODACTYL, 'My egg! You brought my egg!'),
             *until_home(
                 [say(GOKU, 'I know how it feels. Somebody took my boy, too.'),
                  say(PTERODACTYL, 'Then find him! And hit that thief as hard as I would!')],
                 [say(GOKU, 'I know how it feels. Somebody took my boy once.'),
                  say(PTERODACTYL, 'And you got him back! We parents always do.')]),
             raise_flag(EGG_HOME), *reward(2), reload(NESTING_BANK)),
        When(unset(FOUND_EGG),
             say(PTERODACTYL, '*sniff* My egg... A big brute took it from my nest and flew off to '
                              'the east. My poor little baby! *sniff*'),
             raise_flag(ASKED_FOR_EGG))])


def add_rock(bank):
    """Something to find on the far side, which only a flying Goku reaches."""
    bank.desk([
        When(flag(PUSHED_ROCK), say(GOKU, 'It used to be a lot heavier.')),
        When(unset(PUSHED_ROCK),
             say(GOKU, 'This rock! Grandpa Gohan had me push it every morning, all the way '
                       'around the forest. Just once more, Grandpa!'),
             raise_flag(PUSHED_ROCK), *reward(2))], ROCK)


def add_thief(lair):
    lair.scene([say(PTERODACTYL, '*GROWL* GO AWAY! THIS EGG IS MINE!')], until(THIEF_BEATEN))
    lair.enemy(THIEF_TYPE, PTERODACTYL, (144, 184), until(THIEF_BEATEN),
               defeated=raise_flag(THIEF_BEATEN))
    lair.person(EGG, (120, 224), when=until(FOUND_EGG), steps=[
        When(unset(THIEF_BEATEN), say(GOKU, "That big fellow won't let me take it!")),
        When(flag(THIEF_BEATEN),
             play_sound(FANFARE), say(GOKU, 'There you are, little egg. Your mother misses you!'),
             raise_flag(FOUND_EGG) + vanish(EGG))])
