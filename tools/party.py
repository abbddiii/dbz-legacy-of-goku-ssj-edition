"""Let the story hand the game over to somebody other than Goku for a while, and back.

The game keeps a record of its own for each character, so Goku's level, stats and skills stay as
they are. Only the bag is shared, and Goku's is put away meanwhile. A scene with someone else needs
a map of its own without exits or a save pad, so he can't walk into the rest of the story, and no
save is ever made as him. Losing goes on with the story too. docs/ENGINE.md has the details.
"""
from struct import pack, pack_into
from typing import NamedTuple

from art import Look
from frieza import APPEARANCES, APPEARANCE_SIZE
from kaioken import NEXT_LOOK, NO_LOOK, SKILLS, SKILL_SIZE, SPRITE
from otherworld import COMMANDS
from places import PLACE_NAMES as TEXTS
from rom import BASE
from script import (END, PLAYER, PUSH, SCRIPT, call, carries, put_script, vanish, wait,
                    when_true)

# Characters are numbered as in Buu's Fury, where each has a row of defaults and a record in the
# save. A row is level, health, energy, four stats, a look, and up to seven skills with their count.
GOKU, GOHAN, VEGETA = 0, 1, 4
DEFAULTS, DEFAULTS_SIZE, SET_DEFAULTS = 0x6FDA4C, 18, 0x1339C
RECORDS, RECORD_SIZE = 0x3001068 + 0x4F8, 0x68
PORTRAIT_BYTES = slice(16, 22)  # In a look's row.
SKILL_NAME, SKILL_HELP = 8, 10  # Where a skill's row has their text numbers.

# The conversation that ends the game when the player falls. Its steps name each other by number.
DEFEAT, DEFEAT_STEPS = 0x77C5A4, 10
REVIVED, GAME_OVER = 2, 7  # Where it goes on with the crystal, and without.
LAZARUS_CRYSTAL = 23  # An item.

# Script commands. The last is the original's for merging two characters, which nobody does here.
PLAY_AS, ADD_MEMBER, REMOVE_MEMBER, PUT_BAG_AWAY = 149, 151, 152, 168
BAG, BAG_SIZE = 0x3001068 + 2, 60  # The last of the original's 83 items never turn up here.
# In the record of someone who is never in this story, behind the health that the game refills.
SPARE = RECORDS + 8*RECORD_SIZE + 0x2C


class Member(NamedTuple):
    """Someone to play as."""
    number: int
    row: int  # The row of his look.
    look: Look
    level: int
    health: int
    energy: int
    stats: tuple  # Strength, power, endurance and speed.
    skills: tuple


class Fall(NamedTuple):
    """What happens instead of the end of the game when the player falls."""
    playing: bytes  # The check for this part of the story.
    script: bytes


def add_bag_command(image):
    """Make a command that puts Goku's bag away and makes someone anew, or gives the bag back.

    Its number is a character's, or 0 to give the bag back. He starts from the defaults each time,
    because a save from an older build still has those of Buu's Fury for him, at level 75 or so.
    """
    code = bytes.fromhex(
        '10b5 0168 0139 0160 8900 4018 4468'  # Pop the number into r4.
        '0f49 0f4a 3c23 002c 13d0'  # The bag, its spare place and its size.
        '013b 04d4 c85c d054 0020 c854 f8e7'  # Move each count and leave none.
        '6820 6043 0a49 4018 1221 6143 094a 8918'  # His record and his row of defaults.
        '094a 10bc 08bc 9e46 1047'  # Go on to the routine that sets the defaults.
        '013b 02d4 d05c c854 fae7 10bd')
    routine = image.put(code + pack(
        '<5I', BAG, SPARE, RECORDS, BASE + DEFAULTS, BASE + SET_DEFAULTS + 1))
    image.point(COMMANDS + 4*PUT_BAG_AWAY, routine + 1)


def become(who, other):
    """Hand the game over to another character. A map has to load after this."""
    return call(ADD_MEMBER, who) + call(REMOVE_MEMBER, other) + call(PLAY_AS, who)


def leave_goku(member):
    """Play as someone else. Whoever leaves goes first, or the other one would stand in his place
    while the map fades."""
    return vanish(PLAYER) + call(PUT_BAG_AWAY, member.number) + become(member.number, GOKU)


def return_to_goku(member):
    return vanish(PLAYER) + become(GOKU, member.number) + call(PUT_BAG_AWAY, 0)


def set_member(image, member):
    pack_into(f'<BxHH4B{2 + len(member.skills)}B', image.data,
              DEFAULTS + DEFAULTS_SIZE*member.number, member.level, member.health, member.energy,
              *member.stats, member.row, len(member.skills), *member.skills)
    row = APPEARANCES + APPEARANCE_SIZE*member.row
    pack_into('<H', image.data, row + SPRITE, member.look.sprite)
    image.data[row+NEXT_LOOK] = NO_LOOK
    for at in range(row + PORTRAIT_BYTES.start, row + PORTRAIT_BYTES.stop):
        image.data[at] = member.look.portrait


def describe_skill(image, skill, name, words):
    for field, text in ((SKILL_NAME, name), (SKILL_HELP, words)):
        number = int.from_bytes(image.data[SKILLS+SKILL_SIZE*skill+field:][:2], 'little')
        image.point(TEXTS + 4*number, image.put(text.encode('utf-16-le') + bytes(2)))


def go_on_after_defeat(image, falls):
    """Let the story go on when someone falls in a part that he loses anyway.

    The original's first step also looks for three fights of its own story, by the save flags 281
    to 283. They mean something else here, and after Frieza's officers a lost fight ended in
    someone else's scene and a crash. So a new step takes its place, which keeps only the crystal
    that brings the player back.
    """
    steps = [image.word(DEFEAT + 4*n) for n in range(DEFEAT_STEPS)]
    # The last step doesn't stop the list, and with a step after it the title came up garbled and
    # the game went on by itself. So the next place stays empty.
    first = DEFEAT_STEPS + 1
    last = first + len(falls)
    # A script that leaves a number behind goes on at that step.
    checks = [(fall.playing, first + n) for n, fall in enumerate(falls)]
    checks.append((carries(LAZARUS_CRYSTAL), REVIVED))
    script = b''.join(when_true(check, bytes([PUSH, step, END])) for check, step in checks)
    steps[0] = BASE + put_script(image, pack('<HB', GAME_OVER, SCRIPT) + script)
    steps += [0, *(BASE + put_script(image, pack('<HB', last, SCRIPT) + wait(60) + fall.script)
                   for fall in falls), 0]
    image.repoint(DEFEAT, image.put(pack(f'<{len(steps)}I', *steps)))


def add_party(image, falls):
    add_bag_command(image)
    go_on_after_defeat(image, falls)
