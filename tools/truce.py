"""Keep Goku from harm while people talk or he flies.

Enemies stand still while a text is open, but not while people walk or wait between two texts.
"""
from struct import pack

from rom import BASE

# What Goku does with a message, such as a blow: a field in each of the two kinds of him.
KINDS, FIELD = (0x4C9F0, 0x4E1B4), 0x24
ANSWER = 0x08010DDF
TALKING = 0x03000F98  # Above 0 for as long as a scene or a conversation runs.
# A blow is message 0, a shot 1 and an explosion 0x28. While people talk or Goku flies, they miss.
# Anything else goes on to the usual routine.
CODE = bytes.fromhex('2829 01d0 0129 0cd8 074b 1b68 002b 06d1 4369 1b68 01b4 0548 8342 01bc '
                     '01d1 0020 7047 034b 1847 c046')


def add_truce(image, flying):
    """`flying` is what the action of a flying Goku begins with."""
    code = BASE + image.put(CODE + pack('<3I', TALKING, flying, ANSWER)) + 1
    for kind in KINDS:
        old, new = (pack('<i', at - BASE - kind).hex() for at in (ANSWER, code))
        image.swap(kind + FIELD, old, new)
