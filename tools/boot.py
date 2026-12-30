"""Headless mGBA smoke test. Capture RGB565 frames and check save RAM exposure."""
import ctypes as c
from pathlib import Path
import sys
import struct
import zlib
from hashlib import sha256

root = Path(__file__).resolve().parents[1]
core = root / 'local/core/mgba_libretro.dll'
if sha256(core.read_bytes()).hexdigest() != '6dcb169412f098179b95c9f99b920b988caeaed4fef83854fabdd2b43bad3a0c':
    raise SystemExit('Unexpected core hash')
lib = c.CDLL(str(core))
uint, size, ptr = c.c_uint, c.c_size_t, c.c_void_p
class Game(c.Structure):
    _fields_ = [('path', c.c_char_p), ('data', ptr), ('size', size), ('meta', c.c_char_p)]

callbacks = []
def register(name, result, *args):
    def wrap(fn):
        callback = c.CFUNCTYPE(result, *args)(fn)
        callbacks.append(callback)
        getattr(lib, 'retro_set_' + name)(callback)
        return fn
    return wrap

@register('environment', c.c_bool, uint, ptr)
def env(cmd, data):
    return cmd == 10 and c.cast(data,c.POINTER(uint))[0] == 2

def chunk(name, data):
    return struct.pack('>I',len(data)) + name + data + struct.pack('>I',zlib.crc32(name+data))

@register('video_refresh', None, ptr, uint, uint, size)
def video(data, w, h, pitch):
    if not data or frame not in captures:
        return
    rgb = bytearray()
    for y in range(h):
        rgb.append(0)
        for p in (c.c_uint16*w).from_address(data+y*pitch):
            rgb.extend(((p>>11)*255//31, ((p>>5)&63)*255//63, (p&31)*255//31))
    header = struct.pack('>2I5B', w,h,8,2,0,0,0)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR',header) + chunk(b'IDAT',zlib.compress(rgb)) + chunk(b'IEND',b'')
    (root / 'local' / f'{label}-{frame}.png').write_bytes(png)

register('audio_sample',None,c.c_short,c.c_short)(lambda l,r: None)
register('audio_sample_batch',size,ptr,size)(lambda data,n: n)
register('input_poll',None)(lambda: None)
@register('input_state',c.c_short,uint,uint,uint,uint)
def buttons(port, device, index, button):
    if frame >= 9200:
        if device != 1 or port != 0:
            return 0
        # Right, up, A to talk, then skirt the enemy on the way out.
        if combat and frame >= 9790:
            return int(button == 8 and frame % 20 < 3)
        if button == 7:
            return int(frame < 9400 or 9790 <= frame < 9910)
        if button == 4:
            return int(9392 <= frame < 9404 or 9790 <= frame < 9810)
        return int(button == 8 and 9400 <= frame < 9790 and (frame-9404) % 40 < 4)
    return int(port == 0 and device == 1 and button == (3 if frame < 960 else 8) and frame >= 600 and frame%60 < 5)

rom = Path(sys.argv[1])
combat = '--combat' in sys.argv[2:]
label = rom.stem + ('-combat' if combat else '')
raw = rom.read_bytes()
buf = c.create_string_buffer(raw)
game = Game(str(rom.resolve()).encode(),c.addressof(buf),len(raw),None)
captures = {300,599,900,1500,2400,3600,4800,6000,7200,8400,9000,9250,9300,9370,9388,9400,9450,9480,9500,9560,9600,9700,9800,9850,9900,9950,10000,10100,10200,10300,11000,12000,13000}
frame = 0
lib.retro_init()
lib.retro_load_game.restype = c.c_bool
if not lib.retro_load_game(c.byref(game)):
    raise SystemExit('load failed')
for frame in range(13001):
    lib.retro_run()
lib.retro_get_memory_size.restype = size
print(rom,sha256(raw).hexdigest(),'save RAM bytes',lib.retro_get_memory_size(0))
lib.retro_unload_game()
lib.retro_deinit()
