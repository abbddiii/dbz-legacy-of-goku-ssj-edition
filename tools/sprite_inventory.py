"""Check accessible sprite records across the three ZIPs. No exports or writes."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from tools.webfoot import sprite_import as sprites

root = Path(__file__).resolve().parents[1]
images = {}
for path in (root / 'roms').glob('*.zip'):
    with ZipFile(path) as archive:
        for entry in archive.infolist():
            if entry.file_size == 8388608 and entry.filename.lower().endswith('.gba'):
                raw = archive.read(entry)
                digest = sha256(raw).hexdigest()
                images[digest] = sprites.RomImage(path, digest, raw)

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
