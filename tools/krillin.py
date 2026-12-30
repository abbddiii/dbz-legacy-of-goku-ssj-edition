"""Convert Krillin's ALFE standing and walking art for a private BG3E NPC."""
from tools.creator.model import characters as ch
from tools.creator.model.library import _png
from tools.webfoot import sprite_import as si
from tools.webfoot.formats.sprite_graphics import expand_bgr555, unswizzle_tiles
from sprite_inventory import read_images, root


def import_krillin(directory, rom):
    manifest = si.load_manifest(root / 'vendor/postboy-advance/config/sprite-imports/krillin-art46.json')
    actor, = manifest.imports
    donor = manifest.donors[actor.donor]
    src = read_images()[donor.sha256]
    maker = ch.CharacterMaker(directory, rom)
    maker.create('Early Krillin', ch.WALKS, '32 by 32 pixels')
    available = [maker.palette()[i] for i in maker.colours() if i]
    colours = {0: bytes(4)}
    changed = 0
    for slot, count in enumerate((2, 4)):
        width = 4 * count * 32
        sheet = bytearray(width * 32 * 4)
        for facing in range(4):
            frames = si.donor_frames(src, donor.family, actor.definition, slot, facing)
            print(slot, facing, len(frames))
            if len(frames) < count:
                raise ValueError('Missing ALFE frames')
            for n, frame in enumerate(frames[:count]):
                piece, indices = si.frame_indices(src, frame)
                w, h = piece.width, piece.height
                if h != 32 or w not in (16, 32):
                    raise ValueError('Unexpected Krillin frame size')
                pixels = unswizzle_tiles(indices, w, h, colour_256=True)
                for pos, idx in enumerate(pixels):
                    if idx not in colours:
                        # ALFE object palette from Webfoot sprite_runtime_assets.py
                        rgb = expand_bgr555(src.u16(0x081DA6C8 + 2 * idx))
                        best = min(available, key=lambda c: sum((a-b)**2 for a,b in zip(c, rgb)))
                        changed += best != rgb
                        colours[idx] = bytes(best) + b'\xff'
                    y, x = divmod(pos, w)
                    if piece.horizontal_flip:
                        x = w - x - 1
                    x += (facing * count + n) * 32 + (32 - w) // 2
                    at = 4 * (y * width + x)
                    sheet[at:at+4] = colours[idx]
        path = root / 'local' / f'krillin-{slot}.png'
        path.write_bytes(_png(width, 32, bytes(sheet)))
        maker.import_sheet(slot, path)
    print('Remapped', changed, 'of', len(colours)-1, 'opaque palette entries')


if __name__ == '__main__':
    from tempfile import TemporaryDirectory
    from pathlib import Path
    from tools.creator.model.project import CreatorProject
    rom = root / 'local/base.gba'
    with TemporaryDirectory(dir=root / 'local') as temp:
        p = CreatorProject.create(rom, Path(temp) / 'Preview', 'Preview')
        import_krillin(p.directory, rom)
