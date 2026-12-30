"""Write the verified Buu's Fury image to local/base.gba, where the SDK can open it."""
from rom import read_games, root

out = root / 'local/base.gba'
out.parent.mkdir(exist_ok=True)
out.write_bytes(read_games()['BG3E'])
print(out)
