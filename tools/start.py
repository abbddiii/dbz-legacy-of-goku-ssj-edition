"""Start a new game as a level 1 living Goku outside Kame House, on top of the faces proof.

Goku's stats and the experience needed for levels 1 to 50 are read from the owner's
Legacy of Goku II ZIP at build time.
"""
import sys
from hashlib import sha256
from pathlib import Path
from struct import pack, pack_into, unpack_from
from zipfile import ZipFile

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'vendor/postboy-advance'))
from tools.webfoot.formats import bps

FACES = '7d5359b163e0249f25611b68f099739d820fd77f890b2e2ee0e6fdd3e7a9dc78'
CLEAN = '940ad5f01db4465b8877dfe739510cbf34f4ea3d390f3df13519808bc36f059e'
BASE = 0x08000000
# The new-save branch at 0x5C44 clears the save, then plays the script array named here.
INTRO_POOL, INTRO = 0x5DEC, 0x0877CBF0
# Nine 18-byte party defaults. Byte 10 is the appearance. Goku 2 has a halo, 0 does not.
GOKU_DEFAULTS, HALO, LIVING = 0x6FDA4C, 2, 0
SPACE = 0x930000
ISLAND_ROW, ISLAND, DOORSTEP = 452, (0x20, 1), (396, 368)
# Native slots seen in the retail opening. Skills are removed by number.
JOIN, REMOVE_SKILL, SHOW_HUD, WARP = 151, 165, 47, 118
LATER_SKILLS = (20, 14)  # 20 is removed by retail too. 14 is Instant Transmission.

# Buu's Fury counts experience from level 50. Its 151 thresholds follow the save pointer word.
SAVE_WORD, RETAIL_XP, FIRST = 0x6B7080, 0x6B7084, 50
XP_SPACE = 0x930800
# Legacy II: six 28-byte party defaults, Goku fifth, and thresholds for levels 1 to 50.
ALFE = '6e6c370c339ec9171cb1956adf837a0d342a197f78964882ef46c3086656ff75'
ALFE_GOKU, ALFE_XP = 0x1D9548 + 4*28, 0x1D9834
# Legacy II has no speed stat, so keep Goku's Buu's Fury value. Its 20 energy would never
# recover here, because this engine rounds recovery down to 0 at 30. At 40 it works.
ENERGY, SPEED = 40, 50
STAT_ROOM = 10
# Journal goals are 16-byte rows.
GOALS = 0x720564
# The first chapter's name on the save screens.
CHAPTER, OLD_CHAPTER, NEW_CHAPTER = 0x5DE1C, 'Other World Saga', 'Saiyan Saga'


def number(value):
    """Encode one nonnegative push_many operand, sign in the low bit."""
    value <<= 1
    out = [value & 127]
    while value := value >> 7:
        out.append(128 | value & 127)
    return bytes(reversed(out))


def call(native, *args):
    return bytes([29, len(args)]) + b''.join(map(number, args)) + bytes([2, native])


def opening():
    # Next step 1, which is the null end of the array, then kind 0 for a script.
    script = bytes([1, 0, 0]) + call(JOIN, 0)
    for skill in LATER_SKILLS:
        script += call(REMOVE_SKILL, 0, skill)
    # The bars come after the warp. Shown before it, they appear over the slot menu.
    script += call(WARP, *ISLAND, 0, *DOORSTEP) + bytes([2, SHOW_HUD, 17])
    return pack('<II', BASE + SPACE + 8, 0) + script + bytes(-len(script) % 4)


def read_alfe():
    for path in (root / 'roms').glob('*.zip'):
        with ZipFile(path) as archive:
            for entry in archive.infolist():
                if entry.file_size == 8388608:
                    raw = archive.read(entry)
                    if sha256(raw).hexdigest() == ALFE:
                        return raw
    raise ValueError('Expected the verified ALFE zip in roms/')


def swap(image, at, old, new):
    old, new = bytes.fromhex(old), bytes.fromhex(new)
    if image[at:at+len(old)] != old or len(old) != len(new):
        raise ValueError(f'Unexpected code at {at:#x}')
    image[at:at+len(new)] = new


def level_from_one(image, alfe):
    """Give levels 1 to 200 one experience table and let the engine start at level 1."""
    early = unpack_from('<50I', alfe, ALFE_XP)
    late = unpack_from('<151I', image, RETAIL_XP)
    # Legacy II ends at the level where Buu's Fury begins, so the curves join there.
    table = early + tuple(early[-1] + n for n in late[1:])
    if early[0] or late[0] or any(a >= b for a, b in zip(table, table[1:])):
        raise ValueError('Unexpected experience tables')
    # Keep the save pointer word just below the table, where two routines look for it.
    block = image[SAVE_WORD:SAVE_WORD+4] + pack('<200I', *table)
    if image[XP_SPACE:XP_SPACE+len(block)] != b'\xff' * len(block):
        raise ValueError('Occupied experience table space')
    image[XP_SPACE:XP_SPACE+len(block)] = block
    level_1 = BASE + XP_SPACE + 4
    level_50 = level_1 + 4*(FIRST - 1)  # Existing lookups index from level 50.
    for pool, old, new in ((0x13610, RETAIL_XP, level_50), (0x13908, RETAIL_XP, level_50),
                           (0x13BA0, SAVE_WORD, level_1 - 4)):
        if unpack_from('<I', image, pool)[0] != BASE + old:
            raise ValueError('Unexpected experience table reference')
        pack_into('<I', image, pool, new)
    swap(image, 0x13378, '3228', '0128')  # Lowest level with a threshold: cmp r0, #1.
    swap(image, 0x13414, '322a', '012a')
    swap(image, 0x1378A, '043b', 'c83b')  # Fusion: back from level 50 to the save word.
    swap(image, 0x13A0E, '0432', 'c832')  # Award: save word forward to level 50.
    # Level lookup. Search 200 entries from level 1 instead of 151 from level 50.
    search = image[0x135DC:0x13604]
    swap(image, 0x135D6, '00219622' '0d4d', '0e4d' 'c43d' '0021')
    image[0x135DC:0x135DE] = bytes.fromhex('c722')
    image[0x135DE:0x13606] = search
    swap(image, 0x135F0, '0cd9', '0bd9')  # The exact-match exit is now two bytes nearer.
    swap(image, 0x1360A, '3230', '0130')


def allow_missing_skills(image):
    """Answer 255 for the upgrade level of a skill Goku lacks, instead of halting the game.

    The level-up script asks about Instant Transmission whenever Goku gains a level. A high
    answer reads as already upgraded, so the script skips it.
    """
    swap(image, 0x13BEE, 'ff22' '8e32', 'ff20' '10bd')


def allow_early_stat_points(image):
    """Let each stat reach the level plus STAT_ROOM.

    The status screen stops a stat at the character's level. Goku starts above that, so he
    could not spend his first points until level 6.
    """
    # The game reads the unspent points twice here. Dropping one read makes room to add.
    swap(image, 0x15866, '2968' '8842' '08dd' '2069' '0028' '05dd' '0131' '2960' '2069',
         f'{STAT_ROOM:02x}30' '2968' '8842' '07dd' '2069' '0028' '04dd' '0131' '2960')


def refuse_retail_saves(image):
    """Show a Buu's Fury save as an empty slot, because its experience means other levels here.

    Saves carry an Adler-32 checksum that starts from 1. Starting from 2 rejects retail saves.
    """
    swap(image, 0x3FC5A, '0124', '0224')


def clear_first_goal(image):
    """Hide the retail journal's first goal, King Yemma's castle.

    A journal row is a text number and three scripts. The last one says whether to show it,
    and always answers 1 here. The first always answers 0.
    """
    never, _, always = unpack_from('<3I', image, GOALS + 4)
    if image[never-BASE:never-BASE+3] != bytes([0, 0, 17]) \
            or image[always-BASE:always-BASE+3] != bytes([0, 1, 17]):
        raise ValueError('Unexpected journal row')
    pack_into('<I', image, GOALS + 12, never)


def rename_chapter(image):
    old, new = (name.encode('utf-16le') for name in (OLD_CHAPTER, NEW_CHAPTER))
    swap(image, CHAPTER, old.hex(), new.ljust(len(old), b'\0').hex())


def build(parent, alfe):
    if sha256(parent).hexdigest() != FACES:
        raise ValueError('Expected the verified faces build')
    maps = unpack_from('<I', parent, 0x8A58)[0] - BASE
    block = opening()
    if (unpack_from('<I', parent, INTRO_POOL)[0] != INTRO
            or parent[GOKU_DEFAULTS + 10] != HALO
            or tuple(parent[maps + 56*ISLAND_ROW:][:2]) != ISLAND):
        raise ValueError('Unexpected new-game layout')
    if parent[SPACE:SPACE+len(block)] != b'\xff' * len(block):
        raise ValueError('Occupied opening script space')
    image = bytearray(parent)
    image[SPACE:SPACE+len(block)] = block
    pack_into('<I', image, INTRO_POOL, BASE + SPACE)
    level_from_one(image, alfe)
    allow_missing_skills(image)
    allow_early_stat_points(image)
    refuse_retail_saves(image)
    clear_first_goal(image)
    rename_chapter(image)
    _, max_hp, _, _, _, _, *stats = unpack_from('<4H2B3H', alfe, ALFE_GOKU)
    pack_into('<BxHH4B', image, GOKU_DEFAULTS, 1, max_hp, ENERGY,
              *(n >> 8 for n in stats), SPEED)
    image[GOKU_DEFAULTS + 10] = LIVING
    return bytes(image)


if __name__ == '__main__':
    out = root / 'build'
    base = (root / 'local/base.gba').read_bytes()
    if sha256(base).hexdigest() != CLEAN:
        raise ValueError('Expected the clean BG3E input')
    target = build((out / 'faces.gba').read_bytes(), read_alfe())
    patch = bps.encode(base, target)
    if bps.apply(base, patch) != target:
        raise ValueError('BPS round trip failed')
    for suffix, data in [('gba', target), ('bps', patch)]:
        (out / f'start.{suffix}').write_bytes(data)
        print(suffix, len(data), sha256(data).hexdigest())
