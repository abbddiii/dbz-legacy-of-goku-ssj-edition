"""Let the player fly Goku over water, as in the original.

Two quick taps of R take off and one lands. The game keeps a second grid of walls for shots, which
is open over water, and Goku follows that one in the air. Moving costs energy and hovering is
free. When the energy runs out over water, or a scene starts there, he flies back to where he took
off.
"""
from struct import pack, unpack_from

from rom import BASE

# Goku's action is an object of a few words that begins with a row of routines, counted from the
# row itself: begin, animate, each frame, finish, and 15 more. The new row is mostly the one for
# blocking, and animates like the one for walking.
BLOCKING, WALKING, ROUTINES = 0x4C744, 0x4C3A8, 19
ANIMATE, EACH_FRAME, FINISH = 1, 2, 3
BLOCK, FORGET = 0x12B91, 0x3D63D
SIZES, SIZE = (0x13052, 0x131E6), 0x18  # Where the game makes room for that object.
CODE = bytes.fromhex(
    # Begin to block. The game notes the last direction pressed and when, to tell when Goku runs.
    # R goes there too. A second R within 20 frames takes off, if the map is on the list and Goku
    # has energy left. The object then remembers his place.
    'f0b504000d00714e36688827bf007f19388a7969012212023a827e61711a90421ed114291cd26a480088'
    '71490a88002a16d002318242f9d100f018f810dd00203882a0606061032060606a482060803f38687968'
    'e060216128000f21604b02e020002900614b00f00df8f0bd'
    # Look up his energy, call one of his own routines, and ask whether a place is open.
    '00b5802300f004f81a22815e002900bd2a68d3589b182800184706b53168091200917168091201916946'
    '321f524bfff7f3ff002806bdc046'
    # Each frame: come down if a scene starts. Otherwise read the buttons, and land on open ground.
    'f0b504000d00d026760076196069002813d14748006800286cdc8423fff7dcff47888088400a25d34248'
    'fff7daff21d000212823fff7d0fff0bd'
    # On the way back: press the directions that lead to where he took off.
    '002702231b02e0683168421a9a4201dd103704e0d21801d5203700e0306020697168421a9a4201dd8037'
    '04e0d21801d5403700e07060002fddd0'
    # Move two pixels each way that is pressed, turn, and count the energy. Without any, or for a
    # scene, land or go back.
    '3806000f42d0002001b4022212020021b80902d3891a012003e0780905d3110002200090300000f032f8'
    '022212020021f80902d3891a032003e0380a07d311000620009a12180092301d00f020f801bc80001c49'
    '4018297c405c28746069002814d1a0680130a0600f210840aad1fff771ff0121164bfff779fffff76bff'
    'a1dc0f48fff774ff99d1012060619ae7'
    # One step, taken back if the way is closed.
    '03b50268521802606069002809d108480430fff765ff04d1009801990268521a026003bdc046')
FLY = CODE.index(bytes.fromhex('f0b504000d00d026'))
# The clock, the map, whether people talk, the grids of the map, which way Goku turns, then
# routines that choose his pose, ask whether a place is open, and take energy.
PLACES = (0x03000F94, 0x0300197C, 0x03000F98, 0x030019A4, 0x083C348C, 0x0800ECDB, 0x080097C3,
          0x08013505, BASE + BLOCK)


def add_flying(image, maps):
    """Allow flying on some maps. Return what marks Goku as in the air.

    Leave out maps where a wall holds the story together, because shots cross those walls.
    """
    def routines(row):
        return [row + at for at in unpack_from(f'<{ROUTINES}i', image.data, row)]

    listed = image.put(b''.join(bytes(key) for key in maps) + bytes(2))
    code = image.free
    row = code + len(CODE) + 4*len(PLACES) + 8
    flying = routines(BLOCKING)
    flying[ANIMATE] = routines(WALKING)[ANIMATE]
    flying[EACH_FRAME], flying[FINISH] = code + FLY + 1, FORGET
    image.put(CODE + pack(f'<{len(PLACES) + 2}I', *PLACES, BASE + listed, BASE + row)
              + pack(f'<{ROUTINES}i', *(at - row for at in flying)))
    image.swap(BLOCKING, *(pack('<i', at - BLOCKING).hex() for at in (BLOCK, code + 1)))
    for at in SIZES:
        image.swap(at, '0c20', bytes((SIZE, 0x20)).hex())
    return BASE + row
