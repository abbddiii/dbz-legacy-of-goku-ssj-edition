"""Begin a new game outside Kame House instead of on Snake Way."""
from struct import pack, unpack_from

from places import find_map
from rom import BASE
from script import (KAMEHAMEHA, NO, SCRIPT, forget_skill, heal, join_party, put_script, show_bars,
                    travel)

ISLAND = (5, 1)  # Map group and number.

# A new save plays the script array the code names here.
RETAIL_OPENING = 0x77CBF0
DOORSTEP = (396, 368)
# 20 is removed by retail too. 14 is Instant Transmission. King Kai teaches the Kamehameha.
LATER_SKILLS = 20, 14, KAMEHAMEHA
# The first chapter's name on the save screens.
CHAPTER, OLD_CHAPTER, NEW_CHAPTER = 0x5DE1C, 'Other World Saga', 'Saiyan Saga'
# The conversation that every save pad opens, and its first step's script.
SAVE_MENU, SAVE_STEP, SAVE_STEP_END = 0x77CE00, 0x77CD90, 0x77CDC4
GOALS = 0x720564  # The journal's 16-byte rows.
PAD = (0x08007387, 0x0800770D)  # The classes of a flight pad's region record.
ALWAYS = bytes([0, 1, 17])  # A condition script that always agrees.


def play_opening(image):
    script = join_party()
    for skill in LATER_SKILLS:
        script += forget_skill(skill)
    # The bars come after the warp. Shown before it, they appear over the slot menu.
    script += travel(ISLAND, *DOORSTEP) + show_bars()
    step = put_script(image, pack('<HB', 1, SCRIPT) + script)
    image.repoint(RETAIL_OPENING, image.put(pack('<II', BASE + step, 0)))


def refuse_retail_saves(image):
    """Show a Buu's Fury save as an empty slot, because its experience means other levels here.

    Saves carry an Adler-32 checksum that starts from 1. Starting from 2 rejects retail saves.
    """
    image.swap(0x3FC5A, '0124', '0224')


def rest_at_save_pads(image, also=b''):
    """Restore health before the save menu opens.

    Little else heals Goku between levels, so a save made at low health could be hopeless. Another
    script can run as well.
    """
    header, rest = image.data[SAVE_STEP:SAVE_STEP+3], image.data[SAVE_STEP+3:SAVE_STEP_END]
    if header != pack('<HB', 1, SCRIPT):
        raise ValueError('Unexpected save menu')
    image.point(SAVE_MENU, image.put(header + heal() + also + rest))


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
    rest_at_save_pads(image)
    never = image.put(NO)
    hide_first_goal(image, never)
    close_flight_pad(image, never)
    rename_chapter(image)
