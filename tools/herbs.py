"""Herbs for the bag, which give a quarter of Goku's health back, as in the original.

They take the place of Buu's Fury's first food, the Miso Soup, which nobody here has. A few grow
off the path, one of them where Goku has to fly, and some people give them as thanks.
"""
from struct import pack_into, unpack_from

from cast import SMALL_HERB, SPRIG, SPRIG_COLORS
from namek import LANDING, VALLEY
from otherworld import LAKE
from places import PLACE_NAMES as TEXTS
from places import Place, until
from river import RIVER
from rom import BASE
from script import (ADD, DIVIDE, HERBS, NATIVE, PUSH, SET, give_item, play_sound, put_script,
                    raise_flag, take_item, vanish)
from ship import ISLANDS
from story import HOME

# Where they grow, with save flags from those for side quests.
PICKED = range(390, 396)
SPOTS = {HOME: (280, 64), LAKE: (248, 32), LANDING: (840, 576), VALLEY: (864, 216),
         ISLANDS: (608, 440), RIVER: (208, 56)}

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
    for picked, (key, spot) in zip(PICKED, SPOTS.items()):
        place = Place(image, text, key)
        place.person(SMALL_HERB, spot, when=until(picked), steps=[
            raise_flag(picked) + give_item(HERBS) + vanish(SMALL_HERB)])
        place.save()


def draw_icon(art):
    above = (ICON - len(SPRIG))//2
    rows = ['']*above + SPRIG + ['']*(ICON - len(SPRIG) - above)
    cells = ''.join(row.center(ICON, '.') for row in rows).replace('.', '0')
    return art.put_pixels(bytes(map(int, cells)).translate(
        art.match([(0, 0, 0), *SPRIG_COLORS])))
