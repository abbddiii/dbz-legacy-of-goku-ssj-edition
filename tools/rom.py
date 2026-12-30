"""Read the owner's three games and patch a growable copy of Buu's Fury."""
import sys
from hashlib import sha256
from pathlib import Path
from struct import pack, pack_into, unpack_from
from zipfile import ZipFile

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'vendor/postboy-advance'))  # For the SDK's codecs.

BASE = 0x08000000
SIZE, FULL_SIZE = 0x800000, 0x1000000
CODE_END = 0x60000
# USA releases: Buu's Fury, The Legacy of Goku and The Legacy of Goku II.
GAMES = {'BG3E': '940ad5f01db4465b8877dfe739510cbf34f4ea3d390f3df13519808bc36f059e',
         'ALGE': '3ba9919e26704b0f5fdc2bfabc7f7a0404c71413761d38abcd94224c3bd4b1b9',
         'ALFE': '6e6c370c339ec9171cb1956adf837a0d342a197f78964882ef46c3086656ff75'}


def read_games():
    """Return the verified images from the ZIPs in roms/, by game code."""
    found = {}
    for path in (root / 'roms').glob('*.zip'):
        with ZipFile(path) as archive:
            for entry in archive.infolist():
                if entry.file_size == SIZE:
                    raw = archive.read(entry)
                    digest = sha256(raw).hexdigest()
                    found.update({code: raw for code, wanted in GAMES.items() if wanted == digest})
    if missing := GAMES.keys() - found.keys():
        raise SystemExit(f'No verified {", ".join(sorted(missing))} ZIP in roms/')
    return found


def pointers(targets):
    return b''.join(pack('<I', BASE + target) for target in targets)


class Image:
    """Buu's Fury grown to 16 MB. All positions are file offsets."""

    def __init__(self, base):
        self.data = bytearray(base.ljust(FULL_SIZE, b'\xff'))
        self.free = SIZE

    def word(self, at):
        return unpack_from('<I', self.data, at)[0]

    def follow(self, at):
        """The offset that the pointer at this offset names."""
        address = self.word(at)
        if not BASE <= address < BASE + FULL_SIZE:
            raise ValueError(f'No pointer at {at:#x}')
        return address - BASE

    def point(self, at, target):
        pack_into('<I', self.data, at, BASE + target)

    def put(self, payload):
        """Store a block in new space and return its offset."""
        start = self.free
        end = start + len(payload)
        if end > FULL_SIZE:
            raise ValueError('The image is full')
        self.data[start:end] = payload
        self.free = (end + 3) & ~3
        return start

    def repoint(self, old, new):
        """Make every reference in the game's code name the new offset."""
        uses = [at for at in range(0, CODE_END, 4) if self.word(at) == BASE + old]
        if not uses:
            raise ValueError(f'Nothing in the code names {old:#x}')
        for at in uses:
            self.point(at, new)

    def extend_table(self, use, count, targets):
        """Copy a pointer table to new space with more entries. The code names it at `use`."""
        old = self.follow(use)
        self.repoint(old, self.put(self.data[old:old+4*count] + pointers(targets)))

    def swap(self, at, old, new):
        """Replace bytes, given as hex, after checking what is there."""
        old, new = bytes.fromhex(old), bytes.fromhex(new)
        if self.data[at:at+len(old)] != old or len(old) != len(new):
            raise ValueError(f'Unexpected bytes at {at:#x}')
        self.data[at:at+len(new)] = new

    def call(self, at, old, target):
        """Replace two instructions, given as hex, with a call to a routine of the game."""
        offset = (target - at - 4) >> 1
        self.swap(at, old, pack('<2H', 0xF000 | offset >> 11 & 0x7FF,
                                0xF800 | offset & 0x7FF).hex())
