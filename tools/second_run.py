"""Start the story over once it is done, with the same Goku and stronger enemies.

Gohan has written the story down for school, and his father's enemies turned out a lot stronger
than they were. Goku can read it in Gohan's room. He keeps his level, his skills and what he
carries. Everything that happened is a save flag, so forgetting it is all the restart takes. See
docs/SECOND_RUN.md.

Every enemy has a second row of numbers. The game takes that one while the flag SECOND_RUN is up.
"""
from struct import pack, pack_into, unpack_from

from atlas import GOHANS_ROOM, ISLAND, LIVING_ROOM
from cast import GOKU
from enemies import DINOSAUR_TYPE, GUARD_TYPE, NAMES, PTERODACTYL_TYPE
from flags import (FREE, HEARD_OF_HOMEWORK, LEARNED_TO_FIGHT, LEARNED_TO_FLY, MET_FRIENDS,
                   SECOND_RUN, STORY_OVER)
from journal import same
from opening import DOORSTEP
from party import DEFAULTS, DEFAULTS_SIZE, GOHAN, SET_DEFAULTS, VEGETA
from places import ENEMY_NUMBERS, ENEMY_SIZE, ENEMY_TYPES, open_place
from rom import BASE
from script import (COMMANDS, FORGET_STORY, LEARN_SKILL, Say, When, both, call, flag, heal,
                    raise_flag, say, second_choice, show_bars, travel, unset)

NOTEBOOK = (148, 72, 180, 100)  # Before the cabinet beside Gohan's bed.
# A blow grows with about the square of strength, and endurance hardly matters. This much more takes
# a larger share of Goku's health than in a first run, when he has less of it. The weakest get less,
# because they come in packs.
MORE_STRENGTH, MORE_FOR_PACKS, PACK_LEVEL = 6, 4, 5
# Namek's wild animals stand among the soldiers, up to nine on one map, and ten guard Frieza's ship.
# So those grow least of all.
CROWDS, MORE_FOR_CROWDS, CROWD_HEALTH = (PTERODACTYL_TYPE, DINOSAUR_TYPE, GUARD_TYPE), 2, 2
MORE_LEVELS, MORE_EXPERIENCE = 12, 8
CHARACTERS = 9
FLAGS = 0x03001068 + 0x55  # Story flags, then the maps he has visited.
SKILLS = 0x0300156C  # How many Goku has, then the list.
# The last words of the ending come first. Saves from before it had any lack both flags.
AFTER_ENDING = both(flag(STORY_OVER), same(MET_FRIENDS, FREE))

# Place the enemy of a map's record, with the row that fits. Ends in the game's own routine.
PLACE = bytes.fromhex('10b58268d3009a1a9200084b1b78084c234201d0074bd218074bd2180b1c011c0020064c'
                      '00f001f810bd2047')
# Lower every flag, then raise one.
FORGET = bytes.fromhex('05480021702201700130013afbd10348034901707047c046')
# Learn a skill, unless Goku has it already. The game would list it twice.
LEARN = bytes.fromhex('30b401688a0012181268074b1c78002c07d01d5d013c9542f9d10239016030bc704730bc'
                      '014b1847')
# The Scouter finds a person by the first row, and shows the numbers of the one in use.
FIND = bytes.fromhex('f8b5071c0d1c044a954201d3034aad1a9520034b1847c046')
SHOW = bytes.fromhex('c300181a8000054b1b7805490b4201d0044940180449401804490847')
# Give a character the numbers he starts with, from the row that fits.
MEMBER = bytes.fromhex('064a1278064b1a4201d0064bc91830b44a8812041214044b1847c046')
PLACE_AT, PLACE_DATA = 0xFD54, 0xFD70
FIND_AT = 0x27948
SHOW_AT, SHOW_DATA = 0x24E70, 0x24F28


def harder(kind, old):
    """The numbers of an enemy in a second run, from those of the first."""
    # Goku hits many times as hard as when he first met the bandits, but only twice as hard as when
    # he fought Frieza.
    health = old['hp']*(old['level'] + 34)//(old['level'] + 4)
    more = MORE_FOR_PACKS if old['level'] <= PACK_LEVEL else MORE_STRENGTH
    if kind in CROWDS:
        health, more = CROWD_HEALTH*old['hp'], MORE_FOR_CROWDS
    return {'level': old['level'] + MORE_LEVELS, 'hp': health,
            'experience': old['experience']*MORE_EXPERIENCE,
            'strength': old['strength'] + more,
            'power': old['power'] and old['power'] + more,  # Some never fire.
            'endurance': old['endurance'] + more}


def add_harder_enemies(image):
    """Make the second table. Returns how far it is from the first."""
    size = ENEMY_SIZE*(max(NAMES) + 1)
    rows = image.put(image.data[ENEMY_TYPES:ENEMY_TYPES+size])
    for kind in NAMES:
        at = rows + ENEMY_SIZE*kind
        numbers = {name: unpack_from(layout, image.data, at + field)[0]
                   for name, (layout, field) in ENEMY_NUMBERS.items()}
        for name, value in harder(kind, numbers).items():
            layout, field = ENEMY_NUMBERS[name]
            pack_into(layout, image.data, at + field, value)
    return rows - ENEMY_TYPES


def routine(image, code, *words):
    return BASE + image.put(code + pack(f'<{len(words)}I', *words)) + 1


def use_harder_enemies(image):
    """Send three places in the game that name the first table through the routines above."""
    more, first = add_harder_enemies(image), BASE + ENEMY_TYPES
    second = FLAGS + SECOND_RUN//8, 1 << SECOND_RUN % 8, more, first
    # Load the address of the new routine and go there.
    image.swap(PLACE_AT, '08b58268', '064b1847')
    pack_into('<I', image.data, PLACE_DATA, routine(image, PLACE, *second, 0x0800F68D))
    image.swap(SHOW_AT, 'c300181a', '2d490847')
    pack_into('<I', image.data, SHOW_DATA, routine(image, SHOW, *second, 0x08024E7B))
    find = routine(image, FIND, first + more, more, 0x08027951)
    image.swap(FIND_AT, 'f8b5071c0d1c9520', '004a1047' + pack('<I', find).hex())


def use_stronger_members(image):
    """Let Gohan and Vegeta grow too, for the scenes where they are the player."""
    rows = image.put(image.data[DEFAULTS:DEFAULTS+CHARACTERS*DEFAULTS_SIZE])
    for who in GOHAN, VEGETA:
        at = rows + DEFAULTS_SIZE*who
        level, health, energy, *stats = unpack_from('<BxHH3B', image.data, at)
        stats = [stat + MORE_LEVELS for stat in stats]
        pack_into('<BxHH3B', image.data, at, level + MORE_LEVELS, 2*health, energy, *stats)
    member = routine(image, MEMBER, FLAGS + SECOND_RUN//8, 1 << SECOND_RUN % 8, rows - DEFAULTS,
                     BASE + SET_DEFAULTS + 9)
    # Load the address of the new routine and go there.
    image.swap(SET_DEFAULTS, '30b44a8812041214', '004a1047' + pack('<I', member).hex())


def add_commands(image):
    forget = routine(image, FORGET, FLAGS, FLAGS + SECOND_RUN//8, 1 << SECOND_RUN % 8)
    learn = routine(image, LEARN, SKILLS, image.word(COMMANDS + 4*LEARN_SKILL))
    image.point(COMMANDS + 4*FORGET_STORY, forget - BASE)
    image.point(COMMANDS + 4*LEARN_SKILL, learn - BASE)


def add_notebook(image, text):
    living_room = open_place(image, text, LIVING_ROOM)
    living_room.scene([
        say(GOKU, "Gohan had to write a story for school, and he picked mine! It's on the "
                  'cabinet in his room. I should read it sometime.'),
        raise_flag(HEARD_OF_HOMEWORK)], both(AFTER_ENDING, unset(HEARD_OF_HOMEWORK)))
    living_room.save()

    room = open_place(image, text, GOHANS_ROOM)
    room.desk([
        say(GOKU, "'My Dad, by Son Gohan.' It begins on the day Raditz came. Wow, were they all "
                  'this strong?'),
        Say(0, 'Reading it starts the story over with much stronger enemies. Goku keeps his '
               'level, his skills and his bag. Your saved games stay as they are until you save '
               'again.'),
        say(GOKU, 'Should I read it from the start?\n- Not now.\n- From the start!'),
        When(second_choice(),
             call(FORGET_STORY) + raise_flag(LEARNED_TO_FIGHT) + raise_flag(LEARNED_TO_FLY)
             + heal() + travel(ISLAND, *DOORSTEP) + show_bars())], NOTEBOOK, AFTER_ENDING)
    room.save()


def add_second_run(image, text):
    """Comes after every chapter, because it copies the numbers of the people in them."""
    use_harder_enemies(image)
    use_stronger_members(image)
    add_commands(image)
    add_notebook(image, text)
