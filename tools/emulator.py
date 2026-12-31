"""Play a build in a headless libretro mGBA core, with scripted input and memory access."""
import argparse
import ctypes as c
import struct
import zlib
from hashlib import sha256
from pathlib import Path

root = Path(__file__).resolve().parents[1]
CORE = root / 'local/core/mgba_libretro.dll'
size, ptr, uint = c.c_size_t, c.c_void_p, c.c_uint
B, SELECT, START, UP, DOWN, LEFT, RIGHT, A, L, R = 0, 2, 3, 4, 5, 6, 7, 8, 10, 11
# Buu's Fury memory. The save block is what the game writes to the battery.
SAVE, SAVE_SIZE, MAP, PLAYER = 0x03001068, 0x8A8, 0x0300197C, 0x03002BE0
GOKU = SAVE + 0x4F8
STARS = '0003'  # The map on which a new game tells how the story begins.
# What the core reports when the game follows an empty pointer. Address 0 is the console's own
# program, which reads differently from one emulator to the next, so the game may go on here.
FAULTS = 'Bad BIOS Load', 'Jumped to invalid address'


class Game(c.Structure):
    _fields_ = [('path', c.c_char_p), ('data', ptr), ('size', size), ('meta', c.c_char_p)]


class Descriptor(c.Structure):
    _fields_ = [('flags', c.c_uint64), ('ptr', ptr), ('offset', size), ('start', size),
                ('select', size), ('disconnect', size), ('length', size), ('space', ptr)]


class Layout(c.Structure):
    _fields_ = [('descs', c.POINTER(Descriptor)), ('count', uint)]


class Log(c.Structure):
    _fields_ = [('write', c.CFUNCTYPE(None, c.c_int, c.c_char_p, ptr, ptr))]


class Emulator:
    """One game. The core keeps global state, so a new instance replaces the last one."""

    def __init__(self, core, raw, battery=None):
        self.lib, self.keep, self.memory = c.CDLL(str(core)), [], {}
        self.keys, self.image, self.maps, self.frame = (), None, [], 0
        self.fault = None

        def register(name, result, *args):
            def wrap(fn):
                self.keep.append(c.CFUNCTYPE(result, *args)(fn))
                getattr(self.lib, 'retro_set_' + name)(self.keep[-1])
            return wrap

        def write(level, form, source, message):
            if form.count(b'%s') == 2 and not self.fault:
                text = c.string_at(message).decode(errors='replace')
                if text.startswith(FAULTS):
                    self.fault = text

        log = Log(Log._fields_[0][1](write))
        self.keep.append(log)

        @register('environment', c.c_bool, uint, ptr)
        def environment(command, data):
            if command & 0xFFFF == 36:
                layout = Layout.from_address(data)
                for d in layout.descs[:layout.count]:
                    if d.ptr:
                        self.memory[d.start] = (d.ptr + d.offset, d.length)
                return True
            if command == 27:
                Log.from_address(data).write = log.write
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
        game = Game(b'game.gba', c.addressof(self.buffer), len(raw), None)
        if not self.lib.retro_load_game(c.byref(game)):
            raise SystemExit('load failed')
        if battery:
            c.memmove(self.lib.retro_get_memory_data(0), battery, len(battery))

    def run(self, frames, *keys):
        self.keys = keys
        for _ in range(frames):
            self.lib.retro_run()
            self.frame += 1
            if self.fault:
                raise SystemExit(f'FAIL the game crashed on {self.here()}: {self.fault}')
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

    def word(self, address):
        return struct.unpack('<I', self.read(address, 4))[0]

    def player(self):
        """The address of the character being played."""
        for _ in range(300):  # Until a map has loaded, the list that holds it is empty.
            actor = self.word(self.word(PLAYER) + 4)
            # At 0 is the console's own program, so an empty pointer names nobody.
            if any(0 < start <= actor < start + n for start, (_, n) in self.memory.items()):
                return actor
            self.run(1)
        raise SystemExit(f'Nobody to play on {self.here()}')

    def position(self):
        """Goku's place on the map in pixels. In an exit it can be below zero."""
        x, y = struct.unpack('<2i', self.read(self.player() + 0x1A0, 8))
        return x >> 8, y >> 8

    def place(self, x, y):
        """Move Goku without walking, so nothing on the way matters."""
        actor = self.player()
        self.write(actor + 0x1A0, struct.pack('<2I', x << 8, y << 8))
        self.run(5)

    def walk(self, x, y, limit=600):
        """Walk along x, then along y."""
        for axis, wanted, back, forward in ((0, x, LEFT, RIGHT), (1, y, UP, DOWN)):
            for _ in range(limit):
                if abs(self.position()[axis] - wanted) < 2:
                    break
                self.run(1, forward if self.position()[axis] < wanted else back)
            else:
                raise SystemExit(f'Blocked at {self.position()} on the way to {x, y}')
        self.run(4)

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
        (root / f'local/{name}.png').write_bytes(
            b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>2I5B', w, h, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(bytes(rows))) + chunk(b'IEND', b''))


def check(label, passed, detail=''):
    print('PASS' if passed else 'FAIL', label, detail)
    if not passed:
        raise SystemExit(1)


def read_build(name='start'):
    """The core and the build to play, from the command line or in their usual places."""
    parser = argparse.ArgumentParser()
    parser.add_argument('rom', nargs='?', default=root / f'build/{name}.gba')
    parser.add_argument('--core', default=CORE)
    args = parser.parse_args()
    raw = Path(args.rom).read_bytes()
    print(args.rom, sha256(raw).hexdigest())
    return args.core, raw


def open_slot(core, raw, slot=1, battery=None):
    """Start the game and choose a slot. An empty slot begins a new game, past its first lines.

    START also ends the opening film.
    """
    e = Emulator(core, raw, battery)
    e.run(600)
    for _ in range(6):
        e.tap(START, 55)
    if slot == 2:
        e.tap(DOWN, 25)
    e.capture('slots')
    e.tap(A, 55)
    e.tap(A, 435)
    while e.here() == STARS:
        e.tap(A, 60)
    if battery is None:
        for _ in range(8):
            e.tap(A, 60)
    return e
