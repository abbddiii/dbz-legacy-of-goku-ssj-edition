"""The Legacy of Goku's own title and opening film, in place of Buu's Fury's title."""
from struct import pack, pack_into, unpack_from

import log1
from film import RUN_STATE, add_film, add_player
from maps import packed
from rom import BASE

WIDTH, HEIGHT = 240, 160
# The original's title: its colors, its picture and how that is packed. And its opening film.
TITLE, FILM = 0x4DEDD8, 0x337248
# This game's picture, the table that darkens it under the menu, and the colors of every screen.
PICTURE, SHADES, COLORS = 0x3BE3D4, 0x56A2C, 0x5652C
# The dark box under the menu, once for each of its pages. It would cover a line of the picture.
BOXES, BOX = (0x561CC, 0x72080C, 0x72081C), (80, 107, 160, 139)
# Colors of this game that the menu's letters use.
LETTERS = 1, 2, 3, 5, 6, 28, 29, 30, 47, 48, 49, 63, 64, 65, 109, 110, 114, 115, 116, 117, 118, 120
LOGO = 0, 102, 122, 140  # A company's sign, where the menu goes. The line below names it too.
BAYER = 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5  # A pattern that mixes two colors.
# The title loads its colors, then finds its song by adding to an address. Naming the song itself
# makes room for the address of the title's own colors.
LOAD, COLORS_POINTER = (0x53E2, '1d49', '0649'), 0x53FC
START_SONG = 0x53F4, '0948 e121 184a 0838 4068 8900 8918', '0948 1949 0838 01e0 0000 0000 4068'
SONG_POINTER, SONG = 0x545C, 900
# The game first runs the state that shows the logos, and then the title's for good. The caller
# expects two addresses in r4 and r5 afterwards. Now it calls SHOW.
AFTER_FIRST = 0x41D2, '0020 13f0 08fc 39f0 62fb 0d4c 0e4d', '024a 42f0 66fc 02e0 0000 0000 0000'
SHOW_POINTER = 0x41DC
LOGOS, TITLE_STATE, STATE = 0x179E8, 0x4A404, 0x4920C
# Run the logos' state and then the film.
SHOW = bytes.fromhex('08b5 0020 064b 00f0 0af8 064b 00f0 07f8 0548 064b 00f0 03f8 054c 064d 08bd'
                     '1847')


def expand(color):
    return color & 31, color >> 5 & 31, color >> 10 & 31


def nearest(wanted, colors):
    """The number of the closest of these colors, given as (number, color)."""
    return min(colors, key=lambda n: sum((a - b)**2 for a, b in zip(wanted, colors[n])))


def paint_over(picture, colors, area):
    """Fill an area with what is left and right of it, blending from one to the other."""
    left, top, right, bottom = area
    around = {picture[y*WIDTH + x] for y in range(top, bottom) for x in (left, right)}
    shades = {n: colors[n] for n in around}
    for y in range(top, bottom):
        ends = [colors[picture[y*WIDTH + x]] for x in (left, right)]
        for x in range(left + 1, right):
            part = (x - left)/(right - left)
            pattern = (BAYER[y % 4*4 + x % 4] - 7.5)/16
            picture[y*WIDTH + x] = nearest(
                [a + (b - a)*part + pattern for a, b in zip(*ends)], shades)


def replace_picture(image, alge):
    """Show the original's title, with its own colors, where the menu's don't need the place."""
    colors, tiles, layers = unpack_from('<3I', alge, TITLE)
    picture = bytearray(log1.unpack(alge[tiles-BASE:tiles-BASE+WIDTH*HEIGHT], layers))
    raw = unpack_from('<256H', alge, colors - BASE)
    paint_over(picture, list(map(expand, raw)), LOGO)
    ours = list(unpack_from('<256H', image.data, COLORS))
    places = [n for n in range(1, 256) if n not in LETTERS]
    used = sorted(set(picture))
    if len(used) > len(places):
        raise ValueError(f'The title has {len(used)} colors, too many')
    table = dict(zip(used, places))
    for old, new in table.items():
        ours[new] = raw[old]
    known = {n: expand(ours[n]) for n in (*table.values(), *LETTERS)}
    shades = bytes(nearest([value//2 for value in expand(color)], known) for color in ours)
    pixels = bytes(table[n] for n in picture)
    for at in BOXES:
        pack_into('<4i', image.data, at, *BOX)
    image.repoint(PICTURE, image.put(packed(pixels)))
    image.repoint(SHADES, image.put(shades))
    image.swap(*LOAD)
    image.swap(*START_SONG)
    image.point(COLORS_POINTER, image.put(pack('<256H', *ours)))
    image.point(SONG_POINTER, image.follow(SONG_POINTER) + SONG)


def play_opening_film(image, alge):
    film, play = add_film(image, alge, FILM), add_player(image)
    show = image.put(SHOW + pack('<6I', *(BASE + at for at in (
        LOGOS + 1, RUN_STATE + 1, film, play + 1, TITLE_STATE, STATE))))
    image.swap(*AFTER_FIRST)
    image.point(SHOW_POINTER, show + 1)


def add_title(image, alge):
    replace_picture(image, alge)
    play_opening_film(image, alge)
