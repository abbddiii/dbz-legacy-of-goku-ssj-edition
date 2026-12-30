"""Round-trip one synthetic stat record. Never open a game image."""
from hashlib import sha256
from pathlib import Path
import tomllib

from tools.webfoot.formats import bps, stat_tables

root = Path(__file__).resolve().parents[1]
data = tomllib.loads((root / "fixture.toml").read_text())
if set(data) != {"hp"} or type(data["hp"]) is not int or not 1 <= data["hp"] < 2**24:
    raise ValueError("expected only hp, a positive 24-bit integer")

source = bytes(stat_tables.ENEMY_RECORD_SIZE)
target = source[:4] + data["hp"].to_bytes(3, "little") + source[7:]
patch = bps.encode(source, target)
result = bps.apply(source, patch)
if patch != bps.encode(source, target) or result != target:
    raise RuntimeError("unstable patch or incorrect reconstruction")
if stat_tables.decode_enemy_record(result, 0).hp != data["hp"]:
    raise RuntimeError("stat mismatch")
try:
    bps.apply(target, patch)
except bps.BpsSourceError:
    pass
else:
    raise RuntimeError("incorrect source accepted")
out = root / "build" / "fixture.bps"
out.parent.mkdir(exist_ok=True)
out.write_bytes(patch)
print(out, sha256(patch).hexdigest())
