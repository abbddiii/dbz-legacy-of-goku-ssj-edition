"""Add independent LOG1 overworld actors to the hash-pinned Kame House proof."""
from hashlib import sha256
from struct import pack, pack_into, unpack_from
from capacity import PROOF, BASE
from sprite_inventory import root, read_images
from tools.creator.model.library import _png
from tools.webfoot import conversations, donor_resources, sprite_import
from tools.webfoot.handles import DialogueHandle
from tools.webfoot.formats import bps, webfoot_lz
from tools.webfoot.formats.sprite_graphics import (
    decode_palette, expand_bgr555, swizzle_tiles, unswizzle_tiles,
)

ALGE = '3ba9919e26704b0f5fdc2bfabc7f7a0404c71413761d38abcd94224c3bd4b1b9'
COUNTS = (2, 4)
# Name, original art number, spawn, wander rectangle, original test dialogue.
CAST = (
    ('bulma', 6, (344, 368), (312, 344, 368, 392), "Goku! Is that your son?"),
    ('gohan', 29, (392, 416), (368, 392, 424, 440), "Dad, can I go see the turtle?"),
)


class Arena:
    """Allocate only inside a verified blank area below the portrait extension."""
    def __init__(self, image):
        self.data = bytearray(image)
        self.next = 0x900000
        self.end = len(image) - 8192
        if image[self.next:self.end] != b'\xff' * (self.end - self.next):
            raise ValueError('Expected unused extension space')

    def put(self, payload):
        start = self.next
        self.next = (start + len(payload) + 3) & ~3
        if self.next > self.end:
            raise ValueError('No space for new actor')
        self.data[start:start+len(payload)] = payload
        return BASE + start


def frames(src, art_id, palette):
    """Read 4bpp state runs and convert them to centered BG3E 8bpp cells."""
    art = sprite_import.read_log1_art(src, 0x085C0C80, art_id, [0, 1])
    colors = [expand_bgr555(src.u16(art.palette + i*2)) for i in range(16)]
    mapping = [0] + [min(range(1, 256), key=lambda i: sum(
        (a-b)**2 for a, b in zip(rgb, palette[i]))) for rgb in colors[1:]]
    if art_id == 6:
        # Keep the three blue hair shades distinct. Pure RGB distance picked green and grey.
        mapping[7:10] = [180, 173, 71]
    used = set()
    for slot, count in enumerate(COUNTS):
        group = []
        for direction, cell in enumerate(art.states[slot]):
            if (cell.width, cell.height, cell.tiles, cell.x, cell.y) != (16, 32, 8, 0, -24):
                raise ValueError('Only 16x32 single-piece actors are supported')
            record = src.u32(art.animation_table + 16*slot + 4*direction)
            tiles = src.u32(record + 12)
            facing = []
            for frame in range(count):
                indices = unswizzle_tiles(src.span(tiles + frame*256, 256), 16, 32, colour_256=False)
                used.update(indices)
                pixels = bytearray(1024)
                for pos, value in enumerate(indices):
                    y, x = divmod(pos, 16)
                    pixels[32*y + 8 + (15-x if cell.horizontal_flip else x)] = mapping[value]
                facing.append(bytes(pixels))
            group.append(facing)
        yield group
    used.discard(0)
    changes = sum(colors[i] != palette[mapping[i]] for i in used)
    print('Art', art_id, 'palette approximations', changes, 'of', len(used))


def make_actor(arena, name, groups, palette):
    # Clone geometry and timing header from the tested 32x32 walking NPC.
    header = arena.data[0x801DD8:0x801E2C]
    geometry = arena.data[0x801E9C:0x801EAC]
    animations = []
    for slot, group in enumerate(groups):
        count = COUNTS[slot]
        sheet = bytearray()
        for y in range(32):
            for facing in group:
                for cell in facing:
                    for i in cell[y*32:y*32+32]:
                        sheet.extend((*palette[i], 255 if i else 0))
        (root / 'local' / f'{name}-{slot}.png').write_bytes(_png(128*count, 32, sheet))
        # Runtime animation pointers are frame-major, preview sheets direction-major.
        records = []
        for n in range(count):
            for facing in group:
                raw = swizzle_tiles(facing[n], 32, 32, colour_256=True)
                container = arena.put(webfoot_lz.build_stored(raw))
                records.append(arena.put(geometry + pack('<I', container)))
        animations.append(arena.put(pack('<I', count) + b''.join(pack('<I', p) for p in records)))
    return arena.put(header + pack('<II', *animations))


def build(image, src):
    if sha256(image).hexdigest() != PROOF or src.sha256 != ALGE:
        raise ValueError('Requires the pinned portrait proof and original ALGE')
    arena = Arena(image)
    palette = decode_palette(image, 0x5652C).rgb
    registry = bytearray(image[0x801930:0x801930+298*4])
    # Retain Krillin and Roshi. Replace the test Bulma, then add Gohan.
    actors = list(unpack_from('<III', image, 0x802220))[1:]
    # Keep all existing handles stable by appending to the authored text container.
    table = unpack_from('<I', image, 0x123CC)[0] - BASE
    selector = 7
    entry = table + 4 * selector
    old_text = unpack_from('<I', image, entry)[0] - BASE
    text = bytearray(webfoot_lz.unpack(image, old_text).data)
    for name, art_id, position, box, speech in CAST:
        sprite_id = 10 + len(registry)//4
        actor = make_actor(arena, name, frames(src, art_id, palette), palette)
        registry.extend(pack('<I', actor))
        record = bytearray(image[0x802248:0x802264])
        movement = image[0x802264:0x80226C] + pack('<4H', *box)
        raw = conversations.encode(speech).encode('utf-16-le')
        handle = DialogueHandle(selector, len(text), len(raw)).encode()
        text.extend(raw)
        line = pack('<HBBI', 1, conversations.SPEECH, 0, handle)
        conversation = arena.put(pack('<II', arena.put(line), 0))
        pack_into('<HHII', record, 8, *position, conversation, sprite_id)
        pack_into('<I', record, 24, arena.put(movement))
        actors.append(arena.put(record))
        print(name, 'runtime ID', sprite_id, 'definition', hex(actor))
    if len(text) > conversations.CONTAINER_BYTES:
        raise ValueError('Dialogue container overflow')
    packed = webfoot_lz.pack(bytes(text))
    webfoot_lz.validate_retail_termination(packed)
    pack_into('<I', arena.data, entry, arena.put(packed))
    address = arena.put(registry)
    for ref in (0x3C0, 0x1715C):
        pack_into('<I', arena.data, ref, address)
    arena.data[0x8086F4] = len(actors)
    pack_into('<I', arena.data, 0x808704, arena.put(b''.join(pack('<I', p) for p in actors)))
    return bytes(arena.data)


if __name__ == '__main__':
    out = root / 'build'
    source, _ = donor_resources.load_donor(root / 'local/base.gba')
    target = build((out / 'portrait.gba').read_bytes(), read_images()[ALGE])
    patch = bps.encode(source, target)
    if bps.apply(source, patch) != target:
        raise ValueError('BPS round trip failed')
    for suffix, data in [('gba', target), ('bps', patch)]:
        (out / f'roster.{suffix}').write_bytes(data)
        print(suffix, sha256(data).hexdigest())
