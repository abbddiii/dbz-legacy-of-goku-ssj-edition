"""Which bit of a save stands for each look that the Scouter knows.

In Buu's Fury the bit is the look's place in the Scouter's list, so every look added in the middle
made older saves show the wrong people. Here each look keeps its bit, wherever it is in the list.
docs/ENGINE.md has the details.
"""
from struct import pack
from zlib import crc32

from party import PUT_BAG_AWAY, RECORD_SIZE, RECORDS, VEGETA
from rom import BASE
from script import COMMANDS

# A sprite and an enemy type for each bit. Only ever add to the end, and never change a line.
SAVED = [
    (115, -2), (117, -2), (119, -2), (186, -1), (307, -1), (347, -1), (308, -1), (309, -1),
    (323, -1), (348, -1), (311, -1), (310, 30), (312, -1), (70, 15), (137, 44), (34, 8),
    (190, 75), (264, -1), (65, -1), (302, -1), (233, -1), (326, -1), (325, -1), (363, -1),
    (364, -1), (365, -1), (366, -1), (345, 73), (345, 15), (345, 81), (370, 74), (222, -1),
    (163, -1), (304, -1), (305, -1), (316, -1), (327, 71), (328, -1), (314, -1), (315, -1),
    (170, 66), (249, -1), (161, -1), (40, -1), (135, -1), (193, -1), (165, -1), (19, -1),
    (36, -1), (37, -1), (69, -1), (101, -1), (330, 72), (331, -1), (343, -1), (344, -1),
    (322, 47), (299, -1), (317, 48), (318, -1), (319, 70), (320, -1), (346, -1), (321, 62),
    (376, -1), (80, -1), (332, -1), (333, -1), (334, -1), (335, -1), (336, -1), (337, 92),
    (338, 93), (339, 94), (349, 97), (353, -1), (350, 98), (354, -1), (351, 99), (355, -1),
    (352, 101), (356, -1), (357, 102), (358, 103), (359, 104), (360, 105), (361, -1), (379, -1),
    (380, -1), (381, -1), (383, -1), (384, 87), (385, 95), (386, 113), (387, -1), (388, -1),
    (389, -1), (18, -1), (394, -1), (310, 86), (222, 90), (317, 78), (319, 10), (393, -1),
    (395, -1), (352, 91), (360, 122), (370, 82), (396, 83), (397, -1),
    (398, 84), (399, 85), (400, 88), (370, 89), (396, 96),
    (401, 57), (402, 82), (403, 83), (384, 100), (385, 100), (338, 100),
]
# How many of them players have in their saves, and a checksum of those. Raise both together when
# a build goes out.
RELEASED = 107, 0xa27b6dc3

# The build of pull request 91 went out with the last nine in the middle, at these places.
SHIFTED = dict(zip((10, 13, 34, 62, 65, 68, 69, 88, 94), range(98, 107)))

ROW_COUNT = 232  # As many bits as the original has rows.
NOBODY, SORTED = 230, 231  # Bits that no look gets. The second says that a save is in this order.
BITS = 0x3001068 + 0xC5
# Such a save is known by how many skills Vegeta has and the first of them. New games begin so since
# then, and before he had four.
VEGETAS_SKILLS, HIS_SKILLS = RECORDS + VEGETA*RECORD_SIZE + 12, bytes((2, 7))

CODE = bytes.fromhex(
    # List who was scanned: each row whose bit is up.
    '17b4 00f02ff8 17bc 2d4e 2e4f 3b5c dd08 755d 5b07 5b0f dd40 ed07 05d0'
    '0b68 5d1c 0d60 9b00 5b18 5860 0130 e828 eedb 274b 1847'
    # Raise the bit of the row in r5.
    '11b4 00f016f8 11bc 2249 495d 204a cb08 d218 4907 490f 0123 8b40 1178 1943 1170 1f4b 1847'
    # Before the bag command, which sets Vegeta's skills in any save.
    '01b5 00f004f8 09bc 9e46 1c4b 1847'
    # Unless the last bit is up, raise it, and go on only with a save from pull request 91.
    'f0b5 164c 207f c109 26d1 8021 0843 2077 1849 0988 184a 9142 1ed1'
    '84b0 6d46 0d20 215c 2954 0021 2154 0138 f9d5'  # Move the bits away.
    '0d4e 0020 c108 695c 4207 520f d140 c907 08d0'  # Raise each one again where it belongs.
    '315c ca08 4907 490f 0123 8b40 a15c 1943 a154 0130 6b28 ecdb 04b0 f0bd 00bf')
LIST, MARK, BAG = 0, 0x32, 0x56
LIST_LOOP, LIST_DONE = 0x24F6E, 0x24F96
MARK_ROW, ROW_MARKED = 0x25E7E, 0x25E92
JUMP = '014b 1847 c046'  # To the address that follows.


def shifted_order():
    """The bit in SAVED for each bit of a save from pull request 91."""
    others = iter(range(RELEASED[0] - len(SHIFTED)))
    return bytes(SHIFTED[n] if n in SHIFTED else next(others) for n in range(RELEASED[0]))


def keep_scans(image, looks):
    """Give each row of the Scouter's list the bit that its look has in SAVED.

    `looks` has a sprite and an enemy type for each row.
    """
    count, checksum = RELEASED
    if crc32(repr(SAVED[:count]).encode()) != checksum:
        raise ValueError('SAVED in tools/scanned.py changed for saves that players have')
    if len(set(SAVED)) != len(SAVED) or len(SAVED) > NOBODY:
        raise ValueError('SAVED in tools/scanned.py has doubles or is full')
    new = [look for look in looks if look not in SAVED]
    if new:
        raise ValueError(f'Add {new} to the end of SAVED in tools/scanned.py')
    rows = bytes(map(SAVED.index, looks)).ljust(ROW_COUNT, bytes([NOBODY]))
    code = image.put(CODE + pack(
        '<8I', BITS, BASE + image.put(rows), BASE + image.put(shifted_order()),
        BASE + LIST_DONE + 1, BASE + ROW_MARKED + 1, image.word(COMMANDS + 4*PUT_BAG_AWAY),
        VEGETAS_SKILLS, int.from_bytes(HIS_SKILLS, 'little')))
    image.point(COMMANDS + 4*PUT_BAG_AWAY, code + BAG + 1)
    for at, old, routine in ((LIST_LOOP, 'b368 c510 eb18 c033 4707', LIST),
                             (MARK_ROW, '6e07 8168 760f 5118 c031', MARK)):
        image.swap(at, old, JUMP + pack('<I', BASE + code + routine + 1).hex())
