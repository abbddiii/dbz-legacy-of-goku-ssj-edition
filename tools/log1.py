"""Decode characters, portraits and maps from The Legacy of Goku."""
from itertools import accumulate
from struct import pack, unpack_from
from typing import NamedTuple

from art import Piece
from rom import BASE
from tools.webfoot.formats.sprite_graphics import expand_bgr555, unswizzle_tiles

ART, PORTRAITS = 0x5C0C80, 0x15A4E8
ART_COLORS, ART_POSES = 36, 40
HUFFMAN, LZ77, RUNS, DIFFERENCES = 16, 8, 4, 1  # The console's own compression formats.
MAPS, MAP_COUNT, MAP_SIZE = 0x1C7C48, 42, 52
SCREEN = 30, 20  # Maps are made of screens this many tiles wide and high.
# Where a map's shared tiles and its screens' own tiles go in video memory.
SHARED_TILES, OWN_TILES = 146, 346
FLIP_X, FLIP_Y = 0x400, 0x800
CONTENTS, REGIONS = 20, 24  # Fields of a map's row and of the list of what is on it.
EXIT = 0x0800356D


def unpack_lz77(data):
    size, at, out = unpack_from('<I', data)[0] >> 8, 4, bytearray()
    while len(out) < size:
        flags, at = data[at], at + 1
        for bit in range(7, -1, -1):
            if flags >> bit & 1:
                high, low = data[at:at+2]
                at += 2
                back = ((high & 15) << 8 | low) + 1
                for _ in range((high >> 4) + 3):
                    out.append(out[-back])
            else:
                out.append(data[at])
                at += 1
            if len(out) >= size:
                break
    return bytes(out[:size])


def pack_lz77(data):
    """Pack for unpack_lz77() and for the console, which writes pairs of bytes to its screen."""
    out, seen, at = bytearray(pack('<I', len(data) << 8 | 0x10)), {}, 0
    while at < len(data):
        flags, start = 0, len(out)
        out.append(0)
        for bit in range(7, -1, -1):
            if at >= len(data):
                break
            length, back = find_repeat(data, at, seen)
            if length:
                flags |= 1 << bit
                out += pack('>H', length - 3 << 12 | back - 1)
            else:
                length = 1
                out.append(data[at])
            for i in range(at, at + length):
                seen.setdefault(data[i:i+3], []).append(i)
            at += length
        out[start] = flags
    return bytes(out)


def find_repeat(data, at, seen, tries=6):
    """The longest repeat of what starts here among the last few, and how far back it is."""
    best = 0, 0
    for start in reversed(seen.get(data[at:at+3], ())[-tries:]):
        if not 1 < at - start <= 0x1000:
            continue
        length = 3
        while length < 18 and data[at+length:at+length+1] == data[start+length:start+length+1]:
            length += 1
        best = max(best, (min(length, len(data) - at), at - start))
    return best if best[0] >= 3 else (0, 0)


def unpack_runs(data):
    size, at, out = unpack_from('<I', data)[0] >> 8, 4, bytearray()
    while len(out) < size:
        flag, at = data[at], at + 1
        if flag & 128:
            out += data[at:at+1] * ((flag & 127) + 3)
            at += 1
        else:
            out += data[at:at+flag+1]
            at += flag + 1
    return bytes(out[:size])


def unpack_huffman(data):
    """Codes stand for whole bytes, or for halves with the low one first."""
    halves = data[0] & 15 == 4
    size, root, out = unpack_from('<I', data)[0] >> 8, 5, []
    count = 2*size if halves else size
    at, node = 4 + (data[4] + 1)*2, root
    while len(out) < count:
        word, at = unpack_from('<I', data, at)[0], at + 4
        for bit in range(31, -1, -1):
            right = word >> bit & 1
            is_leaf = data[node] & (64 if right else 128)
            node = (node & ~1) + (data[node] & 63)*2 + 2 + right
            if is_leaf:
                out.append(data[node])
                node = root
    if not halves:
        return bytes(out[:size])
    return bytes(out[i] | out[i+1] << 4 for i in range(0, 2*size, 2))


def unpack_differences(data):
    return bytes(n & 255 for n in accumulate(data[4:]))


def unpack(raw, layers):
    for layer, step in ((HUFFMAN, unpack_huffman), (LZ77, unpack_lz77), (RUNS, unpack_runs),
                        (DIFFERENCES, unpack_differences)):
        if layers & layer:
            raw = step(raw)
    return raw


def pointer(data, at):
    return unpack_from('<I', data, at)[0] - BASE


def colors(data, at, count=16):
    return [expand_bgr555(n & 0x7FFF) for n in unpack_from(f'<{count}H', data, at)]


def portrait(data, index):
    """The pixels and colors of a 32x32 portrait."""
    palette, tiles, layers = unpack_from('<3I', data, pointer(data, PORTRAITS + 4*index))
    raw = unpack(data[tiles-BASE:tiles-BASE+1024], layers)
    if len(raw) != 512:
        raise ValueError(f'Portrait {index} is not 32x32')
    return unswizzle_tiles(raw, 32, 32, colour_256=False), colors(data, palette - BASE)


def art_colors(data, art):
    return colors(data, pointer(data, pointer(data, ART + 4*art) + ART_COLORS))


def pose(data, art, number, order):
    """Frames of a pose in the given order, each a piece per facing."""
    table = pointer(data, pointer(data, ART + 4*art) + ART_POSES) + 16*number
    frames = []
    for frame in order:
        pieces = []
        for facing in range(4):
            record = pointer(data, table + 4*facing)
            x, y, width, height = unpack_from('<2h2H', data, record)
            size = width*height//2
            tiles = pointer(data, record + 12) + frame*size
            pixels = unswizzle_tiles(data[tiles:tiles+size], width, height, colour_256=False)
            pieces.append(Piece(x, y, width, height, bool(data[record+9] & 8), pixels))
        frames.append(pieces)
    return frames


class Map(NamedTuple):
    """A map in tiles. A layer is a list of 8x8 tiles, row by row, one color per byte."""
    width: int
    height: int
    layers: list  # In front of characters, behind them, and the ground.
    walk: list  # Whether someone can stand on each tile.
    air: list  # Whether Goku can fly over it.
    shots: list  # Whether an energy attack can cross it.
    colors: list


def flip(tile, across, down):
    rows = [tile[i:i+8] for i in range(0, 64, 8)]
    if across:
        rows = [row[::-1] for row in rows]
    return b''.join(rows[::-1] if down else rows)


def crop(source, left, top, right, bottom):
    """A part of a map, given in tiles."""
    def cut(tiles):
        return [tile for y in range(top, bottom)
                for tile in tiles[y*source.width + left:y*source.width + right]]

    return Map(right - left, bottom - top, [cut(layer) for layer in source.layers],
               cut(source.walk), cut(source.air), cut(source.shots), source.colors)


def tile_set(data, record):
    address, layers = unpack_from('<2I', data, record)
    raw = unpack(data[address-BASE:address-BASE+0x10000], layers)
    return [raw[i:i+64] for i in range(0, len(raw) - 63, 64)]


def read_exits(data, number):
    """The exits of a map as (area, the map they lead to, the spot there)."""
    contents = pointer(data, MAPS + MAP_SIZE*number + CONTENTS)
    count, regions = unpack_from('<2I', data, contents + REGIONS)
    records = [pointer(data, regions - BASE + 4*i) for i in range(count)]
    exits = [unpack_from('<I4h4H', data, at) for at in records]
    return [(tuple(exit[1:5]), exit[6], tuple(exit[7:])) for exit in exits if exit[0] == EXIT]


def read_map(data, number):
    row = MAPS + MAP_SIZE*number
    across, down, width, height = unpack_from('<4H', data, row)
    walk, air, shots, _, own, own_sets, *layers, palette, shared = (
        n - BASE for n in unpack_from('<11I', data, row + 8))
    blank = bytes(64)
    common = [blank]*SHARED_TILES + tile_set(data, shared)
    sets, cache = {0: common}, {}

    def tile(which, entry):
        if (which, entry) not in cache:
            if which not in sets:
                own_set = pointer(data, own_sets + 4*(which - 1))
                sets[which] = common[:OWN_TILES] + tile_set(data, own_set)
            pixels = sets[which][entry & 0x3FF] if entry & 0x3FF < len(sets[which]) else blank
            cache[which, entry] = flip(pixels, entry & FLIP_X, entry & FLIP_Y)
        return cache[which, entry]

    def layer(screens):
        tiles = [blank]*(width*height)
        for n in range(across*down):
            at = pointer(data, screens + 4*n)
            if at < 0:  # Nothing on this screen.
                continue
            entries = unpack_from(f'<{SCREEN[0]*SCREEN[1]}H', data, at)
            left, top = n % across * SCREEN[0], n // across * SCREEN[1]
            for i, entry in enumerate(entries):
                x, y = left + i % SCREEN[0], top + i // SCREEN[0]
                tiles[y*width + x] = tile(data[own + n], entry)
        return tiles

    def grid(at):
        return [bool(data[at + (i >> 3)] >> (i & 7) & 1) for i in range(width*height)]

    return Map(width, height, [layer(at) for at in layers], grid(walk), grid(air), grid(shots),
               colors(data, palette, 256))
