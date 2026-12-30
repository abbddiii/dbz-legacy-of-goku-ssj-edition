"""Begin a new game outside Kame House instead of on Snake Way."""
from struct import pack, unpack_from

from cast import ISLAND, find_map
from rom import BASE

# A new save plays the script array the code names here.
RETAIL_OPENING = 0x77CBF0
DOORSTEP = (396, 368)
# Native slots seen in the retail opening. Skills are removed by number.
JOIN, REMOVE_SKILL, SHOW_HUD, WARP = 151, 165, 47, 118
LATER_SKILLS = (20, 14)  # 20 is removed by retail too. 14 is Instant Transmission.
# The first chapter's name on the save screens.
CHAPTER, OLD_CHAPTER, NEW_CHAPTER = 0x5DE1C, 'Other World Saga', 'Saiyan Saga'
GOALS = 0x720564  # The journal's 16-byte rows.
PAD = (0x08007387, 0x0800770D)  # The classes of a flight pad's region record.
NEVER, ALWAYS = bytes([0, 0, 17]), bytes([0, 1, 17])  # Condition scripts.


def number(value):
    """Encode one nonnegative push_many operand, sign in the low bit."""
    value <<= 1
    out = [value & 127]
    while value := value >> 7:
        out.append(128 | value & 127)
    return bytes(reversed(out))


def call(native, *args):
    return bytes([29, len(args)]) + b''.join(map(number, args)) + bytes([2, native])


def play_opening(image):
    # Next step 1, which is the null end of the array, then kind 0 for a script.
    script = bytes([1, 0, 0]) + call(JOIN, 0)
    for skill in LATER_SKILLS:
        script += call(REMOVE_SKILL, 0, skill)
    # The bars come after the warp. Shown before it, they appear over the slot menu.
    script += call(WARP, *ISLAND, 0, *DOORSTEP) + bytes([2, SHOW_HUD, 17])
    step = image.put(script)
    image.repoint(RETAIL_OPENING, image.put(pack('<II', BASE + step, 0)))


def refuse_retail_saves(image):
    """Show a Buu's Fury save as an empty slot, because its experience means other levels here.

    Saves carry an Adler-32 checksum that starts from 1. Starting from 2 rejects retail saves.
    """
    image.swap(0x3FC5A, '0124', '0224')


def hide_first_goal(image, never):
    """Take King Yemma's castle out of a new game's journal.

    A row is a text number and three scripts. The last one says whether to show the goal.
    """
    if image.data[image.follow(GOALS + 12):][:3] != ALWAYS:
        raise ValueError('Unexpected journal row')
    image.point(GOALS + 12, never)


def close_flight_pad(image, never):
    """Stop the island's pad from flying Goku into the retail story's world map."""
    # A map's regions are pairs of a condition and a record. The pad is the first.
    regions = image.follow(find_map(image, ISLAND) + 16)
    if image.word(regions) or unpack_from('<2I', image.data, image.follow(regions + 4)) != PAD:
        raise ValueError('Unexpected island regions')
    image.point(regions, never)


def rename_chapter(image):
    old, new = (name.encode('utf-16le') for name in (OLD_CHAPTER, NEW_CHAPTER))
    image.swap(CHAPTER, old.hex(), new.ljust(len(old), b'\0').hex())


def add_opening(image):
    play_opening(image)
    refuse_retail_saves(image)
    never = image.put(NEVER)
    hide_first_goal(image, never)
    close_flight_pad(image, never)
    rename_chapter(image)
