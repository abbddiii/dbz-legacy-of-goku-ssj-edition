"""Goku gets faster three times in the story and once in a side quest, as in The Legacy of Goku.

The engine has a fourth stat for that, which this game otherwise leaves alone. Walking, dashing
and flying all go by it from the next map on.
"""
from struct import pack

from flags import HOME_AGAIN, TEMPLE_DONE, TRAINED
from levels import SPEED
from script import COMMANDS, FANFARE, Say, When, call, flag, play_sound, when_true

SPEED_UP = 174  # A command that starts a countdown in Buu's Fury. Nothing here has one.
STAT = 0x3001560 + 0x2B  # In Goku's record.
STEP = 5  # 7% of his first speed. The original's steps are 6%.
MOST = SPEED + 4*STEP  # Four times, as in the original.


def add_speed_command(image):
    """Make a script command that makes Goku a step faster, unless he is as fast as its operand.

    It leaves in its place whether it did.
    """
    code = bytes.fromhex('0168 8900 0918 0868'  # Load the operand into r0, and its place into r1.
                         '054a 1378 8342 03d2 0533 1370 0120 00e0 0020 0860 7047 c046')
    image.point(COMMANDS + 4*SPEED_UP, image.put(code + pack('<I', STAT)) + 1)


def faster():
    """Steps that make Goku faster, and say so. In a second playthrough he may be fast already."""
    return [When(call(SPEED_UP, MOST), play_sound(FANFARE), Say(0, 'Goku is faster now!'))]


def catch_up():
    """A script for save pads. In an older build, nothing made Goku faster.

    The step for the old man by the river is not made up for, because it isn't part of the story.
    """
    return b''.join(when_true(flag(done), when_true(call(SPEED_UP, SPEED + STEP*steps), b''))
                    for steps, done in enumerate((TRAINED, TEMPLE_DONE, HOME_AGAIN), 1))
