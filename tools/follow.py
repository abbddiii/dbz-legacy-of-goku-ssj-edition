"""People who walk behind Goku.

Someone who follows takes the very steps that Goku took a moment earlier, so nothing can stop him
on the way: no corner, no ledge and no other person. He never stands in Goku's way either.

To use it, give Place.person the behavior that `follow` returns. He stands still until the flag is
up. From then on he follows, and pressing A does not reach him any more. On a map that loads with
the flag up he starts where Goku does. Place.follower() puts him on every other map that Goku can
lead him to, and its `when` says how long he is there. script.walk() can't move him meanwhile.
"""
from struct import pack

from rom import BASE

# He is 16 steps behind, as the code below says. Goku makes one of about 1.4 pixels in each frame.
# A behavior is an object with a table of routines, counted from the table itself. These are the
# table of someone who always turns to Goku, and the place of its routine for each frame.
TURN_TO_GOKU, TABLE_SIZE, EACH_FRAME = 0x4B338, 16, 8
# The object holds that table, the record, a state and the trail. Each step of the trail is a spot
# and the way Goku faced. The state is 1 while he waits and 2 once he follows.
FOLLOW = (
    # Begin: make room for the state and the trail, and remember the record.
    '70b5 0400 cc20 374b 00f0 6bf8 3c49 0022 02c0 0460 4260 0438 70bd c046'
    # Each frame: do nothing until the record's flag is up.
    'f0b5 0400 0d00 314e 3668 002e 59d0 a068 0228 33d0 2e48 0068 6168 4968 2d4b 00f0'
    '52f8 0028 02d1 0120 a060 4ae0'
    # Then free the ground they stand on and forget their conversation.
    '2800 2a4b 00f0 49f8 1d20 0001 0021 2950 0d27 7f01 2800 a268 002a 00d1 3000 c019'
    # Fill the trail with steps from here to Goku, or from Goku if the flag was up already.
    '06c8 e819 06c0 f019 88c8 5b1a 1b11 9c46 bf1a 3f11 be46 337c a068 4340 2000 0c30'
    '1027 0ec0 6144 7244 013f fad1 0220 a060'
    # Stand while Goku is where the trail ends.
    '0d27 7f01 f019 06c8 337c 2600 c036 3068 8842 04d1 7068 9042 01d1 114b 0fe0'
    # Otherwise take the trail's first place, move the others up and put Goku's at the end.
    '0eb4 2000 0c30 0600 0ec8 2b74 eb19 06c3 0f27 0ec8 0ec6 013f fbd1 0ebc 0ec6 094b'
    # Show them walking or standing.
    '2000 2900 00f0 02f8 0020 f0bd 1847')
BEGIN, FOLLOW_AT = 1, 0x1D  # Where the two routines start. Odd means Thumb.
# Make an object, the player, the save flags, look one up, free the ground someone stands on, and
# show someone standing or walking.
PLACES = (0x0803D5B9, 0x03001C34, 0x08054FD0, 0x08004365, 0x08017DCB, 0x0800A46D, 0x0800A447)


def follow(image, *flags):
    """Return a behavior for each flag: whoever has it follows Goku once that flag is up."""
    table = image.put(image.data[TURN_TO_GOKU:TURN_TO_GOKU+TABLE_SIZE])
    code = image.put(bytes.fromhex(FOLLOW) + pack('<8I', *PLACES, BASE + table))
    for field in range(0, TABLE_SIZE, 4):
        routine = TURN_TO_GOKU + image.word(TURN_TO_GOKU + field)
        if field == EACH_FRAME:
            routine = code + FOLLOW_AT
        image.data[table+field:table+field+4] = pack('<i', routine - table)
    return [BASE + image.put(pack('<2I', BASE + code + BEGIN, flag)) for flag in flags]
