"""Mark the places of this story on the map of the Earth, which R opens from the map on SELECT.

A script draws the marks as the map appears. The original's asks for its own story's flags, so it
marked places at the wrong time here, or not at all.
"""
from typing import NamedTuple

import namek
import north_road
import story
import village
from otherworld import LOOKOUT, WASTES
from script import (AND, END, EQUAL, NATIVE, PUSH, PUSH_MANY, call, flag, number, when_true)

MARKS = 0x77D0C0  # The code's pointer to that script.
UNPACKED = bytes(3)  # What comes before a script that is not compressed.
GROUP, NUMBER, MARK = 18, 19, 236  # Script commands: where Goku is, and draw a mark.


class Mark(NamedTuple):
    """A place, the engine's flag for having been there, and where it is on the map."""
    place: tuple
    visited: int
    spot: tuple
    whole_group: bool = True  # Whether it stands for all maps of its group.


EARTH = [Mark(story.ISLAND, 778, (181, 102)),
         Mark(story.HOME, 498, (170, 94)),
         Mark(village.VILLAGE, 667, (146, 58)),
         Mark(story.CRATER, 656, (150, 92), False),
         Mark(LOOKOUT, 658, (56, 67), False),
         Mark(north_road.STREET, 591, (163, 74)),
         Mark(WASTES, 448, (112, 50)),
         Mark(namek.LAB, 459, (91, 76), False)]


def draw(mark):
    """Mark a place once Goku has been there. The mark blinks while he is."""
    group, map_number = mark.place
    here = bytes([NATIVE, GROUP, PUSH, group, EQUAL])
    if not mark.whole_group:
        here += bytes([NATIVE, NUMBER, PUSH, map_number, EQUAL, AND])
    spot = bytes([PUSH_MANY, 2]) + b''.join(map(number, mark.spot))
    return when_true(flag(mark.visited), spot + here + call(MARK))


def mark_earth(image):
    image.point(MARKS, image.put(UNPACKED + b''.join(map(draw, EARTH)) + bytes([END])))
