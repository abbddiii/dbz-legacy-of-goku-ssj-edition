"""The Spirit Bomb, which King Kai teaches as a last resort.

It takes over Vegeta's Big Bang, which nobody here can use: a ball that grows while the player
holds B, and then rolls away slowly. Goku raises his hands, the ball grows above him, and it comes
down in front of him when he throws it.
"""
from struct import pack, pack_into, unpack_from

from kaioken import SKILLS, SKILL_SIZE
from places import PLACE_NAMES as TEXTS
from rom import BASE
from script import SPIRIT_BOMB

NAME, EXPLANATION = 8, 10  # Fields of a skill's row, numbers of texts.
WORDS = {NAME: 'Spirit Bomb',
         EXPLANATION: 'Hold the B Button to borrow energy from every living thing. Let go to '
                      'throw it.  It takes a while to grow, and it moves slowly.'}
# What a skill's level decides: the energy to begin with, the energy it takes in while it grows,
# and the size and power of the ball. The second level's ball is as big as Goku.
COSTS, COST, LEVEL = 0x71DA98, 30, 1
GROWTH, BALLS, BALL_SIZE, LEVELS = 0x71DDBC, 0x76ACC0, 16, 3
POWER_FIELD, POWER = 12, 40  # The original's is a third.
POSE_AT, POSE, HANDS_UP = 0x19DCE, '1221', '0c21'
# Two frames of a pose took turns while the ball grew. Now the first one stays until he throws.
TWITCH, STILL = 0x1A836, '0021 c046'
# The ball's picture, by how long it has grown. It went back and forth between two sizes.
FLICKERS, FLICKER, GROW = (0x37692, 0x376A8), '0818', '0800'
# Where the ball starts for each way Goku faces, in pixels from his place.
STARTS, FACINGS = 0x71DD9C, 4
OVERHEAD, FALL = (8, -54), 16  # The fall in frames.
# Routines that let the ball go and that move it, and room for new ones in Gohan's Masenkoha.
LET_GO_AT, LET_GO, MOVE_AT = 0x1A866, 0x378A0, 0x376EC
SPARE_CODE = 0x1A3EC
# The routine that tells whether the ball is still on the screen. Without that the game removes it.
SEEN_AT, SEEN = 0x377AA, 0x19B7C
# In the original the ball rolled on through an enemy and exploded only against a wall.
HIT, EXPLODE = 0x37854, 0x3756E
# There the explosion was 240 times as strong as the ball. Now it is just as strong.
EXPLOSION, OLD_POWER, NEW_POWER = 0x375E4, '0b01 591a 0901 0914 4843', '4843 0014 c046 c046 c046'
# The ball is in r4. While its counter runs, move it by the step for the way it faces.
MOVE = bytes.fromhex('e36d 002b 0dd0 013b e365 217c c900 094a 8918 0a68 236a 9b18 2362 4a68 636a'
                     '9b18 6362 216a 626c 7047')
# The ball is in r0 and Goku in r5. Start the counter and show the throw.
THROW = bytes.fromhex(f'{FALL:02x}22 c265 0123 6b74 014b 1847')

# The ball is in r0. Until he throws it, say that it is on the screen. Goku still holds it, and the
# game froze when it was gone, as at the top edge of a map, where it grows above the screen.
KEEP = bytes.fromhex('4021 095c 0029 01d0 0149 0847 0120 7047')


def fall_in_front(image):
    """Move the ball's start above Goku. Return the steps that bring it to the old one."""
    steps = b''
    for n in range(FACINGS):
        at = STARTS + 8*n
        steps += pack('<2i', *((there - here)*256//FALL for there, here in
                               zip(unpack_from('<2i', image.data, at), OVERHEAD)))
        pack_into('<2i', image.data, at, *OVERHEAD)
    return image.put(steps)


def add_spirit_bomb(image):
    skill = SKILLS + SKILL_SIZE*SPIRIT_BOMB
    for field, words in WORDS.items():
        number = unpack_from('<H', image.data, skill + field)[0]
        image.point(TEXTS + 4*number, image.put(words.encode('utf-16-le') + bytes(2)))
    pack_into('<I', image.data, BALLS + BALL_SIZE*LEVEL + POWER_FIELD, POWER << 16)
    for table, size in (GROWTH, 4), (BALLS, BALL_SIZE):
        image.data[table:table+LEVELS*size] = image.data[table+LEVEL*size:][:size]*LEVELS
    image.data[COSTS:COSTS+LEVELS] = bytes([COST]*LEVELS)
    image.swap(POSE_AT, POSE, HANDS_UP)
    image.swap(TWITCH, '1107 c90f', STILL)
    for at in FLICKERS:
        image.swap(at, FLICKER, GROW)
    code = MOVE + THROW + pack('<2I', BASE + fall_in_front(image), BASE + LET_GO + 1)
    keep = SPARE_CODE + len(code)
    code += KEEP + pack('<I', BASE + SEEN + 1)
    image.data[SPARE_CODE:SPARE_CODE+len(code)] = code
    image.call(MOVE_AT, '216a 626c', SPARE_CODE)
    image.call(LET_GO_AT, '1df0 1bf8', SPARE_CODE + len(MOVE))
    image.call(SEEN_AT, 'e2f7 e7f9', keep)
    image.swap(HIT, '0220', '201c')  # The ball goes to r0.
    image.call(HIT + 2, '3c68 08f0', EXPLODE)
    image.swap(HIT + 6, '38f9', '10e7')  # Leave the routine.
    image.swap(EXPLOSION, OLD_POWER, NEW_POWER)
