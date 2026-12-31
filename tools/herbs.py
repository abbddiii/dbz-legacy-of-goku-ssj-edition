"""Herbs for the bag, which give a quarter of Goku's health back, as in the original.

They take the place of Buu's Fury's first food, the Miso Soup, which nobody here has. Some people
give them as thanks. As many grow in each place as in the original, and four of them also have a
Senzu Bean. heights.py has those that only a flying Goku reached from the start.
"""
from struct import pack_into, unpack_from

from atlas import (ARMY_BASE, BATTLEFIELD, BEND, EMPTY_HOUSE, FOREST, FORK, GROVE,
                   HFIL_LANDING, HOME, ISLANDS, KAIS_HOUSE, LAKE, LEDGE, NAMEK_LANDING,
                   NORTH_WOODS, ORCHARD, RADITZ_CRATER, RIVER, SHORE, SIDE_PATHS, STREET, TEMPLE,
                   TEMPLE_GATE, TOWN, VALLEY, VILLAGE, WOODS)
from cast import SENZU_BAG, SMALL_HERB
from drawings import SPRIG, SPRIG_COLORS
from flags import PICKED_BEANS, PICKED_HERBS
from places import PLACE_NAMES as TEXTS
from places import Place, until
from rom import BASE
from script import (ADD, DIVIDE, HERBS, NATIVE, PUSH, SENZU_BEAN, SET, give_item, play_sound,
                    put_script, raise_flag, take_item, vanish_from)

# Where they grow. A save knows them by their order, so new ones go to the end.
SPOTS = [
    (HOME, (280, 64)), (LAKE, (248, 32)), (NAMEK_LANDING, (16, 552)), (VALLEY, (184, 560)),
    (ISLANDS, (896, 520)), (RIVER, (208, 56)),
    (HOME, (56, 360)), (HOME, (440, 112)),
    (WOODS[1], (40, 72)), (WOODS[2], (264, 440)), (FORK, (304, 64)),
    (VILLAGE, (600, 144)), (VILLAGE, (736, 224)), (VILLAGE, (320, 672)), (FOREST, (92, 72)),
    (NORTH_WOODS, (576, 312)), (NORTH_WOODS, (624, 328)), (TOWN, (40, 56)), (TOWN, (552, 24)),
    # The original's own maps, with the herbs where it has them.
    (ARMY_BASE, (696, 56)),
    *((BATTLEFIELD, spot) for spot in (
        (72, 544), (88, 560), (440, 552), (424, 528), (536, 512), (312, 176), (304, 136),
        (600, 136), (576, 144), (568, 96), (600, 176), (120, 208))),
    # Along the rim, out of the way of Raditz's scenes.
    *((RADITZ_CRATER, spot) for spot in (
        (88, 80), (120, 96), (64, 112), (56, 148), (360, 80), (392, 96), (416, 112), (416, 148),
        (400, 296))),
    # HFIL has other maps than the original's, so here only the number is the same.
    (HFIL_LANDING, (340, 200)), (BEND, (60, 150)), (LEDGE, (150, 125)), (SHORE, (110, 150)),
    (ORCHARD, (560, 120)), (ORCHARD, (120, 200)), (GROVE, (220, 196)), (SIDE_PATHS[0], (40, 170)),
    (SIDE_PATHS[1], (95, 170)), (SIDE_PATHS[2], (60, 220)),
    (KAIS_HOUSE, (200, 120)),
    *((NAMEK_LANDING, spot) for spot in ((200, 360), (936, 360), (824, 232), (16, 40))),
    *((TEMPLE_GATE, spot) for spot in ((896, 456), (656, 136), (496, 560), (688, 576))),
    *((TEMPLE, spot) for spot in ((216, 648), (248, 656), (984, 104), (1080, 104), (1144, 104))),
    *((VALLEY, spot) for spot in (
        (96, 472), (152, 176), (224, 88), (408, 144), (408, 232), (432, 576), (240, 416),
        (288, 208))),
    *((ISLANDS, spot) for spot in (
        (808, 568), (56, 120), (48, 104), (208, 152), (496, 128), (560, 152))),
    (EMPTY_HOUSE, (24, 120)), (EMPTY_HOUSE, (40, 104))]
BEAN_SPOTS = [(WOODS[0], (448, 232)), (STREET, (536, 24)), (SIDE_PATHS[2], (250, 220)),
              (TEMPLE, (312, 656))]

# An item's row in the game's table: its kind, four texts, two icons, a price and what it does.
ITEMS, ITEM_SIZE = 0x3BD2F8, 52
WORDS, ICONS, EFFECT = 2, (24, 40), 48
TEXT = 'Herb', 'Herb', 'Herbs', "A healing herb. Restores a quarter of Goku's hit points."
ICON = 16  # Pixels on each side.
HEALTH, MOST_HEALTH = 12, 13  # Script commands. The first can also change what it reads.
EATING = 11  # A sound.


def add_herbs(image, text, art):
    row = ITEMS + ITEM_SIZE*HERBS
    for number, words in zip(unpack_from('<4H', image.data, row + WORDS), TEXT):
        image.point(TEXTS + 4*number, image.put(f'{words}\0'.encode('utf-16le')))
    for icon in ICONS:
        image.point(row + icon, draw_icon(art))
    pack_into('<I', image.data, row + EFFECT, BASE + put_script(image, (
        bytes([NATIVE, HEALTH, NATIVE, MOST_HEALTH, PUSH, 4, DIVIDE, ADD, SET, HEALTH])
        + take_item(HERBS) + play_sound(EATING))))
    for flags, spots, what, item in ((PICKED_HERBS, SPOTS, SMALL_HERB, HERBS),
                                     (PICKED_BEANS, BEAN_SPOTS, SENZU_BAG, SENZU_BEAN)):
        for picked, (key, spot) in zip(flags, spots, strict=True):
            place = Place(image, text, key)
            place.person(what, spot, when=until(picked), steps=[
                raise_flag(picked) + give_item(item) + vanish_from(place)])
            place.save()


def draw_icon(art):
    above = (ICON - len(SPRIG))//2
    rows = ['']*above + SPRIG + ['']*(ICON - len(SPRIG) - above)
    cells = ''.join(row.center(ICON, '.') for row in rows).replace('.', '0')
    return art.put_pixels(bytes(map(int, cells)).translate(
        art.match([(0, 0, 0), *SPRIG_COLORS])))
