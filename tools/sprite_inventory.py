"""Check accessible sprite records across the three ZIPs. Save one local LOG2 preview."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from tools.webfoot import sprite_import as sprites

root = Path(__file__).resolve().parents[1]


def read_images():
    images = {}
    for path in (root / 'roms').glob('*.zip'):
        with ZipFile(path) as archive:
            for entry in archive.infolist():
                if entry.file_size == 8388608 and entry.filename.lower().endswith('.gba'):
                    raw = archive.read(entry)
                    digest = sha256(raw).hexdigest()
                    images[digest] = sprites.RomImage(path, digest, raw)
    return images


if __name__ == "__main__":
    images = read_images()
    (root / 'local').mkdir(exist_ok=True)
    for path in sorted((root / 'vendor/postboy-advance/config/sprite-imports').glob('*.json')):
        manifest = sprites.load_manifest(path)
        for actor in manifest.imports:
            donor = manifest.donors[actor.donor]
            frames = sprites.carried_frames(images[donor.sha256], donor.family,
                                            actor.definition, actor.animations)
            slot = actor.target
            art = sprites.read_log1_art(images[slot.sha256], slot.art_table, slot.art_id, slot.states)
            print(path.stem, actor.donor, len(frames), 'frame references, LOG1 slot',
                  art.art_id, len(art.states), 'states')
        if path.stem == 'krillin-art46':
            from tools.creator.model.library import _png
            from tools.webfoot.formats.sprite_graphics import expand_bgr555, unswizzle_tiles
            from tools.webfoot.map_view import rgba_table, to_rgba
            source = images[donor.sha256]
            palette = rgba_table(tuple(expand_bgr555(source.u16(0x081DA6C8 + i*2)) for i in range(256)))
            piece, indices = sprites.frame_indices(source, frames[0])
            pixels = unswizzle_tiles(indices, piece.width, piece.height, colour_256=True)
            (root / 'local/krillin2.png').write_bytes(_png(piece.width, piece.height, to_rgba(pixels, palette)))
