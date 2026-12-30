"""Put the opening characters outside Kame House, with art from the first two games.

docs/CHARACTERS.md records where each look comes from and how it differs.
"""
from struct import pack, unpack_from
from typing import NamedTuple

from rom import BASE, GAMES, pointers, root
from tools.webfoot import sprite_import
from tools.webfoot.formats import webfoot_lz
from tools.webfoot.formats.sprite_graphics import (
    decode_palette, expand_bgr555, swizzle_tiles, unswizzle_tiles)
from tools.webfoot.handles import DialogueHandle

# Buu's Fury: pointers in the code to each table, and the object palette.
MAPS, SPRITES, PORTRAITS, TEXTS, PALETTE = 0x8A58, 0x3C0, 0x12194, 0x123CC, 0x5652C
MAP_COUNT, MAP_SIZE = 452, 56
SPRITE_COUNT, FIRST_SPRITE = 297, 10  # The first registry entry is sprite 10.
PORTRAIT_COUNT, TEXT_COUNT = 163, 7
ISLAND = (5, 1)  # Map group and number.
NPC, WANDER, SPEECH = 0x08017DA3, 0x0800A7A1, 5
# New characters copy the first sprite's header, and place one centered 32x32 piece.
MODEL_HEADER = 84
PIECE = bytes.fromhex('01000000f8e82020f8e8202000200080')
STANCES = (2, 4)  # Frames in the standing and walking animations.

# Legacy of Goku.
LOG1_ART, LOG1_PORTRAITS = 0x085C0C80, 0x15A4E8
# Legacy of Goku II.
KRILLIN_ART, LOG2_PALETTE = 0x082E94B4, 0x1DA6C8
LOG2_PORTRAITS, LOG2_PORTRAIT_PALETTE = 0x3EC9F4, 0x1DA6C8


class Actor(NamedTuple):
    name: str
    spot: tuple      # Where the character starts, in map pixels.
    box: tuple       # Left, top, right and bottom of the wander area.
    line: str
    sprite: int = 0  # An original sprite and portrait, or 0 for imported art.
    portrait: int = 0
    pause: int = 0x40


ROSHI = Actor('roshi', (328, 408), (224, 392, 376, 480), 'Save the training for the beach!',
              186, 97, 0x80)
KRILLIN = Actor('krillin', (448, 368), (416, 344, 480, 408), 'Ready for a little sparring?')
BULMA = Actor('bulma', (344, 368), (312, 344, 368, 392), 'Goku! Is that your son?')
GOHAN = Actor('gohan', (392, 416), (368, 392, 424, 440), 'Dad, can I go see the turtle?')


def nearest(rgb, palette):
    """The closest visible color in the game's palette. Color 0 is transparent."""
    return min(range(1, 256), key=lambda i: sum((a-b)**2 for a, b in zip(rgb, palette[i])))


def log1_poses(alge, art_id, palette, fixed=None):
    """Read 16x32 standing and walking frames as centered 32x32 cells."""
    source = sprite_import.RomImage(root, GAMES['ALGE'], alge)
    art = sprite_import.read_log1_art(source, LOG1_ART, art_id, [0, 1])
    colors = [0] + [nearest(expand_bgr555(source.u16(art.palette + 2*i)), palette)
                    for i in range(1, 16)]
    for index, color in (fixed or {}).items():
        colors[index] = color
    for stance, count in enumerate(STANCES):
        facings = []
        for facing, piece in enumerate(art.states[stance]):
            if (piece.width, piece.height, piece.x, piece.y) != (16, 32, 0, -24):
                raise ValueError(f'Unexpected shape in art {art_id}')
            record = source.u32(art.animation_table + 16*stance + 4*facing)
            tiles = source.u32(record + 12)
            facings.append([cell(unswizzle_tiles(source.span(tiles + 256*n, 256), 16, 32,
                                                 colour_256=False),
                                 16, piece.horizontal_flip, colors) for n in range(count)])
        yield facings


def krillin_poses(alfe, palette):
    source = sprite_import.RomImage(root, GAMES['ALFE'], alfe)
    colors = [0] + [nearest(expand_bgr555(source.u16(BASE + LOG2_PALETTE + 2*i)), palette)
                    for i in range(1, 256)]
    for stance, count in enumerate(STANCES):
        facings = []
        for facing in range(4):
            frames = sprite_import.donor_frames(source, 'webfoot-piece-run', KRILLIN_ART,
                                                stance, facing)
            cells = []
            for frame in frames[:count]:
                piece, pixels = sprite_import.frame_indices(source, frame)
                if piece.height != 32 or piece.width not in (16, 32):
                    raise ValueError('Unexpected shape in Krillin art')
                cells.append(cell(unswizzle_tiles(pixels, piece.width, 32, colour_256=True),
                                  piece.width, piece.horizontal_flip, colors))
            facings.append(cells)
        yield facings


def cell(pixels, width, flip, colors):
    out = bytearray(32*32)
    for at, value in enumerate(pixels):
        y, x = divmod(at, width)
        out[32*y + (32-width)//2 + (width-1-x if flip else x)] = colors[value]
    return bytes(out)


def put_sprite(image, poses):
    animations = []
    for count, facings in zip(STANCES, poses):
        frames = []
        for n in range(count):
            for facing in facings:
                tiles = image.put(webfoot_lz.build_stored(
                    swizzle_tiles(facing[n], 32, 32, colour_256=True)))
                frames.append(image.put(PIECE + pack('<I', BASE + tiles)))
        animations.append(image.put(pack('<I', count) + pointers(frames)))
    model = image.follow(image.follow(SPRITES))
    header = image.data[model:model+MODEL_HEADER]
    return image.put(header + pointers(animations))


def krillin_portrait(alfe, palette):
    address, = unpack_from('<I', alfe, LOG2_PORTRAITS + 4*65)
    pixels = webfoot_lz.unpack(alfe, address - BASE, maximum_output=4096).data
    return recolor(pixels, alfe, LOG2_PORTRAIT_PALETTE, palette)


def log1_portrait(alge, index, palette):
    """Read a 32x32 portrait and double it to the 64x64 this game uses."""
    record = unpack_from('<I', alge, LOG1_PORTRAITS + 4*index)[0] - BASE
    colors, tiles, method = unpack_from('<3I', alge, record)
    if method != 8:
        raise ValueError('Only portraits with BIOS LZ77 tiles are supported')
    pixels = unswizzle_tiles(unpack_bios(alge, tiles - BASE, 512), 32, 32, colour_256=False)
    pixels = recolor(pixels, alge, colors - BASE, palette)
    return bytes(pixels[y//2*32 + x//2] for y in range(64) for x in range(64))


def recolor(pixels, source, colors, palette):
    table = {0: 0}
    for value in set(pixels) - {0}:
        word, = unpack_from('<H', source, colors + 2*value)
        table[value] = nearest(expand_bgr555(word & 0x7FFF), palette)
    return bytes(table[value] for value in pixels)


def unpack_bios(data, at, size):
    """Decode the console's own LZ77 format."""
    if unpack_from('<I', data, at)[0] != size << 8 | 0x10:
        raise ValueError(f'Expected {size} packed bytes')
    at += 4
    out = bytearray()
    while len(out) < size:
        flags = data[at]
        at += 1
        for bit in range(7, -1, -1):
            if flags >> bit & 1:
                high, low = data[at:at+2]
                at += 2
                back = ((high & 15) << 8 | low) + 1
                if back > len(out):
                    raise ValueError('Bad packed data')
                for _ in range((high >> 4) + 3):
                    out.append(out[-back])
            else:
                out.append(data[at])
                at += 1
            if len(out) >= size:
                break
    return bytes(out[:size])


def find_map(image, key):
    maps = image.follow(MAPS)
    for at in range(maps, maps + MAP_COUNT*MAP_SIZE, MAP_SIZE):
        if tuple(image.data[at:at+2]) == key:
            return at
    raise ValueError(f'No map {key}')


def add_cast(image, games):
    """Replace the island's original characters."""
    palette = decode_palette(bytes(image.data), PALETTE).rgb
    art = {
        KRILLIN: (krillin_poses(games['ALFE'], palette), krillin_portrait(games['ALFE'], palette)),
        # Nearest colors turn Bulma's three hair shades green and grey, so choose them.
        BULMA: (log1_poses(games['ALGE'], 6, palette, {7: 180, 8: 173, 9: 71}),
                log1_portrait(games['ALGE'], 11, palette)),
        GOHAN: (log1_poses(games['ALGE'], 29, palette), log1_portrait(games['ALGE'], 49, palette)),
    }
    text, sprites, portraits, records = bytearray(), [], [], []
    for actor in (KRILLIN, ROSHI, BULMA, GOHAN):
        sprite, portrait = actor.sprite, actor.portrait
        if actor in art:
            poses, face = art[actor]
            sprite = FIRST_SPRITE + SPRITE_COUNT + len(sprites)
            sprites.append(put_sprite(image, poses))
            portrait = PORTRAIT_COUNT + len(portraits)
            portraits.append(image.put(webfoot_lz.build_stored(face)))
        words = actor.line.encode('utf-16-le')
        handle = DialogueHandle(TEXT_COUNT, len(text), len(words)).encode()
        text += words
        line = image.put(pack('<HBBI', 1, SPEECH, portrait, handle))
        talk = image.put(pack('<II', BASE + line, 0))
        wander = image.put(pack('<II4H', WANDER, actor.pause, *actor.box))
        # The zero is an optional condition for appearing.
        records.append(image.put(pack('<IIHHIIII', NPC, 0, *actor.spot, BASE + talk, sprite, 1,
                                      BASE + wander)))
        print(f'{actor.name}: sprite {sprite}, portrait {portrait}')
    packed = webfoot_lz.pack(bytes(text))
    webfoot_lz.validate_retail_termination(packed)
    image.extend_table(SPRITES, SPRITE_COUNT, sprites)
    image.extend_table(PORTRAITS, PORTRAIT_COUNT, portraits)
    image.extend_table(TEXTS, TEXT_COUNT, [image.put(packed)])
    island = find_map(image, ISLAND)
    image.data[island + 4] = len(records)
    image.point(island + 20, image.put(pointers(records)))
