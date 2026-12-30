"""Decode characters and portraits from The Legacy of Goku."""
from struct import unpack_from

from art import Piece
from rom import BASE
from tools.webfoot.formats.sprite_graphics import expand_bgr555, unswizzle_tiles

ART, PORTRAITS = 0x5C0C80, 0x15A4E8
ART_COLORS, ART_POSES = 36, 40
HUFFMAN, LZ77, RUNS = 16, 8, 4  # The console's own compression formats.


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
    size, root, out = unpack_from('<I', data)[0] >> 8, 5, []
    at, node = 4 + (data[4] + 1)*2, root
    while len(out) < 2*size:
        word, at = unpack_from('<I', data, at)[0], at + 4
        for bit in range(31, -1, -1):
            right = word >> bit & 1
            is_leaf = data[node] & (64 if right else 128)
            node = (node & ~1) + (data[node] & 63)*2 + 2 + right
            if is_leaf:
                out.append(data[node] & 15)
                node = root
    return bytes(out[i] | out[i+1] << 4 for i in range(0, 2*size, 2))


def pointer(data, at):
    return unpack_from('<I', data, at)[0] - BASE


def colors(data, at):
    return [expand_bgr555(n & 0x7FFF) for n in unpack_from('<16H', data, at)]


def portrait(data, index):
    """The pixels and colors of a 32x32 portrait."""
    palette, tiles, layers = unpack_from('<3I', data, pointer(data, PORTRAITS + 4*index))
    raw = data[tiles-BASE:tiles-BASE+1024]
    for layer, unpack in ((HUFFMAN, unpack_huffman), (LZ77, unpack_lz77), (RUNS, unpack_runs)):
        if layers & layer:
            raw = unpack(raw)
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
