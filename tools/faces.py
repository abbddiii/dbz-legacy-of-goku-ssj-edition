"""Append the two original island portraits to the verified roster proof."""
from hashlib import sha256
from struct import pack, pack_into, unpack_from

from roster import ALGE, BASE, root, read_images
from tools.webfoot import donor_resources as dr
from tools.webfoot.formats import bps, webfoot_lz
from tools.webfoot.formats.sprite_graphics import decode_palette, expand_bgr555, unswizzle_tiles

ROSTER = '60c174496b3e624bb854aaa4a33b5659650c8f4cdec31237dbec4227576e2ad0'
# Runtime character, LOG1 portrait index, expected LOG1 record, new BG3E slot.
FACES = ((308, 11, 0x53BA40, 164), (309, 49, 0x53DF0C, 165))


def decode_tiles(data, pos):
    """Decode a BIOS type 0x10 stream of 16 4bpp tiles."""
    if data[pos:pos+4] != bytes.fromhex('10000200'):
        raise ValueError('Expected a 512-byte LZ77 portrait')
    pos += 4
    out = bytearray()
    while len(out) < 512:
        flags = data[pos]
        pos += 1
        for bit in range(7, -1, -1):
            if flags & (1 << bit):
                a, b = data[pos:pos+2]
                pos += 2
                distance = 1 + ((a & 15) << 8) + b
                if distance > len(out):
                    raise ValueError('Invalid tile backreference')
                for _ in range((a >> 4) + 3):
                    out.append(out[-distance])
            else:
                out.append(data[pos])
                pos += 1
            if len(out) >= 512:
                break
    if len(out) != 512:
        raise ValueError('Portrait overflow')
    return unswizzle_tiles(bytes(out), 32, 32, colour_256=False)


def convert(src, index, expected, palette):
    record = unpack_from('<I', src, 0x15A4E8 + 4*index)[0] - BASE
    colors, tiles, method = unpack_from('<III', src, record)
    if record != expected or method != 8:
        raise ValueError('Unknown source portrait')
    pixels = decode_tiles(src, tiles - BASE)
    lookup = {0: 0}
    changes = 0
    for color in sorted(set(pixels) - {0}):
        word = unpack_from('<H', src, colors - BASE + 2*color)[0]
        rgb = expand_bgr555(word & 0x7fff)
        best = min(range(1, 256), key=lambda j: sum((a-b)**2 for a,b in zip(rgb, palette[j])))
        changes += palette[best] != rgb
        lookup[color] = best
    print(index, 'remapped', changes, 'of', len(lookup)-1, 'opaque colors')
    return bytes(lookup[pixels[(y//2)*32 + x//2]] for y in range(64) for x in range(64))


def build(parent, src):
    if sha256(parent).hexdigest() != ROSTER or sha256(src).hexdigest() != ALGE:
        raise ValueError('Expected verified roster and ALGE')
    image = bytearray(parent)
    old = dr.portrait_array_base(parent) - BASE
    table = bytearray(parent[old:old+164*4])
    palette = decode_palette(parent, 0x5652C).rgb
    placements = unpack_from('<I', parent, 0x808704)[0] - BASE
    lines = {}
    for ptr in unpack_from('<4I', parent, placements):
        talk, actor = unpack_from('<II', parent, ptr - BASE + 12)
        lines[actor] = unpack_from('<I', parent, talk - BASE)[0] - BASE
    start = 0x920000
    graphics = bytearray()
    for actor, index, record, slot in FACES:
        at = lines[actor]
        if parent[at:at+4] != bytes.fromhex('01000500') or len(table) != slot*4:
            raise ValueError('Unexpected speech record or table')
        image[at+3] = slot
        table.extend(pack('<I', BASE + start + (164+len(FACES))*4 + len(graphics)))
        graphics.extend(webfoot_lz.build_stored(convert(src, index, record, palette)))
    block = table + graphics
    if parent[start:start+len(block)] != bytes([255])*len(block):
        raise ValueError('Occupied portrait extension')
    image[start:start+len(block)] = block
    pack_into('<I', image, dr.PORTRAIT_ARRAY_POOL_WORD - BASE, BASE + start)
    return bytes(image)


if __name__ == '__main__':
    out = root / 'build'
    base, _ = dr.load_donor(root / 'local/base.gba')
    target = build((out / 'roster.gba').read_bytes(), read_images()[ALGE].data)
    patch = bps.encode(base, target)
    if bps.apply(base, patch) != target:
        raise ValueError('BPS round trip failed')
    for suffix, data in [('gba', target), ('bps', patch)]:
        (out / f'faces.{suffix}').write_bytes(data)
        print(suffix, sha256(data).hexdigest())
