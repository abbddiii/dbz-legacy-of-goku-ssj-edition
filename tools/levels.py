"""Start the engine at level 1 instead of 50, with Goku's stats from Legacy of Goku II."""
from struct import pack, pack_into, unpack_from

# Buu's Fury counts experience from level 50. Its 151 thresholds follow the save pointer word.
SAVE_WORD, LATE_LEVELS, FIRST_LEVEL = 0x6B7080, 0x6B7084, 50
# Party defaults: level, HP, EP, four stats and the appearance. Appearance 2 has a halo.
GOKU, HALO, LIVING = 0x6FDA4C, 2, 0
# Legacy II: six 28-byte party defaults, Goku fifth, and thresholds for levels 1 to 50.
LOG2_GOKU, LOG2_LEVELS = 0x1D9548 + 4*28, 0x1D9834
# Legacy II has no speed stat, so keep Goku's Buu's Fury value. Its 20 energy would never
# recover here, because this engine rounds recovery down to 0 at 30. At 40 it works.
ENERGY, SPEED = 40, 50
STAT_ROOM = 10


def start_at_level_one(image, alfe):
    """Give levels 1 to 200 one experience table and let the engine use all of it."""
    early = unpack_from('<50I', alfe, LOG2_LEVELS)
    if early[0] or any(a >= b for a, b in zip(early, early[1:])):
        raise ValueError('Unexpected experience table')
    # Legacy II ends at level 50. Every later level costs as much as that one did. The Buu's Fury
    # curve starts over there, so its next levels would come after almost every fight.
    step = early[-1] - early[-2]
    table = early + tuple(early[-1] + step*n for n in range(1, 151))
    # Keep the save pointer word just below the table, where two routines look for it.
    word = image.put(image.data[SAVE_WORD:SAVE_WORD+4] + pack('<200I', *table))
    image.repoint(SAVE_WORD, word)
    image.repoint(LATE_LEVELS, word + 4*FIRST_LEVEL)  # Lookups index from level 50.
    image.swap(0x13378, '3228', '0128')  # Lowest level with a threshold: cmp r0, #1.
    image.swap(0x13414, '322a', '012a')
    image.swap(0x1378A, '043b', 'c83b')  # Fusion: back from level 50 to the save word.
    image.swap(0x13A0E, '0432', 'c832')  # Award: save word forward to level 50.
    # Level lookup. Search 200 entries from level 1 instead of 151 from level 50.
    search = image.data[0x135DC:0x13604]
    image.swap(0x135D6, '00219622' '0d4d', '0e4d' 'c43d' '0021')
    image.data[0x135DC:0x135DE] = bytes.fromhex('c722')
    image.data[0x135DE:0x13606] = search
    image.swap(0x135F0, '0cd9', '0bd9')  # The exact-match exit is now two bytes nearer.
    image.swap(0x1360A, '3230', '0130')


def set_goku(image, alfe):
    if image.data[GOKU + 10] != HALO:
        raise ValueError('Unexpected party defaults')
    _, hp, _, _, _, _, *stats = unpack_from('<4H2B3H', alfe, LOG2_GOKU)
    pack_into('<BxHH5B', image.data, GOKU, 1, hp, ENERGY, *(n >> 8 for n in stats), SPEED,
              LIVING)


def allow_missing_skills(image):
    """Answer 255 for the upgrade level of a skill Goku lacks, instead of halting the game.

    The level-up script asks about Instant Transmission whenever Goku gains a level. A high
    answer reads as already upgraded, so the script skips it.
    """
    image.swap(0x13BEE, 'ff22' '8e32', 'ff20' '10bd')


def allow_early_stat_points(image):
    """Let each stat reach the level plus STAT_ROOM.

    The status screen stops a stat at the character's level. Goku starts above that, so he
    could not spend his first points until level 6.
    """
    # The game reads the unspent points twice here. Dropping one read makes room to add.
    image.swap(0x15866, '2968' '8842' '08dd' '2069' '0028' '05dd' '0131' '2960' '2069',
               f'{STAT_ROOM:02x}30' '2968' '8842' '07dd' '2069' '0028' '04dd' '0131' '2960')


def add_levels(image, alfe):
    start_at_level_one(image, alfe)
    set_goku(image, alfe)
    allow_missing_skills(image)
    allow_early_stat_points(image)
