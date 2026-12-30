"""Play build/start.gba from an erased save in headless mGBA and check the opening state.

Reads emulated memory, so it does not depend on a particular core build. Pass a libretro
mGBA core to override the default. Captures go to local/start-*.png for visual review.
"""
import argparse
import ctypes as c
import struct
import zlib
from hashlib import sha256
from pathlib import Path

root = Path(__file__).resolve().parents[1]
size, ptr, uint = c.c_size_t, c.c_void_p, c.c_uint
B, START, UP, DOWN, LEFT, RIGHT, A, L = 0, 3, 4, 5, 6, 7, 8, 10
SAVE, MAP, SCROLL = 0x03001068, 0x0300197C, 0x04000010
GOKU = SAVE + 0x4F8


class Game(c.Structure):
    _fields_ = [('path', c.c_char_p), ('data', ptr), ('size', size), ('meta', c.c_char_p)]


class Descriptor(c.Structure):
    _fields_ = [('flags', c.c_uint64), ('ptr', ptr), ('offset', size), ('start', size),
                ('select', size), ('disconnect', size), ('length', size), ('space', ptr)]


class Layout(c.Structure):
    _fields_ = [('descs', c.POINTER(Descriptor)), ('count', uint)]


class Emulator:
    def __init__(self, core, raw):
        self.lib, self.keep, self.memory = c.CDLL(str(core)), [], {}
        self.keys, self.image, self.maps, self.frame = (), None, [], 0

        def register(name, result, *args):
            def wrap(fn):
                self.keep.append(c.CFUNCTYPE(result, *args)(fn))
                getattr(self.lib, 'retro_set_' + name)(self.keep[-1])
            return wrap

        @register('environment', c.c_bool, uint, ptr)
        def environment(command, data):
            if command & 0xFFFF == 36:
                layout = Layout.from_address(data)
                for d in layout.descs[:layout.count]:
                    if d.ptr:
                        self.memory[d.start] = (d.ptr + d.offset, d.length)
                return True
            return command == 10 and c.cast(data, c.POINTER(uint))[0] == 2

        @register('video_refresh', None, ptr, uint, uint, size)
        def video(data, w, h, pitch):
            if data:
                self.image = w, h, b''.join(c.string_at(data + y*pitch, 2*w) for y in range(h))

        register('audio_sample', None, c.c_short, c.c_short)(lambda left, right: None)
        register('audio_sample_batch', size, ptr, size)(lambda data, n: n)
        register('input_poll', None)(lambda: None)
        register('input_state', c.c_short, uint, uint, uint, uint)(
            lambda port, device, index, key: int(port == 0 and device == 1 and key in self.keys))
        self.buffer = c.create_string_buffer(raw, len(raw))
        self.lib.retro_init()
        self.lib.retro_load_game.restype = c.c_bool
        self.lib.retro_get_memory_data.restype = ptr
        self.lib.retro_get_memory_size.restype = size
        self.lib.retro_serialize_size.restype = size
        game = Game(b'start.gba', c.addressof(self.buffer), len(raw), None)
        if not self.lib.retro_load_game(c.byref(game)):
            raise SystemExit('load failed')

    def run(self, frames, *keys):
        self.keys = keys
        for _ in range(frames):
            self.lib.retro_run()
            self.frame += 1
            if self.here() not in self.maps[-1:]:
                self.maps.append(self.here())

    def tap(self, key, wait=60):
        self.run(5, key)
        self.run(wait)

    def read(self, address, n):
        for start, (data, length) in self.memory.items():
            if start <= address < start + length:
                return c.string_at(data + address - start, n)
        raise KeyError(hex(address))

    def write(self, address, data):
        for start, (memory, length) in self.memory.items():
            if start <= address < start + length:
                c.memmove(memory + address - start, data, len(data))
                return
        raise KeyError(hex(address))

    def here(self):
        return self.read(MAP, 2).hex()

    def battery(self):
        return c.string_at(self.lib.retro_get_memory_data(0), self.lib.retro_get_memory_size(0))

    def state(self):
        data = c.create_string_buffer(self.lib.retro_serialize_size())
        self.lib.retro_serialize(data, size(len(data)))
        return data.raw

    def restore(self, data):
        self.lib.retro_unserialize(data, size(len(data)))

    def capture(self, name):
        w, h, data = self.image
        rows = bytearray()
        for y in range(h):
            rows.append(0)
            for p in struct.unpack_from(f'<{w}H', data, 2*w*y):
                rows += bytes(((p >> 11)*255//31, ((p >> 5) & 63)*255//63, (p & 31)*255//31))

        def chunk(kind, body):
            return (struct.pack('>I', len(body)) + kind + body
                    + struct.pack('>I', zlib.crc32(kind + body)))
        (root / f'local/start-{name}.png').write_bytes(
            b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>2I5B', w, h, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(bytes(rows))) + chunk(b'IEND', b''))


def check(label, passed, detail=''):
    print('PASS' if passed else 'FAIL', label, detail)
    if not passed:
        raise SystemExit(1)


def play(core, raw, slot):
    e = Emulator(core, raw)
    e.run(600)
    check(f'slot {slot} begins on erased battery memory', set(e.battery()) == {0xFF})
    for _ in range(6):
        e.tap(START, 55)
    if slot == 2:
        e.tap(DOWN, 25)
    e.tap(A, 55)
    e.tap(A, 435)
    check('island is the first and only map', e.maps == ['0000', '2001'], e.maps)
    save = e.read(SAVE, 0x8A8)
    check('no story flag or visited mark is set', not any(save[0x50:0xE4]))
    check('inventory is empty', not any(save[0xE4:0xE8]))
    goku = e.read(GOKU, 0x18)
    check('Goku is active in his living form', goku[0] & 1 and goku[0x14] == 0)
    check('skills are Energy Blast and Kamehameha', goku[12:15] == bytes([2, 7, 15]),
          goku[12:18].hex(' '))
    hp, max_hp, energy, max_energy = struct.unpack('<4h', e.read(GOKU + 0x16, 8))
    stats = e.read(GOKU + 0x28, 4)
    check('stats are the level 1 set', (hp, max_hp, energy, max_energy, *stats)
          == (100, 100, 40, 40, 5, 7, 6, 50), [hp, energy, *stats])
    check('experience is 0', e.read(GOKU + 0x24, 4) == bytes(4))
    e.capture(f'slot{slot}')
    return e


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('rom', nargs='?', default=root / 'build/start.gba')
    parser.add_argument('--core', default=root / 'local/core/mgba_libretro.dll')
    args = parser.parse_args()
    raw = Path(args.rom).read_bytes()
    print(args.rom, sha256(raw).hexdigest())
    play(args.core, raw, 2)
    e = play(args.core, raw, 1)
    begin = e.state()

    before = e.read(SCROLL, 16)
    e.run(60, DOWN)
    check('Goku walks', e.read(SCROLL, 16) != before)

    e.restore(begin)
    e.tap(START)
    e.capture('status')

    # The status screen shows the level, so review these. 3200 is level 9 in Legacy II.
    for experience, level in ((49, 1), (50, 2), (3200, 9), (22965105, 50)):
        e.restore(begin)
        e.write(GOKU + 0x24, struct.pack('<I', experience))
        e.tap(START)
        e.capture(f'level{level}')

    e.restore(begin)
    e.write(GOKU + 0x1A, struct.pack('<h', 2))
    e.run(1300)
    check('spent energy recovers', e.read(GOKU + 0x1A, 1)[0] > 2, e.read(GOKU + 0x1A, 1)[0])

    for turn in range(3):  # Try every selectable attack.
        e.restore(begin)
        for _ in range(turn):
            e.tap(L, 20)
        e.run(120, B)
        e.run(120)
        check(f'attack {turn} causes no transformation', e.read(GOKU + 0x14, 1) == b'\0')

    # Fixed routes from the opening position. A conversation holds Goku still.
    for name, key, frames, back in (('bulma', LEFT, 20, RIGHT), ('krillin', RIGHT, 20, LEFT),
                                    ('gohan', DOWN, 35, UP)):
        e.restore(begin)
        e.run(frames, key)
        e.run(4)
        e.run(3, A)
        e.run(70)
        held = e.read(SCROLL, 16)
        e.run(12, back)
        check(f'talking to {name} opens a conversation', e.read(SCROLL, 16) == held)
        e.run(60)
        e.capture(name)

    e.restore(begin)
    e.maps = [e.here()]
    for key, wanted in ((UP, '2101'), (DOWN, '2001')):
        for _ in range(240):
            e.run(1, key)
            if e.here() == wanted:
                break
        e.run(150)
        check(f'door leads to {wanted}', e.here() == wanted)
        e.capture(f'door-{wanted}')
    check('Goku is still living after the house', e.read(GOKU + 0x14, 1) == b'\0')
    print('Review local/start-*.png')
