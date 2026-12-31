"""Turn maps of The Legacy of Goku into maps of this game.

A new map takes over the row of an original one, so it keeps that map's group and number. Its
tiles, layers, walls and exits go to new space.
"""
from collections import Counter
from struct import iter_unpack, pack, pack_into, unpack_from

from art import match
from atlas import HFIL_LANDING
from log1 import flip
from places import DOOR, GRAPHICS, find_map
from rom import BASE, pointers
from script import DOWN, LEFT, RIGHT, UP
from tools.webfoot.formats import map_collision, webfoot_lz

PALETTE = 0x701B0  # 256 colors shared by every map, three bytes each.
# Fields of a map's graphics record.
RECORD_SIZE = 0x50
SCROLL, MOVING_TILES, FRONT_LAYER, LAYERS = 8, 0xC, 0x14, 0x18
FURNITURE, WALLS, EXITS, TILES = 0x24, 0x34, 0x40, 0x48
# In the map's own row: how many pieces of furniture show the level they ask for, and their list.
BARRIERS, BARRIER_LIST = 7, 0x20
NO_LAYER = 0x080707FC
# How the layers blend, then their order: only the second layer is in front of characters.
DRAWING = bytes.fromhex('42100c00 03020303')
OVERHEAD, FRONT, BEHIND = -1, 0, 1  # The first two layers hide characters. A new map has no first.
LAYER, CHUNK = 0x08008087, 32  # A layer is made of square chunks this many tiles wide.
VIEW, LAYER_SIZE = (240, 160), 0x18
# A map with a save pad, the pad's middle on it and its size.
PAD, PAD_WIDTH, PAD_HEIGHT = (116, 250), 66, 54
MOST_TILES, SET_TILES = 896, 256  # No original map uses more.
FLIPS = (0, False, False), (0x400, True, False), (0x800, False, True), (0xC00, True, True)
# An exit between joined maps keeps Goku's position along the edge.
JOINED, EXIT_EVENT = 0x080072CD, 0x0800776D
STEP = {DOWN: (0, 16), UP: (0, -16), LEFT: (-16, 0), RIGHT: (16, 0)}
RIM = 16  # How far keep_in_reach() moves the edge of a map inward.
EDGE = 4  # Cells of 8 pixels, deeper than any way out along the edge.
BODY = 16, 8  # The ground a character takes up. Its position is the top left corner.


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
        table = image.put(pointers(sets))
        return numbers, table


def trim(layers, palette):
    """Give the rarest tiles of a map that has too many the pixels of the most similar ones."""
    def name(tile):  # One name for all mirror images.
        return min(flip(tile, across, down) for _, across, down in FLIPS)

    def distance(a, b):  # A see-through pixel is never like a solid one.
        return sum(1 << 20 if not p or not q else sum((m - n)**2 for m, n in
                                                      zip(palette[p], palette[q]))
                   for p, q in zip(a, b) if p != q)

    names = {tile: name(tile) for layer in layers for tile in layer}
    counts = Counter(names[tile] for layer in layers for tile in layer)
    extra = len(counts.keys() | {bytes(64)}) - MOST_TILES
    if extra <= 0:
        return layers
    order = sorted(counts, key=lambda tile: (counts[tile], tile))
    rare, common = order[:3*extra], order[3*extra:]
    nearest = {tile: min((distance(tile, other), other) for other in common) for tile in rare}
    swaps = {tile: nearest[tile][1] for tile in sorted(rare, key=nearest.get)[:extra]}

    def swap(tile):
        for _, across, down in FLIPS:
            if (same := flip(tile, across, down)) in swaps:
                return flip(swaps[same], across, down)
        return tile

    new = {tile: swap(tile) for tile in names}
    return [[new[tile] for tile in layer] for layer in layers]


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


def grid_of(cells, width):
    allowed = [(i % width, i // width) for i, free in enumerate(cells) if free]
    return map_collision.with_cells(bytes(map_collision.GRID_BYTES), allowed, True)


def put_grid(image, cells, width):
    return image.put(map_collision.encode(grid_of(cells, width)))


def joined_exit(area, facing, place, spot, kind=JOINED):
    """An exit to a place (group, number), given as left, top, right and bottom."""
    return pack('<2I4H4B2H', kind, EXIT_EVENT, *area, facing, *place, 0, *spot)


def door(area, facing, place, spot):
    """An exit that leads to one spot, wherever Goku walks through it."""
    # The game moves him one step further in the direction he faces.
    x, y = STEP[facing]
    return joined_exit(area, facing, place, (spot[0] - x, spot[1] - y), DOOR)


class Picture:
    """One layer of one of this game's own maps, pixel by pixel."""

    def __init__(self, image, key, slot):
        self.image = image
        self.record = image.follow(image.follow(find_map(image, key) + GRAPHICS))
        self.layer = image.follow(self.record + LAYERS + 4*slot)
        steps = self.unpack(image.follow(self.record + TILES), 4096)
        self.numbers, last = [], -1
        for step, in iter_unpack('<H', steps):
            last += step + 1
            self.numbers.append(last)
        self.table = image.follow(self.record + TILES + 4)
        self.sets, self.chunks = {}, {}

    def unpack(self, at, most):
        return webfoot_lz.unpack(self.image.data, at, maximum_output=most).data

    def find(self, x, y):
        """The set that a pixel is in, and where."""
        n = y//8//CHUNK*self.image.data[self.layer + 0x14] + x//8//CHUNK
        if n not in self.chunks:
            at = self.image.follow(self.layer + LAYER_SIZE + 4*n)
            self.chunks[n] = unpack_from('<1024H', self.unpack(at, 2048))
        entry = self.chunks[n][y//8 % CHUNK*CHUNK + x//8 % CHUNK]
        which, tile = divmod(self.numbers[entry & 0x3FF], SET_TILES)
        if which not in self.sets:
            at = self.image.follow(self.table + 4*which)
            self.sets[which] = bytearray(self.unpack(at, SET_TILES*64))
        column = 7 - x % 8 if entry & 0x400 else x % 8
        row = 7 - y % 8 if entry & 0x800 else y % 8
        return which, 64*tile + 8*row + column

    def color(self, x, y):
        which, at = self.find(x, y)
        return self.sets[which][at]

    def paint(self, pixels):
        """Change the colors of {(x, y): color} on this map only."""
        spots = {self.find(x, y): color for (x, y), color in pixels.items()}
        for (which, at), color in spots.items():
            self.sets[which][at] = color
        if any(self.color(*spot) != color for spot, color in pixels.items()):
            raise ValueError('Two parts of the picture share a tile')
        count = max(self.numbers)//SET_TILES + 1
        table = bytearray(self.image.data[self.table:self.table + 4*count])
        for which in {which for which, _ in spots}:
            pack_into('<I', table, 4*which,
                      BASE + self.image.put(packed(bytes(self.sets[which]))))
        self.table = self.image.put(table)
        self.image.point(self.record + TILES + 4, self.table)


def read_pad(image):
    """The picture of a save pad as {(x, y) from its middle: color}."""
    picture, pad = Picture(image, HFIL_LANDING, BEHIND), {}
    for y in range(-PAD_HEIGHT//2, PAD_HEIGHT//2):
        for x in range(-PAD_WIDTH//2, PAD_WIDTH//2):
            if color := picture.color(PAD[0] + x, PAD[1] + y):
                pad[x, y] = color
    return pad


def stamp(tiles, width, pixels, spot):
    """Draw pixels over a layer of tiles."""
    changed = {}
    for (x, y), color in pixels.items():
        x, y = spot[0] + x, spot[1] + y
        at = y//8*width + x//8
        changed.setdefault(at, bytearray(tiles[at]))[y % 8*8 + x % 8] = color
    for at, tile in changed.items():
        tiles[at] = bytes(tile)


def replace_map(image, place, source, exits, pads=()):
    """Give a map new graphics, walls and exits. `place` is its Place, `source` a log1.Map.

    Save pads are drawn on open ground, given by their middles.
    """
    variants = image.follow(place.at + GRAPHICS)
    record = bytearray(image.data[image.follow(variants):][:RECORD_SIZE])
    palette = [tuple(image.data[PALETTE + 3*i:][:3]) for i in range(256)]
    colors = match(source.colors, palette)
    tiles = TileList()
    layers = [[tile.translate(colors) for tile in layer] for layer in source.layers]
    for spot in pads:
        stamp(layers[BEHIND], source.width, read_pad(image), spot)
        place.save_pad(spot)
    for slot, layer in enumerate(trim(layers, palette)):
        at = put_layer(image, tiles, layer, source.width, source.height)
        pack_into('<I', record, LAYERS + 4*slot, BASE + at)
    record[:len(DRAWING)] = DRAWING
    # Zero would let the view leave a map that is just as big as the screen.
    pack_into('<2H', record, SCROLL, max(1, 8*source.width - VIEW[0]),
              max(1, 8*source.height - VIEW[1]))
    pack_into('<2I', record, MOVING_TILES, 0, 0)
    # Signs, chairs and the like of the old map. A barrier without its furniture stops the game.
    pack_into('<3I', record, FURNITURE, 0, 0, 0)
    image.data[place.at + BARRIERS] = 0
    pack_into('<I', record, FRONT_LAYER, NO_LAYER)
    pack_into('<2I', record, WALLS, *(BASE + put_grid(image, cells, source.width)
                                      for cells in (source.walk, source.shots)))
    listed = image.put(pointers([image.put(exit) for exit in exits]))
    pack_into('<2I', record, EXITS, len(exits), BASE + listed)
    pack_into('<2I', record, TILES, *(BASE + at for at in tiles.save(image)))
    image.point(variants, image.put(record))


def wall_off(image, place, blocked):
    """Stop walkers wherever `blocked(x, y)` says so for a cell of 8 pixels."""
    record = image.follow(image.follow(place.at + GRAPHICS))
    walls = map_collision.read_grid(bytes(image.data), BASE + record, map_collision.WALK).grid
    cells = [(x, y) for x in range(256) for y in range(256) if blocked(x, y)]
    walls = map_collision.encode(map_collision.with_cells(walls, cells, False))
    pack_into('<I', image.data, record + WALLS, BASE + image.put(walls))


def map_size(image, record):
    scroll = unpack_from('<2H', image.data, record + SCROLL)
    return [(a + b)//8*8 for a, b in zip(scroll, VIEW)]


def open_air(image, place, cells=None, closed=()):
    """Make the grid of where Goku can fly, and return where it is.

    It starts from `cells`, a flying grid of the original's, or else from the grid for shots, which
    is open over water. `closed` lists areas to keep him out of: left, top, right and bottom. Doors
    are closed too, and so is the edge of the map except where he could walk. Otherwise he could
    leave over water, and stand in it on the next map.
    """
    record = image.follow(image.follow(place.at + GRAPHICS))
    width, height = (size//8 for size in map_size(image, record))
    walk, air = (map_collision.read_grid(bytes(image.data), BASE + record, kind).grid
                 for kind in (map_collision.WALK, map_collision.SECOND))
    if cells:
        air = grid_of(cells, width)

    def inland(x, y):
        return EDGE <= x < width - EDGE and EDGE <= y < height - EDGE

    doors = [area for area in (unpack_from('<4H', image.data, at + 8) for at in place.exits())
             if inland(area[0]//8, area[1]//8) and inland(area[2]//8, area[3]//8)]
    shut = [(x, y) for x in range(width) for y in range(height)
            if any(left < 8*x + 8 and 8*x < right and top < 8*y + 8 and 8*y < bottom
                   for left, top, right, bottom in (*closed, *doors))
            or not (inland(x, y) or map_collision.walkable(walk, x, y))]
    # Unlike the grids of a map, this one is read where it lies, so it isn't packed.
    return image.put(map_collision.with_cells(air, shut, False))


def keep_in_reach(image, place):
    """Wall off the edge of a map where Goku fights someone strong.

    A blow could knock an enemy so far into a way out that Goku left the map before he could hit
    him again. The ways out now begin just inside the new walls, so only they lead Goku away.
    """
    record = image.follow(image.follow(place.at + GRAPHICS))
    width, height = map_size(image, record)
    wall_off(image, place, lambda x, y: not (
        RIM <= 8*x < width - RIM and RIM <= 8*y < height - RIM))
    near, right, bottom = RIM + 4, width - RIM - BODY[0] - 4, height - RIM - BODY[1] - 4
    for at in place.exits():
        area, facing = list(unpack_from('<4H', image.data, at + 8)), image.data[at+16] & 3
        side, least = {LEFT: (2, near), UP: (3, near), RIGHT: (0, right), DOWN: (1, bottom)}[facing]
        area[side] = (max if facing in (LEFT, UP) else min)(area[side], least)
        pack_into('<4H', image.data, at + 8, *area)
