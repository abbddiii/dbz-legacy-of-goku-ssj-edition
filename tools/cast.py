"""Everyone in the story, with new art from the first two games.

docs/CHARACTERS.md records where each look comes from and how it differs.
"""
from hashlib import sha256
from math import cos, pi
from struct import unpack_from
from typing import NamedTuple

import log1
from art import BLOCK, HURT, KICK, PUNCH, SHOOT, STAND, STRIKE, WALK, Piece
from rom import BASE, GAMES, root
from tools.webfoot import sprite_import
from tools.webfoot.formats import webfoot_lz
from tools.webfoot.formats.sprite_graphics import expand_bgr555, unswizzle_tiles


class Look(NamedTuple):
    sprite: int
    portrait: int


# Original art.
GOKU, DEAD_GOKU = Look(115, 57), Look(117, 57)
ROSHI, PICCOLO, YEMMA = Look(186, 97), Look(222, 112), Look(163, 88)
BANDIT = Look(70, 0)
KING_KAI, BUBBLES, GREGORY = Look(161, 87), Look(40, 0), Look(135, 0)
# New art, numbered in the order add_cast makes it.
KRILLIN, BULMA, GOHAN = Look(307, 163), Look(308, 164), Look(309, 165)
RADITZ, CHICHI, FALLEN_RADITZ = Look(310, 166), Look(311, 167), Look(312, 166)
BEAM = Look(313, 0)  # Piccolo's Special Beam Cannon moves like a character.
MEZ, GOZ, KAMI = Look(314, 168), Look(315, 169), Look(316, 170)

FIGHTER = 72  # The original sprite whose body size and animations Raditz follows.
# Legacy of Goku art and portrait numbers.
LOG1_BULMA, LOG1_GOHAN, LOG1_RADITZ, LOG1_CHICHI = (6, 11), (29, 49), (65, 84), (10, 15)
LOG1_MEZ, LOG1_GOZ, LOG1_KAMI = (20, 31), (19, 30), (42, 57)
# Legacy of Goku II.
KRILLIN_ART, KRILLIN_PORTRAIT = 0x082E94B4, 0x3EC9F4 + 4*65
LOG2_PALETTE = 0x1DA6C8
# Edited portraits contain game art, so they stay on the owner's computer. Each holds one shared
# palette color per byte.
REMADE = root / 'local/portraits'
REMADE_HASHES = {
    'krillin': '425c1c331d612f662b512e3ae58c01f9d1827efe96305c83dcb1fdfc15119bcf',
    'bulma': 'eb6f75363e8e06434b767c38986fe2330614a062f0ab4eec3d197c239109c325',
    'gohan': '2de1d7834f03bb4c261edd6d990a20ca4b01033a1733f94dee14d77021ebee5d',
    'raditz': '7757faadf8d6bdaf16c158365d20f34462c9865bf6c6c8586793e4a5319dcee4',
    'chichi': 'b9b56ea656c27c2293e2f2463089c0db99c234fe57edf72cfdfc87edba27cf61',
    'mez': '7f377662bbc0f7eeb4c6c6c7f64e4e631cb079fc75b5a3da1494efb6a1ebb0af',
    'goz': '8b3f8c4635ea0d0036938800b59105081e896b292f8dc68ae3fb6f76a2b09919',
    'kami': 'b78c594468b5aebb9ab8f40b431cf5c5c84ddfbc3f15cbf22afef7fcb623253d'}


def add_walker(art, alge, number, fixed=None):
    return art.add_sprite(
        {STAND: log1.pose(alge, number, 0, (0, 1)), WALK: log1.pose(alge, number, 1, range(4))},
        art.match(log1.art_colors(alge, number), fixed))


def add_kami(art, alge):
    """Kami never walks in the original, so he has one pose."""
    number, portrait = LOG1_KAMI
    sprite = art.add_sprite({STAND: log1.pose(alge, number, 0, (0, 1))},
                            art.match(log1.art_colors(alge, number)))
    return Look(sprite, add_portrait(art, alge, portrait, 'kami'))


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


def add_raditz(art, alge):
    number, portrait = LOG1_RADITZ
    table = art.match(log1.art_colors(alge, number))

    def pose(which, order):
        return log1.pose(alge, number, which, order)

    fighter = art.add_sprite({
        STAND: pose(0, (0, 1)), WALK: pose(1, range(4)), PUNCH: pose(3, range(4)),
        KICK: pose(4, range(4)), STRIKE: pose(3, range(4)), BLOCK: pose(12, (0,)),
        HURT: pose(12, (0, 0, 0)), SHOOT: pose(5, (1, 2))}, table, FIGHTER)
    return Look(fighter, add_portrait(art, alge, portrait, 'raditz'))


def add_fallen_raditz(art, alge):
    number, _ = LOG1_RADITZ
    return Look(art.add_sprite({STAND: log1.pose(alge, number, 2, (3, 3))},
                               art.match(log1.art_colors(alge, number))), RADITZ.portrait)


def add_beam(art):
    """Draw a bright core with a ribbon spinning around it, 64 pixels long."""
    colors = [(0, 0, 0), (255, 255, 255), (255, 240, 120), (255, 176, 32), (176, 96, 240),
              (104, 40, 176)]
    middle, wave = 15, 16

    def frame(turn):
        pixels = bytearray(64*32)
        for x in range(64):
            narrow = max(0, x - 58)//2
            for y in range(32):
                away = abs(2*y + 1 - 2*middle)//2
                if away <= 2 - narrow:
                    pixels[64*y + x] = 1 + away
            swing = 2*pi*(x/wave - turn/4)
            for thick in range(3):
                y = round(middle - 1 + 7*cos(swing)) + thick
                in_front = cos(swing + pi/2) > 0
                if x < 60 and (in_front or not pixels[64*y + x]):
                    pixels[64*y + x] = 4 if thick == 1 else 5
        return [Piece(-24, -24, 64, 32, False, bytes(pixels))]*4

    spin = [frame(turn) for turn in range(4)]
    return Look(art.add_sprite({STAND: spin[:2], WALK: spin}, art.match(colors)), 0)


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
            add_from_log1(art, alge, LOG1_GOHAN, 'gohan'),
            add_raditz(art, alge),
            add_from_log1(art, alge, LOG1_CHICHI, 'chichi'),
            add_fallen_raditz(art, alge),
            add_beam(art),
            add_from_log1(art, alge, LOG1_MEZ, 'mez'),
            add_from_log1(art, alge, LOG1_GOZ, 'goz'),
            add_kami(art, alge)]
    if made != [KRILLIN, BULMA, GOHAN, RADITZ, CHICHI, FALLEN_RADITZ, BEAM, MEZ, GOZ,
                KAMI]:
        raise ValueError(f'Cast numbers changed: {made}')
