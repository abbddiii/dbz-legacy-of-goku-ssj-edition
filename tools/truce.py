"""Keep Goku from harm while people talk.

Enemies stand still while a text is open, but not while people walk or wait between two texts.
"""
from struct import pack

from rom import BASE

# What Goku does with a message, such as a blow: a field in each of the two kinds of him.
KINDS, FIELD = (0x4C9F0, 0x4E1B4), 0x24
ANSWER = 0x08010DDF
TALKING = 0x03000F98  # Above 0 for as long as a scene or a conversation runs.
# A blow is message 0, a shot 1 and an explosion 0x28. While people talk, they miss. Anything
# else goes on to the usual routine.
CODE = bytes.fromhex('2829 01d0 0129 05d8 034b 1b68 002b 01d0 0020 7047 014b 1847')


def add_truce(image):
    code = BASE + image.put(CODE + pack('<2I', TALKING, ANSWER)) + 1
    for kind in KINDS:
        old, new = (pack('<i', at - BASE - kind).hex() for at in (ANSWER, code))
        image.swap(kind + FIELD, old, new)
