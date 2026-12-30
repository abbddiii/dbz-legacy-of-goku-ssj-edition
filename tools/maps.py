"""Turn maps of The Legacy of Goku into maps of this game.

A new map takes over the row of an original one, so it keeps that map's group and number. Its
tiles, layers, walls and exits go to new space.
"""
from struct import pack, pack_into

from art import match
from log1 import flip
from places import DOOR
from rom import BASE
from tools.webfoot.formats import map_collision, webfoot_lz

PALETTE = 0x701B0  # 256 colors shared by every map, three bytes each.
# Fields of a map's graphics record.
RECORD_SIZE = 0x50
SCROLL, MOVING_TILES, FRONT_LAYER, LAYERS = 8, 0xC, 0x14, 0x18
WALLS, EXITS, TILES = 0x34, 0x40, 0x48
NO_LAYER = 0x080707FC
LAYER, CHUNK = 0x08008087, 32  # A layer is made of square chunks this many tiles wide.
VIEW = 240, 160
MOST_TILES, SET_TILES = 896, 256  # No original map uses more.
FLIPS = (0, False, False), (0x400, True, False), (0x800, False, True), (0xC00, True, True)
# An exit between joined maps keeps Goku's position along the edge.
JOINED, EXIT_EVENT = 0x080072CD, 0x0800776D


def packed(data):
    return webfoot_lz.pack(data, kind=1)


class TileList:
    """The different tiles of a map. Mirror images count once."""

    def __init__(self):
        self.tiles, self.entries = [bytes(64)], {bytes(64): 0}

    def entry(self, tile):
        if tile not in self.entries:
            number = len(self.tiles)
            self.tiles.append(tile)
            for bits, across, down in FLIPS[::-1]:
                self.entries[flip(tile, across, down)] = number | bits
        return self.entries[tile]

    def save(self, image):
        """Store the tiles in sets, and the list that names each one's set and place."""
        count = len(self.tiles)
        if count > MOST_TILES:
            raise ValueError(f'{count} different tiles are too many for one map')
        sets = [image.put(packed(b''.join(self.tiles[i:i+SET_TILES])))
                for i in range(0, count, SET_TILES)]
        # Each number is stored as its distance from the one before, minus one.
        numbers = image.put(packed(bytes(2*count)))
        table = image.put(b''.join(pack('<I', BASE + at) for at in sets))
        return numbers, table


def put_layer(image, tiles, source, width, height):
    across, down = -(-width // CHUNK), -(-height // CHUNK)
    chunks = []
    for n in range(across*down):
        left, top = n % across * CHUNK, n // across * CHUNK
        entries = [tiles.entry(source[y*width + x]) if x < width and y < height else 0
                   for y in range(top, top + CHUNK) for x in range(left, left + CHUNK)]
        chunks.append(BASE + image.put(packed(pack('<1024H', *entries))) if any(entries) else 0)
    return image.put(pack('<5I2BH', LAYER, 0x400, 0x400, 0, 0, across, down, 0)
                     + pack(f'<{len(chunks)}I', *chunks))


def put_grid(image, cells, width):
    allowed = [(i % width, i // width) for i, free in enumerate(cells) if free]
    empty = bytes(map_collision.GRID_BYTES)
    return image.put(map_collision.encode(map_collision.with_cells(empty, allowed, True)))


def joined_exit(area, facing, place, spot, kind=JOINED):
    """An exit to a place (group, number), given as left, top, right and bottom."""
    return pack('<2I4H4B2H', kind, EXIT_EVENT, *area, facing, *place, 0, *spot)


def door(area, facing, place, spot):
    """An exit that leads to one spot. Goku then takes 16 pixels in the direction it faces."""
    return joined_exit(area, facing, place, spot, DOOR)


def replace_map(image, place, source, exits):
    """Give a map new graphics, walls and exits. `place` is its Place, `source` a log1.Map."""
    variants = image.follow(place.at + 0x2C)
    record = bytearray(image.data[image.follow(variants):][:RECORD_SIZE])
    palette = [tuple(image.data[PALETTE + 3*i:][:3]) for i in range(256)]
    colors = match(source.colors, palette)
    tiles = TileList()
    for slot, layer in enumerate(source.layers):
        at = put_layer(image, tiles, [tile.translate(colors) for tile in layer],
                       source.width, source.height)
        pack_into('<I', record, LAYERS + 4*slot, BASE + at)
    # Zero would let the view leave a map that is just as big as the screen.
    pack_into('<2H', record, SCROLL, max(1, 8*source.width - VIEW[0]),
              max(1, 8*source.height - VIEW[1]))
    pack_into('<2I', record, MOVING_TILES, 0, 0)
    pack_into('<I', record, FRONT_LAYER, NO_LAYER)
    pack_into('<2I', record, WALLS, *(BASE + put_grid(image, cells, source.width)
                                      for cells in (source.walk, source.shots)))
    listed = image.put(b''.join(pack('<I', BASE + image.put(exit)) for exit in exits))
    pack_into('<2I', record, EXITS, len(exits), BASE + listed)
    pack_into('<2I', record, TILES, *(BASE + at for at in tiles.save(image)))
    image.point(variants, image.put(record))
