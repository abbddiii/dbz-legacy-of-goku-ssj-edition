"""Fly over the whole Earth after the story, and land in the places Goku knows.

Buu's Fury has a map of the Earth to fly over freely. Its places are regions: one shows a name, and
one lands him when the player presses A. The original's lead into its own story, so all of them are
gone. The ones here only lead to maps of this story.
"""
from struct import pack
from typing import NamedTuple

from atlas import EARTH, HOME, ISLAND, LAB, LOOKOUT, TOURNAMENT_LANDING, TOWN, VILLAGE, WASTES
from flags import STORY_OVER, WON_TOURNAMENT
from namek import ARRIVAL
from places import ALWAYS, NAME_FIELD, SCRIPTS, STEPPED_ON, Place, find_map, once
from rom import BASE
from script import PLAYER, both, call, fade_out, flag, hide_bars, put_script, travel, when_true
from village import NOT_LEADING_SUE

# The classes of a region that shows a name while Goku is above it, and of one that lands him.
LABEL, ABOVE, LAND = (0x080076C5, 0x0800776D), 0x08034355, 0x08007387
CONTROLS = 0x255  # The text that names the buttons, wherever there is no place below.
EVERYWHERE = 0xFFF1, 0xFFF9, 0x2000, 0x2000
TAKE_OFF = 515  # The kind of flight that leads to the Earth.
SMALL_MAP, SCALE = (160, 0, 240, 56), 48  # On the screen, and how many steps one pixel is.
HEIGHT, SLOWLY = 96, 25  # He comes down from this far above the pad.


class Landing(NamedTuple):
    """A place on Earth: its area from above, and where Goku lands."""
    area: tuple
    spot: tuple
    pad: tuple = None  # The blue pad of the map, which lies around that spot.
    when: int = ALWAYS


# The original's areas and pads, except for Capsule Corporation, which is a room, and the
# wastelands, which it has beside the Lookout and only for a while.
LANDINGS = {
    ISLAND: Landing((2833, 1633, 2944, 1744), (136, 136), (113, 121, 160, 152)),
    HOME: Landing((2632, 1465, 2712, 1536), (184, 384), (161, 369, 208, 400)),
    VILLAGE: Landing((2161, 857, 2232, 928), (392, 632), (369, 617, 416, 648)),
    TOWN: Landing((2441, 1020, 2616, 1200), (32, 160), (9, 145, 56, 176)),
    WASTES: Landing((1744, 752, 1840, 848), (152, 224), (129, 209, 176, 240)),
    LAB: Landing((1137, 1113, 1312, 1296), ARRIVAL),
    LOOKOUT: Landing((593, 1025, 704, 1128), (312, 560), (289, 545, 336, 576)),
    TOURNAMENT_LANDING: Landing((1953, 2041, 2096, 2200), (232, 336), (209, 321, 256, 352),
                                once(WON_TOURNAMENT))}


def take_off(here):
    """Rise from this place, high above the Earth."""
    left, top, right, bottom = LANDINGS[here].area
    return call(183, TAKE_OFF, (left + right)//2, (top + bottom)//2)


def mark(landing):
    """Mark a place on the small map."""
    left, top, right, bottom = landing.area
    spot = SMALL_MAP[0] + (left + right)//2//SCALE, (top + bottom)//2//SCALE - 3
    if landing.when == ALWAYS:
        return call(159, *spot)
    return when_true(flag(landing.when & 0xFFFF), call(159, *spot))


def come_down(place, x, y):
    """Fade to the air above a pad, and sink onto it."""
    return (fade_out() + call(119, *place, 0, x, y - HEIGHT)
            + call(107, max(x - 112, 0), y - HEIGHT + 8, 500) + call(121, 30) + call(136, 20)
            + call(69, PLAYER, x, y, SLOWLY) + call(51, 0) + call(47))


def open_earth(image, text):
    earth = Place(image, text, EARTH)
    # Everyone in the air belongs to the original's story.
    earth.people, earth.regions = [], []

    def label(name, area, when):
        earth.regions.append((when, BASE + image.put(pack('<2I4HI', *LABEL, *area, name))))

    for place, (area, spot, pad, when) in LANDINGS.items():
        steps = come_down(place, *spot) if pad else travel(place, *spot)
        script = earth.rule(steps)
        earth.regions.append((when, BASE + image.put(pack('<2I4HI', LAND, ABOVE, *area, script))))
        label(image.word(find_map(image, place) + NAME_FIELD), area, when)
    label(CONTROLS, EVERYWHERE, ALWAYS)
    # The original's script marks the goals of its own story.
    image.point(earth.at + SCRIPTS, put_script(image, hide_bars() + call(160, *SMALL_MAP)
                                               + b''.join(map(mark, LANDINGS.values()))))
    earth.save()


def add_earth(image, text):
    open_earth(image, text)
    for here, landing in LANDINGS.items():
        if landing.pad:
            place = Place(image, text, here)
            # Sue would be left behind.
            place.region([take_off(here)], both(flag(STORY_OVER), NOT_LEADING_SUE), STEPPED_ON,
                         landing.pad)
            place.save()
