"""Let the player fly Goku over water, as in the original.

Two quick taps of R take off and one lands. Each map where he can fly has a grid of open air, made
by open_air() in tools/maps.py. Moving costs energy and hovering is free. When the energy runs out
over water, or a scene starts there, he flies back to where he took off. Each flight starts with
all his energy, and landing gives him back what he had. So he can always leave an island again. The
Kaio-ken lasts until he lands, because changing back would drop him into the water.
"""
from struct import pack, unpack_from
from typing import NamedTuple

from flags import LEARNED_TO_FLY
from kaioken import GOKU_RECORD
from maps import open_air
from places import Place
from rom import BASE

# Goku's action is an object of a few words that begins with a row of routines, counted from the
# row itself: begin, animate, each frame, finish, and 15 more. The new row is mostly the one for
# blocking, and animates like the one for walking.
BLOCKING, WALKING, ROUTINES = 0x4C744, 0x4C3A8, 19
ANIMATE, EACH_FRAME, FINISH = 1, 2, 3
BLOCK, FORGET = 0x12B91, 0x0803D63D
SIZES, SIZE = (0x13052, 0x131E6), 0x20  # Where the game makes room for that object.
CODE = bytes.fromhex(
    # Begin to block. The game notes the last direction pressed and when, to tell when Goku runs.
    # R goes there too. A second R within 20 frames takes off, if the map is on the list, its flag
    # is up and the air is open where he stands. The object then remembers his place, the open air
    # and his energy, and he gets all his energy for the flight.
    'f0b504000d007d4e36688827bf007f19388a7969012212023a827e61711a90422dd114292bd276480088'
    '7d490c310a88002a24d08242f9d14a6812784b881a42f4d0a039a1613e00803e080000f02af815d000f0'
    '1af8828b4283e16100203882a0606061032060606e482060803f38687968e060216128000f21654b02e0'
    '20002900664b00f00df8f0bd'
    # Look up his energy, call one of his own routines, and ask whether a place is open.
    '00b5802300f004f81a22815e002900bd2a68d3589b182800184706b53168091200917168091201916946'
    '321f574bfff7f3ff002806bd'
    # Each frame: come down if a scene starts. Otherwise read the buttons, and land on open ground.
    'f0b504000d00d026760076196069002813d14c48006800286cdc8423fff7ddff47888088400a25d34748'
    'fff7dbff21d000212823fff7d1fff0bd'
    # On the way back: press the directions that lead to where he took off.
    '002702231b02e0683168421a9a4201dd103704e0d21801d5203700e0306020697168421a9a4201dd8037'
    '04e0d21801d5403700e07060002fddd0'
    # Move two pixels each way that is pressed, turn, and count the energy. Without any, or for a
    # scene, land or go back.
    '3806000f42d0002001b4022212020021b80902d3891a012003e0780905d3110002200090300000f032f8'
    '022212020021f80902d3891a032003e0380a07d311000620009a12180092301d00f020f801bc80002149'
    '4018297c405c28746069002814d1a0680130a0600f210840aad1fff772ff01211b4bfff77afffff76cff'
    'a1dc1448fff775ff99d1012060619ae7'
    # One step, taken back if the way is closed.
    '03b50268521802606069002808d1a069fff767ff04d1009801990268521a026003bd'
    # End the flight: give him the energy he had before it, and forget the object.
    '30b504000d00fff74effe169418320000c4bfff754ff30bd')
FLY, END = (CODE.index(bytes.fromhex(start)) for start in ('f0b504000d00d026', '30b504000d00'))
# Before each frame: while Goku is transformed, never let his meter run out.
HOLD = bytes.fromhex('054b1a78002a04d05a89012a01d802225a81024b18470000')
LOOK = GOKU_RECORD + 0x14  # The meter follows 10 bytes later.
# The clock, the map, whether people talk, the grids of the map, which way Goku turns, then
# routines that choose his pose, ask whether a place is open, and take energy.
PLACES = (0x03000F94, 0x0300197C, 0x03000F98, 0x030019A4, 0x083C348C, 0x0800ECDB, 0x080097C3,
          0x08013505, BASE + BLOCK)


SAVE_FLAGS = 0x03001068 + 0x55
ENTRY = 12


class Sky(NamedTuple):
    """A map where Goku can fly once a flag is up. A map can have several, best first."""
    key: tuple
    flag: int
    air: int  # Where its grid of open air is.


def plain_sky(image, text, key):
    """The open air over one of this game's own maps."""
    return Sky(key, LEARNED_TO_FLY, open_air(image, Place(image, text, key)))


def add_flying(image, skies):
    """Allow flying on some maps. Return what marks Goku as in the air."""
    def routines(row):
        return [row + at for at in unpack_from(f'<{ROUTINES}i', image.data, row)]

    listed = image.put(b''.join(
        pack('<2BH2I', *sky.key, 1 << (sky.flag & 7), SAVE_FLAGS + (sky.flag >> 3), BASE + sky.air)
        for sky in skies) + bytes(2))
    code = image.free + len(HOLD) + 8
    hold = image.put(HOLD + pack('<2I', LOOK, BASE + code + FLY + 1))
    row = code + len(CODE) + 4*len(PLACES) + 12
    flying = routines(BLOCKING)
    flying[ANIMATE] = routines(WALKING)[ANIMATE]
    flying[EACH_FRAME], flying[FINISH] = hold + 1, code + END + 1
    # The search steps to an entry before it looks at it.
    image.put(CODE + pack(f'<{len(PLACES) + 3}I', *PLACES, BASE + listed - ENTRY, BASE + row,
                          FORGET) + pack(f'<{ROUTINES}i', *(at - row for at in flying)))
    image.swap(BLOCKING, *(pack('<i', at - BLOCKING).hex() for at in (BLOCK, code + 1)))
    for at in SIZES:
        image.swap(at, '0c20', bytes((SIZE, 0x20)).hex())
    return BASE + row
