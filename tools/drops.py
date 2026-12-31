"""Keep Buu's Fury's own gear out of what enemies leave behind.

A beaten enemy runs one script of the original with two numbers, how good its things are and a
piece of gear that only it has. That script rolls dice for Zenie, for food and, more rarely, for
shirts, armor and charms, which Legacy of Goku doesn't have. Now they always leave Zenie or food.
Saves that already hold such a piece keep it.
"""
from enemies import RADITZ_TYPE, ZOMBIE_TYPE
from places import ENEMY_SIZE, ENEMY_TYPES
from rom import BASE
from script import END, NATIVE, PUSH

SCRIPTS = 0x79B704  # The original's scripts by number. Each has a pointer to its bytes.
UNPACKED = 3  # Bytes before a script that is not compressed.
DROP, DROP_GEAR = 497, 496
OWN_GEAR = 0x11C  # Where the first of them rolls for the piece that only this enemy has.
PERCENT = 26  # A script command. It answers yes in as many of 100 cases as it is told.
LEFT = 24  # Where an enemy type's row has the script for what it leaves.


def script(image, number):
    return image.follow(image.follow(SCRIPTS + 4*number)) + UNPACKED


def remove_gear(image):
    # When no piece comes of it, the first script goes on to Zenie or food by itself.
    image.data[script(image, DROP_GEAR)] = END
    roll = script(image, DROP) + OWN_GEAR
    if image.data[roll:roll+4] != bytes([PUSH, 5, NATIVE, PERCENT]):
        raise ValueError('The script for drops is not where it should be')
    image.data[roll + 1] = 0
    # The dead would leave Hercule-ade, and Goku has yet to hear of Hercule.
    rows = [ENEMY_TYPES + ENEMY_SIZE*kind + LEFT for kind in (ZOMBIE_TYPE, RADITZ_TYPE)]
    image.point(rows[0], image.follow(rows[1]))
