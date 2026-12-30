"""Add one portrait to the pinned early-Krillin proof, preserving native slots."""
from hashlib import sha256
from struct import pack, unpack_from
from sprite_inventory import root, read_images
from tools.webfoot import donor_resources as dr
from tools.webfoot.formats import bps, webfoot_lz as lz
from tools.webfoot.formats.sprite_graphics import expand_bgr555, decode_palette

BASE = 0x08000000
BUILD = '26f6fe887de686355d7cf8c6cd630705f4373e42aa4904d62c04ff7d56a0b157'
ALFE = '6e6c370c339ec9171cb1956adf837a0d342a197f78964882ef46c3086656ff75'


def portrait(data, donor):
    # Index 65 of the observed contiguous 107-pointer run, visually checked.
    address, = unpack_from('<I', donor, 0x3EC9F4 + 65 * 4)
    if address != BASE + 0x6C018C:
        raise ValueError('Unexpected donor pointer')
    raw = lz.unpack(donor, address - BASE, maximum_output=4096).data
    if len(raw) != 4096:
        raise ValueError('Expected 64x64 portrait')
    palette = decode_palette(data, 0x5652C).rgb
    mapping = {0: 0}
    changes = 0
    for index in sorted(set(raw) - {0}):
        word, = unpack_from('<H', donor, 0x1DA6C8 + index * 2)
        rgb = expand_bgr555(word)
        best = min(range(1, 256), key=lambda i: sum((a-b)**2 for a,b in zip(rgb, palette[i])))
        changes += palette[best] != rgb
        mapping[index] = best
    print('Remapped', changes, 'of', len(mapping)-1, 'opaque portrait indices')
    return bytes(mapping[i] for i in raw)


def extend(data, donor):
    if sha256(data).hexdigest() != BUILD or sha256(donor).hexdigest() != ALFE:
        raise ValueError('Layout requires the verified Krillin trial and ALFE')
    old = dr.portrait_array_base(data) - BASE
    slot = dr.PORTRAIT_SLOT_LAST + 1
    table = data[old:old+4*slot]
    start = len(data) - 8192
    face = start + len(table) + 4
    payload = lz.build_stored(portrait(data, donor))
    # First speech of evt-2, between the Bulma and Roshi talk records.
    speech = 0x802100
    if data[speech:speech+8] != bytes.fromhex('0100050087078003') or data[start:] != b'\xff'*8192:
        raise ValueError('Unexpected event or occupied tail')
    result = bytearray(data)
    result[start:face] = table + pack('<I', BASE+face)
    result[face:face+len(payload)] = payload
    pool = dr.PORTRAIT_ARRAY_POOL_WORD - BASE
    result[pool:pool+4] = pack('<I', BASE+start)
    result[speech+3] = slot
    if len(result) != len(data) or result[start:start+len(table)] != table:
        raise ValueError('Native table changed')
    return bytes(result)


if __name__ == '__main__':
    out = root / 'build'
    source, _ = dr.load_donor(root / 'local/base.gba')
    target = extend((out / 'krillin.gba').read_bytes(), read_images()[ALFE].data)
    patch = bps.encode(source, target)
    if bps.apply(source, patch) != target:
        raise ValueError('BPS round trip failed')
    for suffix, content in [('gba', target), ('bps', patch)]:
        (out / f'portrait.{suffix}').write_bytes(content)
        print(suffix, sha256(content).hexdigest())
