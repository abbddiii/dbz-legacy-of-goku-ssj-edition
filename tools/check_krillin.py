"""Match opaque sheet pixels against the controlled mGBA capture sequence."""
from pathlib import Path
from tools.webfoot.formats.rgb_png import decode_truecolour

local = Path(__file__).resolve().parents[1] / 'local'


def quantize(rgb):
    # mGBA outputs RGB565, the source art uses five bits per channel.
    return bytes(v >> 3 for v in rgb)


def poses(actor='krillin'):
    for slot, count in enumerate((2, 4)):
        rgb, width, height, alpha = decode_truecolour((local / f'{actor}-{slot}.png').read_bytes())
        assert (width, height) == (128 * count, 32)
        pixels = quantize(rgb)
        for cell in range(4 * count):
            mask = []
            for y in range(32):
                for x in range(32):
                    i = width * y + cell * 32 + x
                    if alpha[i]:
                        mask.append((x, y, pixels[i*3:i*3+3]))
            assert len(mask) > 50
            yield slot, cell // count, cell % count, mask


def locate(screen, mask):
    # Anchor on an opaque pixel near the middle of the sprite.
    x0, y0, colour = mask[len(mask)//2]
    start = 0
    while (at := screen.find(colour, start)) >= 0:
        start = at + 1
        if at % 3:
            continue
        y, x = divmod(at // 3, 240)
        left, top = x-x0, y-y0
        if not (0 <= left <= 208 and 0 <= top <= 128):
            continue
        if all(screen.startswith(c, 3*((top+dy)*240+left+dx)) for dx,dy,c in mask):
            return left, top


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--capture', choices=('krillin', 'portrait', 'roster', 'faces'), default='krillin')
    parser.add_argument('--actor', choices=('krillin','bulma','gohan'), default='krillin')
    args = parser.parse_args()
    capture = args.capture
    sheets = list(poses(args.actor))
    seen = {}
    frames = list(range(9450, 13001, 7))
    if capture in ('roster', 'faces'):
        frames.extend(range(13001, 16501, 7))
    for frame in frames:
        rgb, width, height, _ = decode_truecolour((local / f'{capture}-{frame}.png').read_bytes())
        assert (width, height) == (240, 160)
        screen = quantize(rgb)
        for slot, direction, n, mask in sheets:
            pos = locate(screen, mask)
            if pos:
                seen.setdefault((slot, direction, n), (frame, pos))
        if len(seen) == len(sheets):
            break
    for key, evidence in sorted(seen.items()):
        print(key, evidence)
    required = {(1, d, n) for d in range(4) for n in range(4)}
    required.update((0, d, n) for d in range(4) for n in range(2))
    if missing := required.difference(seen):
        raise SystemExit(f'Missing walking or standing poses: {sorted(missing)}')
    print('Matched 16 walking and 8 standing cells across all four directions')
