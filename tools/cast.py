"""Everyone in the story, with new art from the first two games.

docs/CHARACTERS.md records where each look comes from and how it differs.
"""
from hashlib import sha256
from struct import unpack_from
from typing import NamedTuple

import log1
from art import STAND, WALK, Piece
from rom import BASE, GAMES, root
from tools.webfoot import sprite_import
from tools.webfoot.formats import webfoot_lz
from tools.webfoot.formats.sprite_graphics import expand_bgr555, unswizzle_tiles


class Look(NamedTuple):
    sprite: int
    portrait: int


# Original art.
ROSHI = Look(186, 97)
# New art, numbered in the order add_cast makes it.
KRILLIN, BULMA, GOHAN = Look(307, 163), Look(308, 164), Look(309, 165)

# Legacy of Goku art and portrait numbers.
LOG1_BULMA, LOG1_GOHAN = (6, 11), (29, 49)
# Legacy of Goku II.
KRILLIN_ART, KRILLIN_PORTRAIT = 0x082E94B4, 0x3EC9F4 + 4*65
LOG2_PALETTE = 0x1DA6C8
# Edited portraits contain game art, so they stay on the owner's computer. Each holds one shared
# palette color per byte.
REMADE = root / 'local/portraits'
REMADE_HASHES = {
    'krillin': '425c1c331d612f662b512e3ae58c01f9d1827efe96305c83dcb1fdfc15119bcf',
    'bulma': 'eb6f75363e8e06434b767c38986fe2330614a062f0ab4eec3d197c239109c325',
    'gohan': '2de1d7834f03bb4c261edd6d990a20ca4b01033a1733f94dee14d77021ebee5d'}


def add_walker(art, alge, number, fixed=None):
    return art.add_sprite(
        {STAND: log1.pose(alge, number, 0, (0, 1)), WALK: log1.pose(alge, number, 1, range(4))},
        art.match(log1.art_colors(alge, number), fixed))


def add_remade(art, name):
    """Add a remade portrait. Return None if this computer does not have it."""
    path = REMADE / f'{name}.raw'
    if not path.exists():
        print(f'No remade portrait for {name}, so using the original')
        return None
    pixels = path.read_bytes()
    if sha256(pixels).hexdigest() != REMADE_HASHES[name]:
        raise SystemExit(f'Unexpected contents in {path}')
    return art.add_portrait(pixels, bytes(range(256)))


def add_portrait(art, alge, number, name):
    if made := add_remade(art, name):
        return made
    pixels, colors = log1.portrait(alge, number)
    return art.add_portrait(pixels, art.match(colors))


def add_from_log1(art, alge, source, name, fixed=None):
    number, portrait = source
    return Look(add_walker(art, alge, number, fixed), add_portrait(art, alge, portrait, name))


def add_krillin(art, alfe):
    source = sprite_import.RomImage(root, GAMES['ALFE'], alfe)

    def pose(number, count):
        facings = [sprite_import.donor_frames(source, 'webfoot-piece-run', KRILLIN_ART, number,
                                              facing) for facing in range(4)]
        return [[piece(facing[n]) for facing in facings] for n in range(count)]

    def piece(frame):
        shape, pixels = sprite_import.frame_indices(source, frame)
        return Piece(-shape.width//2 + 8, -24, shape.width, shape.height, shape.horizontal_flip,
                     unswizzle_tiles(pixels, shape.width, shape.height, colour_256=True))

    table = art.match([expand_bgr555(n & 0x7FFF)
                       for n in unpack_from('<256H', alfe, LOG2_PALETTE)])
    sprite = art.add_sprite({STAND: pose(0, 2), WALK: pose(1, 4)}, table)
    if made := add_remade(art, 'krillin'):
        return Look(sprite, made)
    portrait = unpack_from('<I', alfe, KRILLIN_PORTRAIT)[0] - BASE
    pixels = webfoot_lz.unpack(alfe, portrait, maximum_output=4096).data
    return Look(sprite, art.add_portrait(pixels, table))


def add_cast(art, games):
    alge = games['ALGE']
    made = [add_krillin(art, games['ALFE']),
            # Nearest colors turn Bulma's three hair shades green and grey, so choose them.
            add_from_log1(art, alge, LOG1_BULMA, 'bulma', {7: 180, 8: 173, 9: 71}),
            add_from_log1(art, alge, LOG1_GOHAN, 'gohan')]
    if made != [KRILLIN, BULMA, GOHAN]:
        raise ValueError(f'Cast numbers changed: {made}')
