"""The Solar Flare, which stuns every enemy on the screen.

It takes over the Burning Attack, an attack of Vegeta's that nobody here has. That one throws a
ball that stuns whoever it hits, so every enemy already knows how to be stunned.
"""
from struct import pack, pack_into, unpack_from

from kaioken import SKILLS, SKILL_SIZE
from places import PLACE_NAMES as TEXTS
from script import SOLAR_FLARE

WORDS = 8  # Where a skill's row has the numbers of its name and explanation.
COSTS, LEVELS = (0x71DAB0, 0x71DABC), 3  # What it needs and what it takes, at each skill level.
COST = 20
NAME = 'Solar Flare'
ABOUT = ('Press the B Button to blind every enemy on the screen for two seconds with a bright '
         'flash of light.')
# What a character does during the attack is a row of routines, counted from the row itself.
ROUTINES = 0x4DF18
BEGIN, UNUSED, EACH_FRAME, FINISH = 0, 4, 8, 12
OLD = {BEGIN: 0x1AA91, UNUSED: 0x1AAEB, EACH_FRAME: 0x1AAED, FINISH: 0x1AB3F}
NOTHING = 0x19D29  # A routine that returns at once.
CODE, CODE_SPACE = 0x1AA90, 0xCC  # Those routines, which make room for these.
# The brightness of the screen is at 0x04000050 and 0x04000054. A white flash begins on frame 12
# and fades until frame 44. An attack is a message to a character: its side, an area, a direction,
# the damage, its kind and who makes it. This sends one of the ball's kind, without damage, to
# every enemy, with all that the screen shows as its area.
FLARE = (
    # Begin: call the usual start, and remember how the screen mixes its colors.
    '10b5 0400 f3f7e4f9 2948 0088 6060 10bd'
    # Each frame: count to 44, then let the character stand again.
    'f0b5 8db0 0c00 658a 0135 6582 2c20 401b 07dc'
    '2000 0168 8a6a 5218 0021 2bf0f2ff 32e0'
    # From frame 12 on, set the brightness to half of the frames that are left.
    '0c2d 30db 4008 1d49 bf22 0a80 8880'
    # On frame 12, write the message.
    '0c2d 29d1 0125 6574 6946 3422 0020 043a 8850 fcd1'
    '0d70 0c62 207c 0875 1548 c861 0431 1548 3cc8 3cc1'
    # Hand it to each character on the map that is an enemy.
    '144f 3d68 013d 0dd4 a800 c019 4068 0168 114a 9142 f6d1'
    '4b6a 5b18 0021 6a46 2bf0c6ff efe7'
    # Play the sound.
    '0d48 0e49 4022 0023 23f028fc 0db0 f0bd'
    # Finish: put the colors back, also when a blow ends the attack early.
    '0449 4268 0a80 0022 8a80 08b5 22f080fd 08bd 00bf')
# The registers, the kind of attack, the screen's area, the characters on the map, what every enemy
# begins with, the sound player and the sound.
PLACES = 0x04000050, 0x086B80D8, 0x030019BC, 0x03001C50, 0x0804C484, 0x03003E5C, 0x08319440


def add_solar_flare(image):
    code = bytes.fromhex(FLARE) + pack('<7I', *PLACES)
    if len(code) != CODE_SPACE:
        raise ValueError('The Solar Flare does not fit')
    each_frame, finish = (CODE + bytes.fromhex(FLARE).index(bytes.fromhex(start)) + 1
                          for start in ('f0b58db0', '04494268'))
    for field, new in ((BEGIN, CODE + 1), (UNUSED, NOTHING), (EACH_FRAME, each_frame),
                       (FINISH, finish)):
        old = OLD[field]
        image.swap(ROUTINES + field, *(pack('<i', at - ROUTINES).hex() for at in (old, new)))
    image.data[CODE:CODE+CODE_SPACE] = code
    for at in COSTS:
        pack_into(f'<{LEVELS}I', image.data, at, *[COST]*LEVELS)
    name, about = unpack_from('<2H', image.data, SKILLS + SKILL_SIZE*SOLAR_FLARE + WORDS)
    for text, words in (name, NAME), (about, ABOUT):
        image.point(TEXTS + 4*text, image.put(f'{words}\0'.encode('utf-16le')))
