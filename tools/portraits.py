"""The faces beside what people say.

Remade ones contain game art, so they stay on the owner's computer. Each is a file with one shared
palette color per byte. Without them, the original's faces are used.
"""
from hashlib import sha256

import log1
from rom import root

REMADE = root / 'local/portraits'
# Which drawing of a portrait is used, if not the first. The second of ginyu is ginyu-v2.raw.
VERSIONS = {'recoome': 4, 'burter': 2, 'jeice': 3, 'ginyu': 2, 'frieza1': 4, 'frieza2': 3,
            'frieza3': 2, 'namekian': 2, 'gohan-armor': 3, 'gohan-gi': 3,
            'general': 2, 'commander': 2}
HASHES = {
    'recoome': '8d8dbeb525a3b8bd610bc5966c46e6702603276393df29968cce8f9319a9c04e',
    'burter': '2a18a1787c603d883ed800fe4f4cbfa887a5176e0a88a6be04daede52d4c2ad0',
    'jeice': '9efb7f63fff9620971e9718d5c02255344b900589077a4ba5de698a0f418e443',
    'ginyu': '519df8674a7eed6ac3dca7a24ef16ecb0b9ff2210caaee7b436b14c234e901fa',
    'frieza1': '79ad1bf8a6e9a182f9239f78fd8018fbefa57adb5f526821d80933a9103f6c54',
    'frieza2': 'fb35fa4423375b0f271eef89cce19bf9890dede5ecc60377833801120354b5f0',
    'frieza3': '6714b0e182efdea4bbe3ec5d46625df4bea7ff89c73cdc3927ca4fa2abe15ed9',
    'frieza4': '9cf702fcdc29b053e24277c3dae34d3ca06f07cf3e045686ff229b7f947cfe0a',
    'vegeta2': '2629aceae10f45c074f28951d0c7cb7362bf73a83b0a09b12ca3f2d9d028494f',
    'namekian': '47b55e02aa6d7f65f4549a4e4c22fdebbbc7f9be8969b22e1c05b6af46555f55',
    'gohan-armor': '7a5226e4add923106b6abe6687967983fbd6e7b51029f20b194cd49a99b34b21',
    'gohan-gi': '234bccb5d591999d9a54211d26f5c544eef879cee0d4db5b9bad99fdeeffcef1',
    'dende': '8dd9363278371944956bdcb28e9f6ded6a45e853958b9a2dd83136ad7a33244f',
    'soldier': '42d8583b8ba2a73520cf8857ded80793deb36f9dddb74e257ff5c246ca972cb5',
    'general': 'f0c2ea2cf89fa8de2ab1b9898ae1275e996e511d51058a58d4fd416f6eeb4d23',
    'commander': '0cb9865d7863cf6f7c4027838c3fa8c6f637051f8941fc8167314ae8003e15f0',
    'krillin-armor': '73d5ca8095d0454ce1a2091801c59ae5d1b1f9316b2357365408ef4e44bb7deb',
    'krillin': '425c1c331d612f662b512e3ae58c01f9d1827efe96305c83dcb1fdfc15119bcf',
    'bulma': 'eb6f75363e8e06434b767c38986fe2330614a062f0ab4eec3d197c239109c325',
    'gohan': '2de1d7834f03bb4c261edd6d990a20ca4b01033a1733f94dee14d77021ebee5d',
    'raditz': '7757faadf8d6bdaf16c158365d20f34462c9865bf6c6c8586793e4a5319dcee4',
    'chichi': 'b9b56ea656c27c2293e2f2463089c0db99c234fe57edf72cfdfc87edba27cf61',
    'mez': '7f377662bbc0f7eeb4c6c6c7f64e4e631cb079fc75b5a3da1494efb6a1ebb0af',
    'goz': '8b3f8c4635ea0d0036938800b59105081e896b292f8dc68ae3fb6f76a2b09919',
    'kami': 'b78c594468b5aebb9ab8f40b431cf5c5c84ddfbc3f15cbf22afef7fcb623253d',
    'nappa': '76c3b2ab84fe78f30f24919ca53415fb4bcb2a00270c5da936fdf1c82bd16f2a',
    'vegeta': 'c080b3870a55529121eff3a2f0755cc743606fcf7ed8c475c541c992098673ea',
    'ape': 'b37dc1baa7d3b5e13935ecc01f6e2f9cfc43ed6ace15888cc8a2e32f28ae9f79'}


def read_new_art(path, digest):
    """Read art made for this game. Return None if this computer does not have it."""
    if not path.exists():
        print(f'No {path.name}, so using the original art')
        return None
    pixels = path.read_bytes()
    if sha256(pixels).hexdigest() != digest:
        raise SystemExit(f'Unexpected contents in {path}')
    return pixels


def add_remade(art, name):
    """Add a remade portrait. Return None if this computer does not have it."""
    path = REMADE / (f'{name}-v{VERSIONS[name]}.raw' if name in VERSIONS else f'{name}.raw')
    pixels = HASHES.get(name) and read_new_art(path, HASHES[name])
    return pixels and art.add_portrait(pixels, bytes(range(256)))


def add_portrait(art, alge, number, name):
    if made := add_remade(art, name):
        return made
    pixels, colors = log1.portrait(alge, number)
    return art.add_portrait(pixels, art.match(colors))
