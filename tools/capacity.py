"""A/B test a second appended sprite identity on the pinned portrait proof."""
from hashlib import sha256
from struct import pack, unpack_from
from sprite_inventory import root

BASE = 0x08000000
PROOF = 'fb537d0efb9cd9f5d00710353a434129a0ec8e4df171475e6a4af0b2658dd136'


def probe(image, model):
    if sha256(image).hexdigest() != PROOF or model not in (31, 212):
        raise ValueError('Expected the portrait proof and a known test model')
    refs = (0x3C0, 0x1715C)
    old = 0x801930
    new = len(image) - 16384
    npc_sprite = 0x80223C
    count = 298
    if any(unpack_from('<I', image, pos)[0] != BASE+old for pos in refs):
        raise ValueError('Registry changed')
    if unpack_from('<I', image, npc_sprite)[0] != 41:
        raise ValueError('Expected Bulma in the test slot')
    # Keep ids 10..307 intact. ID 308 owns a cloned actor header and
    # pointer list. Animation resources stay shared for this capacity test.
    registry = image[old:old+4*count]
    at = unpack_from('<I', registry, 4*model)[0] - BASE
    clone = image[at:at+84+4*image[at]]
    actor = new + 4*(count+1)
    block = registry + pack('<I', BASE+actor) + clone
    if image[new:new+len(block)] != bytes([255])*len(block):
        raise ValueError('Reserved range occupied')
    result = bytearray(image)
    result[new:new+len(block)] = block
    for pos in refs:
        result[pos:pos+4] = pack('<I', BASE+new)
    result[npc_sprite:npc_sprite+4] = pack('<I', count+10)
    return bytes(result)


if __name__ == '__main__':
    out = root / 'build'
    source = (out / 'portrait.gba').read_bytes()
    for model in (31, 212):
        data = probe(source, model)
        (out / f'probe{model}.gba').write_bytes(data)
        print(model, sha256(data).hexdigest())
