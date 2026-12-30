"""Prepare a verified local SDK input without extracting archive paths."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import yaml

root = Path(__file__).resolve().parents[1]
profiles = yaml.safe_load((root / 'vendor/postboy-advance/config/roms.yaml').read_text())['profiles']
profile = next(p for p in profiles if p['id'] == 'buus_fury_usa_rev0_01c1707f')
out = root / 'local/base.gba'
out.parent.mkdir(exist_ok=True)
for archive in (root / 'roms').glob('*.zip'):
    with ZipFile(archive) as z:
        for entry in z.infolist():
            if entry.file_size != profile['size'] or not entry.filename.lower().endswith('.gba'):
                continue
            data = z.read(entry)
            if sha256(data).hexdigest() != profile['sha256']:
                continue
            if out.exists():
                if out.read_bytes() != data:
                    raise SystemExit('Existing local/base.gba differs, refusing to overwrite')
            else:
                with out.open('xb') as stream:
                    stream.write(data)
            print(profile['id'], profile['sha256'])
            raise SystemExit(0)
raise SystemExit('No matching ZIP in roms/')
