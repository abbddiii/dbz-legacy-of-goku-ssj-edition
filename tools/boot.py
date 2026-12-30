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
    if verify and frame in checkpoints:
        observed[frame] = sha256(rgb).hexdigest()
    header = struct.pack('>2I5B', w,h,8,2,0,0,0)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR',header) + chunk(b'IDAT',zlib.compress(rgb)) + chunk(b'IEND',b'')
    (root / 'local' / f'{label}-{frame}.png').write_bytes(png)

register('audio_sample',None,c.c_short,c.c_short)(lambda l,r: None)
register('audio_sample_batch',size,ptr,size)(lambda data,n: n)
register('input_poll',None)(lambda: None)
@register('input_state',c.c_short,uint,uint,uint,uint)
def buttons(port, device, index, button):
    if label == 'ALGE':
        key = 3 if frame < 3600 else 8
        return int(device == 1 and port == 0 and button == key and frame >= 1500 and frame % 45 < 4)
    if frame >= 9200:
        if device != 1 or port != 0:
            return 0
        if speaker:
            if speaker == 'gohan':
                return int((button == 7 and frame < 9340) or (button == 6 and 9440 <= frame < 9462) or
                           (button == 5 and 9462 <= frame < 9494) or (button == 8 and frame == 9495))
            direction, stop = 6, 9481
            return int((button == 7 and frame < 9340) or
                       (button == direction and 9440 <= frame < stop) or
                       (button == 8 and frame == stop+1))
        if talk and rom.stem in ('roster', 'faces'):
            return int((button == 7 and (frame < 9340 or 9440 <= frame < 9470)) or
                       (button == 5 and 9470 <= frame < 9483) or (button == 8 and frame == 9484))
        if talk:
            return int((button == 7 and (frame < 9340 or 9440 <= frame < 9460)) or
                       (button == 8 and frame == 9461))
        if krillin:
            return int(button == 7 and frame < 9340)
        if cast:
            return int((button == 7 and frame < 9340) or
                       (button == 6 and 9450 <= frame < 9480) or
                       (button == 8 and frame == 9482))
        if island:
            return int(any(key == button and start <= frame < stop
                           for key, start, stop in route))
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
speaker = next((name for name in ('bulma', 'gohan') if '--' + name in sys.argv[2:]), None)
talk = '--talk' in sys.argv[2:]
krillin = '--krillin' in sys.argv[2:]
island = '--island' in sys.argv[2:]
# Libretro directions, start frame, exclusive end. Walk around the couch both ways.
route = [
    (7, 9200, 9340), (6, 9450, 9463), (4, 9500, 9900),
    (7, 9690, 9702), (5, 10010, 10250), (7, 10065, 10074),
    (6, 10175, 10189),
]
combat = '--combat' in sys.argv[2:]
label = rom.stem + ('-combat' if combat else '')
if speaker:
    label += '-' + speaker
if talk:
    label += '-talk'
cast = '--cast' in sys.argv[2:]
if rom.suffix.lower() == '.zip':
    from zipfile import ZipFile
    with ZipFile(rom) as archive:
        entry, = [e for e in archive.infolist() if e.filename.lower().endswith('.gba')
                  and e.file_size == 8388608]
        raw = archive.read(entry)
    if sha256(raw).hexdigest() != '3ba9919e26704b0f5fdc2bfabc7f7a0404c71413761d38abcd94224c3bd4b1b9':
        raise SystemExit('Expected the verified ALGE zip')
    label = 'ALGE'
else:
    raw = rom.read_bytes()
buf = c.create_string_buffer(raw)
game = Game(str(rom.resolve()).encode(),c.addressof(buf),len(raw),None)
captures = {300,599,900,1500,2400,3600,4800,6000,7200,8400,9000,9250,9300,9370,9388,9400,9450,9480,9500,9560,9600,9700,9800,9850,9900,9950,10000,10100,10200,10300,11000,12000,13000}
if island:
    captures = set(range(9400, 10501, 50)) | {9865, 9875}
if label == 'ALGE':
    captures = set(range(300, 9001, 150))
if krillin:
    captures = set(range(9450, 13001, 7))
    if label in ('roster', 'faces'):
        captures.update(range(13001, 16501, 7))
observed = {}
checkpoints = {
    9450: '7393e99f9baee5aecaf58d715084b3ad3ab5be8c0c35f2662418957690db7b6c',
    9750: 'a9b3fecb1d968596bceeec29bfdb77d4cc4cd9858852fae262c4065fe8099051',
    9865: '2df4f416227592387b75275a42113f362eda989eb3db800ce19c372577504948',
    10000: '9ffcc826b34be27c004c7787867a6d83765f520cfb75c2fac3e80d81332c89e0',
    10300: '9afd1c4339fb93cc6fc3fc24db47f4cbd5fbc2f7d71322532ac85d2e11e467dc',
}
if cast:
    checkpoints = {
        9450: '294eb164aa754db9206de18ba4efd715c5f3403c83ef89db8d3bd84038756006',
        9600: '4eaa282f790c4d0be5c2027364cc290d147096c992139a464989ce1e681ba0ce',
    }
verify = island or cast
if talk and rom.stem in ('portrait', 'probe31', 'probe212'):
    verify = True
    checkpoints = {
        9450: '6734c39711e984481c16184e417d205017c90593fcb83f9fd5411a747605ef06',
        9600: '4793bc498aaf052b62dfd02519e3cb0d6d032dbdd9b1e0cedd4ad8e0e1efeae0',
    }
    if rom.stem == 'probe212':
        checkpoints = {
            9450: 'af15a3f027dcea6e2c7da930ac4fcd1d73a7883f6f1518d5db9b218b574c4187',
            9600: 'c5f41abcb3520dd46842210a664ea120b252e8270e3ec4a6b54b10af4565426e',
        }
if rom.stem in ('roster', 'faces') and (speaker or talk):
    verify = True
    checkpoints = {9600: {
        'bulma': '228071936252e1ba5b9b27612acc74637813e2f27c751c408d5d07ae80cd084f',
        'gohan': '3e7b96217efe5503fb21f2f2a79b76b05bbad45d6dd8557c4bdb3413d870c744',
        'talk': '493448421126c932ccc0e6786a67778f021e6ccbeedbcecaef97c6fc9c137aeb',
    }[speaker or 'talk']}
    if rom.stem == 'faces' and speaker:
        checkpoints[9600] = {
            'bulma': 'fde08e9f0f0c033f795682812402d64eb9bb6729447c9d0d114b5f24ed5a436f',
            'gohan': 'c1380acffaf5901c9529df4b795458152fcd57774f1fba32ebb49582a467dea5',
        }[speaker]
frame = 0
lib.retro_init()
lib.retro_load_game.restype = c.c_bool
if not lib.retro_load_game(c.byref(game)):
    raise SystemExit('load failed')
for frame in range(max(13001, max(captures)+1)):
    lib.retro_run()
lib.retro_get_memory_size.restype = size
print(rom,sha256(raw).hexdigest(),'save RAM bytes',lib.retro_get_memory_size(0))
lib.retro_unload_game()
lib.retro_deinit()
if verify:
    changed = [n for n in checkpoints if observed.get(n) != checkpoints[n]]
    if changed:
        raise SystemExit(f'Reference frames need visual review: {changed}')
    print(f'{label} matched all {len(checkpoints)} reference frames')
