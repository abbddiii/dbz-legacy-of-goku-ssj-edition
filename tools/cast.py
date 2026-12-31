"""Everyone in the story, with new art from the first two games.

docs/CHARACTERS.md records where each look comes from and how it differs.
"""
from hashlib import sha256
from math import cos, pi
from struct import unpack_from
from typing import NamedTuple

import log1
from art import BLAST, BLOCK, HURT, KICK, PUNCH, SHOOT, STAND, STRIKE, WALK, Piece
from rom import BASE, GAMES, root
from tools.webfoot import sprite_import
from tools.webfoot.formats import webfoot_lz
from tools.webfoot.formats.sprite_graphics import expand_bgr555, unswizzle_tiles


class Look(NamedTuple):
    sprite: int
    portrait: int


# Original art.
GOKU, DEAD_GOKU, SUPER_GOKU = Look(115, 57), Look(117, 57), Look(119, 60)
ROSHI, PICCOLO, YEMMA = Look(186, 97), Look(222, 112), Look(163, 88)
YAJIROBE = Look(299, 157)
TOWNSPEOPLE = Look(36, 14), Look(37, 15), Look(69, 21), Look(101, 33)
INVENTOR = Look(19, 120)
TIEN, CHIAOTZU, YAMCHA, PUAR = Look(264, 135), Look(65, 19), Look(302, 159), Look(233, 118)
BANDIT = Look(70, 0)
KORIN, POPO, SPIRIT = Look(165, 89), Look(193, 99), Look(249, 124)
KING_KAI, BUBBLES, GREGORY = Look(161, 87), Look(40, 0), Look(135, 0)
BRIEF = Look(80, 26)
# New art, numbered in the order add_cast makes it.
KRILLIN, BULMA, GOHAN = Look(307, 163), Look(308, 164), Look(309, 165)
RADITZ, CHICHI, FALLEN_RADITZ = Look(310, 166), Look(311, 167), Look(312, 166)
BEAM = Look(313, 0)  # Piccolo's Special Beam Cannon moves like a character.
MEZ, GOZ, KAMI = Look(314, 168), Look(315, 169), Look(316, 170)
NAPPA, FALLEN_NAPPA = Look(317, 171), Look(318, 171)
VEGETA, FALLEN_VEGETA = Look(319, 172), Look(320, 172)
GREAT_APE, SAIBAMAN, YOUNG_GOHAN = Look(321, 173), Look(322, 0), Look(323, 174)
MAGAZINE, NEKO, WISE_MAN = Look(324, 0), Look(325, 175), Look(326, 176)
PRINCESS_SNAKE, ATTENDANT, HERB = Look(327, 177), Look(328, 178), Look(329, 0)
ROBBER, POLICE = Look(330, 179), Look(331, 180)
# On Namek.
NAMEKIAN, GARDENER = Look(332, 181), Look(333, 200)
OLD_NAMEKIAN, ELDER, YOUNG_NAMEKIAN = Look(334, 101), Look(335, 101), Look(336, 200)
SOLDIER, HORNED_SOLDIER, BLUE_SOLDIER = Look(337, 199), Look(338, 0), Look(339, 0)
ARTIFACTS = Look(340, 0), Look(341, 0), Look(342, 0)  # Red, green and blue.
# In Pepper Town and the North woods.
LOST_BOY, MOTHER, WOLF = Look(343, 182), Look(344, 183), Look(345, 0)
NAMEK_VEGETA = Look(346, 184)
ARMORED_KRILLIN, ARMORED_GOHAN = Look(347, 204), Look(348, 198)
RECOOME, BURTER, JEICE, GINYU = (Look(349 + n, 185 + n) for n in range(4))
FALLEN_RECOOME, FALLEN_BURTER, FALLEN_JEICE, FALLEN_GINYU = (
    Look(353 + n, 185 + n) for n in range(4))
FRIEZA = tuple(Look(357 + n, 189 + n) for n in range(4))  # His four forms.
FALLEN_FRIEZA = Look(361, 192)
# Lost by Capsule Corporation.
CAPSULE = Look(362, 0)
# In the forest village.
SUE, CORY, SUES_FATHER, APRON_MOTHER = (Look(363 + n, 193 + n) for n in range(4))
FLOWERS, BOAT, STEPPING_STONE = Look(367, 0), Look(368, 0), Look(369, 0)
PTERODACTYL, EGG, NEST = Look(370, 197), Look(371, 0), Look(372, 0)
# Baby trees on Namek. The two saplings look the same, and can be shown planted.
SAPLINGS, NAMEK_TREE = (Look(373, 0), Look(374, 0)), Look(375, 0)
PLANTED_POSE = 1
GOHAN_APE = Look(376, 173)
# The left and right half of the Kamehameha against the Gallick Gun, shown in one of these poses.
CLASH = Look(377, 0), Look(378, 0)
AT_GOKU, FIRED, NEAR, MIDDLE, AT_VEGETA = WALK, BLAST, PUNCH, KICK, STRIKE
# At the army base. The original has no portraits of them.
ARMY = tuple(Look(379 + n, 0) for n in range(3))
SMALL_HERB = Look(382, 0)
NURSE = Look(383, 201)
# Officers of Frieza's army, around his ship.
SQUAD_LEADER, GENERAL, COMMANDER = Look(384, 199), Look(385, 202), Look(386, 203)
FALLEN_LEADER, FALLEN_GENERAL, FALLEN_COMMANDER = Look(387, 199), Look(388, 202), Look(389, 203)
BARRIER, BIG_FISH, SENZU_BAG = Look(390, 0), Look(391, 0), Look(392, 0)

# Original sprites whose body size and animations new fighters follow.
FIGHTER, GIANT, BRAWLER = 72, 78, 70
# Legacy of Goku art and portrait numbers.
LOG1_BULMA, LOG1_GOHAN, LOG1_RADITZ, LOG1_CHICHI = (6, 11), (29, 49), (65, 84), (10, 15)
LOG1_MEZ, LOG1_GOZ, LOG1_KAMI = (20, 31), (19, 30), (42, 57)
LOG1_NAPPA, LOG1_VEGETA, LOG1_APE, LOG1_YOUNG_GOHAN = (56, 73), (80, 103), (60, 103), (30, 50)
LOG1_GOHAN_APE = 59
LOG1_NEKO, LOG1_WISE_MAN = (44, 60), (81, 75)
LOG1_SNAKE, LOG1_ATTENDANT = (64, 91), (77, 4)
LOG1_ROBBER, LOG1_POLICE = (67, 86), (16, 24)
LOG1_LOST_BOY, LOG1_MOTHER, LOG1_WOLF = (3, 7), (49, 64), (82, None)
LOG1_SUE, LOG1_CORY, LOG1_SUES_FATHER, LOG1_APRON_MOTHER = (28, 47), (74, 9), (22, 33), (50, 65)
LOG1_PTERODACTYL = 62, 80
LOG1_ARMY = 0, 1, 2
LOG1_NURSE = 57, 74
LOG1_NAMEKIAN = 52, 68
LOG1_GARDENER, LOG1_OLD_NAMEKIAN, LOG1_ELDER, LOG1_YOUNG_NAMEKIAN = 53, 54, 55, 18
LOG1_SOLDIERS, LOG1_SOLDIER_PORTRAIT = (35, 36, 37), 38
LOG1_OFFICERS = (38, 38), (39, 44), (40, 45)
# The commander's face is blue in his portrait but tan in his sprite, so these colors change.
NO_PAINT, BLUE_FACE = {}, {3: (24, 140, 156), 4: (24, 115, 123), 5: (24, 57, 82),
                           9: (99, 189, 206), 10: (49, 160, 180)}
LOG1_NAMEK_VEGETA, LOG1_ARMORED_KRILLIN, LOG1_ARMORED_GOHAN = (79, 104), (47, 63), (31, 51)
LOG1_SQUAD = {'recoome': (66, 85), 'burter': (7, 12), 'jeice': (41, 56), 'ginyu': (27, 46)}
LOG1_FRIEZA = (23, 34), (24, 35), (25, 36), (26, 37)
# Legacy of Goku II.
KRILLIN_ART, KRILLIN_PORTRAIT = 0x082E94B4, 0x3EC9F4 + 4*65
LOG2_PALETTE = 0x1DA6C8
# Edited portraits contain game art, so they stay on the owner's computer. Each holds one shared
# palette color per byte.
REMADE = root / 'local/portraits'
SAIBAMAN_FRAMES = root / 'local/sprites/saibaman.raw'  # Drawn for this game, 32x32 a cell.
SAIBAMAN_HASH = 'f550e0b150f31a976cd2d947a3e0f15891ae6882847d33643169d6ebe0b166f5'
# Which drawing of a portrait is used, if not the first. The second of ginyu is ginyu-v2.raw.
VERSIONS = {'recoome': 4, 'burter': 2, 'jeice': 3, 'ginyu': 2, 'frieza1': 4, 'frieza2': 3,
            'frieza3': 2, 'namekian': 2, 'gohan-armor': 3, 'gohan-gi': 3,
            'general': 2, 'commander': 2}
REMADE_HASHES = {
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


def add_walker(art, alge, number, fixed=None):
    return art.add_sprite(
        {STAND: log1.pose(alge, number, 0, (0, 1)), WALK: log1.pose(alge, number, 1, range(4))},
        art.match(log1.art_colors(alge, number), fixed))


def add_stander(art, alge, source, name):
    """Someone who never walks in the original, and so has one pose."""
    number, portrait = source
    return add_standing(art, alge, number, add_portrait(art, alge, portrait, name))


def add_standing(art, alge, number, portrait):
    sprite = art.add_sprite({STAND: log1.pose(alge, number, 0, (0, 1))},
                            art.match(log1.art_colors(alge, number)))
    return Look(sprite, portrait)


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
    pixels = REMADE_HASHES.get(name) and read_new_art(path, REMADE_HASHES[name])
    return pixels and art.add_portrait(pixels, bytes(range(256)))


def add_portrait(art, alge, number, name):
    if made := add_remade(art, name):
        return made
    pixels, colors = log1.portrait(alge, number)
    return art.add_portrait(pixels, art.match(colors))


def add_from_log1(art, alge, source, name, fixed=None):
    number, portrait = source
    return Look(add_walker(art, alge, number, fixed), add_portrait(art, alge, portrait, name))


def repaint(art, alge, number, paint):
    """Match a sprite's colors to the game's, with some of them changed first."""
    return art.match([paint.get(n, color) for n, color in enumerate(log1.art_colors(alge, number))])


def fighter_sprite(art, alge, number, hurt=2, shots=(1, 2), paint=NO_PAINT):
    """Add the art of someone who fights. `hurt` is the pose for pain.

    Someone who fights like the gunmen needs four shots, or the engine reads past the last one
    and the game can freeze.
    """
    table = repaint(art, alge, number, paint)

    def pose(which, order):
        return log1.pose(alge, number, which, order)

    return art.add_sprite({
        STAND: pose(0, (0, 1)), WALK: pose(1, range(4)), PUNCH: pose(3, range(4)),
        KICK: pose(4, range(4)), STRIKE: pose(3, range(4)), BLOCK: pose(hurt, (0,)),
        HURT: pose(hurt, (0, 0, 0)), BLAST: pose(5, (1, 1, 2)),
        SHOOT: pose(5, shots)}, table, FIGHTER)


def add_fighter(art, alge, source, name, **poses):
    number, portrait = source
    return Look(fighter_sprite(art, alge, number, **poses),
                add_portrait(art, alge, portrait, name))


def add_brawler(art, alge, source, name=None):
    """Someone with one kind of attack, a blow or a shot. Animals have no portrait."""
    number, portrait = source
    stand, walk, hurt, punch = (
        log1.pose(alge, number, which, order)
        for which, order in enumerate(((0, 1), range(4), (0, 0, 0), range(4))))
    sprite = art.add_sprite({STAND: stand, WALK: walk, PUNCH: punch, HURT: hurt,
                             SHOOT: punch[:2]},
                            art.match(log1.art_colors(alge, number)), BRAWLER)
    return Look(sprite, add_portrait(art, alge, portrait, name) if portrait else 0)


def add_fallen(art, alge, source, fighter, paint=NO_PAINT):
    number, _ = source
    return Look(art.add_sprite({STAND: log1.pose(alge, number, 2, (3, 3))},
                               repaint(art, alge, number, paint)), fighter.portrait)


def add_great_ape(art, alge):
    """The original only stands and walks, so a blow is a lunge and pain is a step back."""
    number, portrait = LOG1_APE
    stand, walk = (log1.pose(alge, number, *which) for which in ((0, (0, 1)), (1, range(4))))

    def push(frame, distance):
        ways = (0, 1), (0, -1), (-1, 0), (1, 0)
        return [piece._replace(x=piece.x + distance*x, y=piece.y + distance*y)
                for piece, (x, y) in zip(frame, ways)]

    lunge = [push(walk[n], distance) for n, distance in enumerate((-4, 6, 12, 4))]
    sprite = art.add_sprite({
        STAND: stand, WALK: walk, PUNCH: lunge, HURT: [push(stand[0], -4)]*4,
        SHOOT: [push(stand[1], n) for n in (-2, -4, 2, 0)]},
        art.match(log1.art_colors(alge, number)), GIANT)
    return Look(sprite, add_portrait(art, alge, portrait, 'ape'))


def add_saibaman(art, alge):
    """The original has no Saibamen. Without the new art, an ogre stands in."""
    drawn = read_new_art(SAIBAMAN_FRAMES, SAIBAMAN_HASH)
    if drawn is None:
        return Look(add_walker(art, alge, LOG1_GOZ[0]), 0)
    cells = [Piece(-8, -24, 32, 32, False, drawn[at:at+1024])
             for at in range(0, len(drawn), 1024)]
    frames = [cells[at:at+4] for at in range(0, len(cells), 4)]
    return Look(art.add_sprite(
        {STAND: frames[:2], WALK: frames[2:6], PUNCH: frames[6:10], HURT: frames[10:]},
        bytes(range(256)), BRAWLER), 0)


def add_beam(art):
    """Draw a bright core with a ribbon spinning around it, 64 pixels long."""
    colors = [(0, 0, 0), (255, 255, 255), (255, 240, 120), (255, 176, 32), (176, 96, 240),
              (104, 40, 176)]
    middle, wave = 15, 16

    def frame(turn):
        pixels = bytearray(64*32)
        for x in range(64):
            narrow = max(0, x - 58)//2
            for y in range(32):
                away = abs(2*y + 1 - 2*middle)//2
                if away <= 2 - narrow:
                    pixels[64*y + x] = 1 + away
            swing = 2*pi*(x/wave - turn/4)
            for thick in range(3):
                y = round(middle - 1 + 7*cos(swing)) + thick
                in_front = cos(swing + pi/2) > 0
                if x < 60 and (in_front or not pixels[64*y + x]):
                    pixels[64*y + x] = 4 if thick == 1 else 5
        return [Piece(-24, -24, 64, 32, False, bytes(pixels))]*4

    spin = [frame(turn) for turn in range(4)]
    return Look(art.add_sprite({STAND: spin[:2], WALK: spin}, art.match(colors)), 0)


def add_clash(art):
    """Draw two beams that push against each other, over two sprites because of their length.

    Each pose has the place where they meet. In the first two, Vegeta's is alone.
    """
    colors = [(0, 0, 0), (255, 255, 255), (152, 224, 255), (56, 128, 248), (240, 176, 255),
              (176, 64, 224)]
    first, last, middle = 12, 104, 15
    poses = {FIRED: (72, False), NEAR: (40, False), AT_GOKU: (32, True), MIDDLE: (56, True),
             AT_VEGETA: (88, True)}

    def frame(meet, both, turn):
        """The colors of 128 by 32 pixels, by row."""
        rows = [bytearray(128) for _ in range(32)]
        meet += turn % 2*2
        for y in range(32):
            away = abs(y - middle)
            for x in range(first if both else meet, last):
                light = 2 if x < meet else 4
                ripple = (x//4 + (turn if x < meet else -turn)) % 4 == 0
                if away <= 5 + ripple:
                    rows[y][x] = 1 if away <= 2 else light if away <= 4 else light + 1
            for x in range(meet - 14, meet + 15):
                far = (x - meet)**2 + (y - middle)**2
                if far < (150 if both else 70) + turn % 2*30:
                    rows[y][x] = (1 if far < (90 if both else 40) else
                                  2 if both and x < meet else 4)
        return rows

    def half(start):
        def show(meeting):
            return [[Piece(-24, -24, 64, 32, False, b''.join(
                bytes(row[start:start+64]) for row in frame(*meeting, turn)))]*4
                for turn in range(4)]

        nothing = [Piece(-24, -24, 64, 32, False, bytes(64*32))]*4
        # Only AT_GOKU repeats by itself. The others play once, so they are longer.
        return Look(art.add_sprite({STAND: [nothing, nothing]} | {
            pose: show(meeting)*(1 if pose == AT_GOKU else 8)
            for pose, meeting in poses.items()}, art.match(colors), FIGHTER, shadow=False), 0)

    return [half(0), half(64)]


def draw(art, colors, rows):
    """One animation of a small thing on the ground, and its table of colors."""
    empty = '.' * 32
    cells = [empty]*(29 - len(rows)) + [row.center(32, '.') for row in rows] + [empty]*3
    pixels = bytes(int(cell) if cell != '.' else 0 for row in cells for cell in row)
    frame = [Piece(-8, -24, 32, 32, False, pixels)]*4
    return [frame, frame], art.match([(0, 0, 0), *colors])


def add_drawing(art, colors, rows):
    """Something drawn as rows of color numbers with dots around them."""
    animation, table = draw(art, colors, rows)
    return Look(art.add_sprite({STAND: animation}, table), 0)


def add_barrier(art):
    """A post of light. Several side by side make a fence, and sparks run up along them."""
    colors = [(0, 0, 0), (255, 255, 255), (152, 224, 255), (72, 144, 248)]

    def frame(turn):
        """A net of light, 16 pixels wide, on a bright foot that covers the shadow.

        Nobody could bump into someone without a shadow.
        """
        rows = [bytearray(32) for _ in range(32)]
        for y in range(32):
            for x in range(16):
                if (x + y) % 8 == 0 or (x - y) % 8 == 0:
                    rows[y][x+8] = 1 if (y + 2*turn) % 16 < 3 else 2 if y % 8 < 4 else 3
                if y >= 25:
                    rows[y][x+8] = 3 if y in (25, 31) else 1 if (x + 2*turn) % 16 < 4 else 2
        return [Piece(-8, -24, 32, 32, False, b''.join(map(bytes, rows)))]*4

    return Look(art.add_sprite({STAND: [frame(turn) for turn in range(8)]}, art.match(colors)),
                0)


def add_magazine(art):
    return add_drawing(
        art, [(40, 32, 48), (248, 248, 240), (240, 120, 160), (72, 144, 224), (176, 176, 184)],
        ['.1111111111111.', '122222212222221', '123333212444221', '123333212444221',
         '123333212222221', '122222212555221', '125552212222221', '122222212555221',
         '.1111111111111.'])


def add_herb(art):
    return add_drawing(
        art, [(24, 56, 24), (40, 136, 40), (128, 232, 80), (248, 72, 72)],
        ['.....111.....', '....14441....', '.11.14441.11.', '1331.141.1331', '1233112113321',
         '.12332123321.', '..1223232211.', '...1122211...', '....13231....', '...1332331...',
         '....11111....'])


# One for the bag. Its icon there is the same drawing.
SPRIG_COLORS = [(16, 64, 32), (56, 168, 56), (168, 240, 96), (232, 248, 200)]
SPRIG = ['......11.....', '.11..1331....', '1331.1321.11.', '13321121.1331', '.1322121.1231',
         '..122211.1221', '...1122112221', '.....1222211.', '......12211..', '......1441...',
         '......1441...', '.......11....']


def add_capsule(art):
    return add_drawing(
        art, [(40, 40, 56), (248, 248, 248), (168, 184, 208), (56, 112, 216)],
        ['..1111..', '.144441.', '14444441', '14244441', '11111111', '12222331', '12222331',
         '12222331', '12222331', '.122331.', '..1111..'])


def add_senzu_bag(art):
    return add_drawing(
        art, [(72, 40, 16), (184, 128, 64), (232, 184, 112), (56, 144, 48), (144, 216, 88)],
        ['...1..1...', '..133331..', '...1441...', '..145541..', '.12444431.', '1222333331',
         '1222233331', '1222222331', '.12222221.', '..111111..'])


def add_flowers(art):
    return add_drawing(
        art, [(24, 72, 32), (72, 176, 64), (248, 120, 168), (255, 232, 96), (160, 104, 224)],
        ['..33......55..', '.3443..33.5445', '.3443.3443544.', '..33..3443.55.', '..12...33..21.',
         '..121..12.121.', '...121.12121..', '....1212121...', '.....11211....', '......121.....'])


FISH_COLORS = [(24, 56, 112), (56, 112, 168), (232, 240, 248), (248, 152, 72), (248, 248, 248)]
# Its back above the water, with some foam around it.
FISH = ['............44............', '...........4444...........', '.11......1111111111.......',
        '.1221..1122222222221111...', '..12211222222222222221111.', '..122222222222222222215121',
        '..122222233333333333222221', '.122122223333333333333321.', '.121.1122233333333333311..',
        '.55..55112333333333115555.', '555555..5511111111555..555', '..55555555...555555555555.']


TREE_COLORS = [(16, 72, 40), (48, 176, 80), (152, 240, 120), (176, 120, 72), (88, 48, 24)]
# A small one of the round trees on Namek's maps.
TREE = ['....1111111....', '..11223332211..', '.1223333332221.', '.1233333322221.',
        '122333332222221', '122333222222221', '122222222222221', '122222222222221',
        '.1222222222221.', '.1122222222211.', '...112222211...', '.....11111.....',
        '......545......', '......545......', '......545......', '......545......',
        '......545......', '......545......', '.....55455.....', '...555444555...',
        '..55555555555..']


def add_sapling(art):
    """A tree on its side with bare roots, and the same tree planted."""
    torn, table = draw(art, TREE_COLORS, [
        '...1111111............', '..123332211.........5.', '.12333322221.......55.',
        '1233332222221.....55..', '1233322222221555555555', '1223222222221444444445',
        '1222222222221555555555', '.12222222221......55..', '..112222211........55.',
        '....11111...........5.'])
    return Look(art.add_sprite({STAND: torn, PLANTED_POSE: draw(art, TREE_COLORS, TREE)[0]},
                               table), 0)


def add_boat(art):
    return add_drawing(
        art, [(48, 32, 24), (248, 248, 240), (216, 56, 48), (168, 104, 48)],
        ['......1.......', '......121.....', '......1221....', '......12221...', '......122221..',
         '......1222221.', '......1.......', '13333333333331', '.144444444441.', '..1111111111..'])


def add_stepping_stone(art):
    return add_drawing(
        art, [(56, 48, 48), (184, 176, 168), (144, 136, 128), (104, 96, 96)],
        ['.....11111111111.....', '...112222222222211...', '.1122222222232222211.',
         '122222322222222222221', '122222222222222322221', '132222222232222222231',
         '143332222222222333341', '.1443333333333333441.', '...114444444444411...',
         '.....11111111111.....'])


def add_egg(art):
    return add_drawing(
        art, [(64, 56, 48), (248, 240, 216), (216, 200, 160), (128, 160, 104)],
        ['...1111...', '..122221..', '.12222221.', '.12442221.', '1224422231', '1222222231',
         '1222224431', '1322224431', '.13222231.', '..133331..', '...1111...'])


def add_nest(art):
    return add_drawing(
        art, [(56, 36, 20), (152, 108, 56), (104, 72, 36), (196, 152, 88)],
        ['....1111111111111111....', '..11242242242242242211..', '.1243333333333333333421.',
         '124331111111111111133421', '142331111111111111133241', '124233311111111113332421',
         '142422333333333333242241', '.1242424224242242424221.', '..11224242242242424211..',
         '....1111111111111111....'])


def add_artifact(art, color):
    """Draw a round jewel in a gold ring."""
    dark = tuple(n//2 for n in color)
    colors = [(0, 0, 0), (255, 255, 255), color, dark, (248, 200, 64), (120, 80, 16)]
    pixels = bytearray(16*16)
    for y in range(16):
        for x in range(16):
            away = (2*x - 15)**2 + (2*y - 15)**2
            shade = 2 if x + y < 17 else 3
            pixels[16*y + x] = (1 if 3 < x < 7 and 3 < y < 7 else shade if away < 90 else
                                4 if away < 170 else 5 if away < 230 else 0)
    jewel = [Piece(0, -16, 16, 16, False, bytes(pixels))]*4
    return Look(art.add_sprite({STAND: [jewel, jewel]}, art.match(colors)), 0)


def add_krillin(art, alfe):
    source = sprite_import.RomImage(root, GAMES['ALFE'], alfe)

    def pose(number, count):
        facings = [sprite_import.donor_frames(source, 'webfoot-piece-run', KRILLIN_ART, number,
                                              facing) for facing in range(4)]
        return [[piece(facing[n]) for facing in facings] for n in range(count)]

    def piece(frame):
        shape, pixels = sprite_import.frame_indices(source, frame)
        return Piece(-shape.width//2 + 8, -24, shape.width, shape.height, shape.horizontal_flip,
                     unswizzle_tiles(pixels, shape.width, shape.height, colour_256=True))

    table = art.match([expand_bgr555(n & 0x7FFF)
                       for n in unpack_from('<256H', alfe, LOG2_PALETTE)])
    sprite = art.add_sprite({STAND: pose(0, 2), WALK: pose(1, 4)}, table)
    if made := add_remade(art, 'krillin'):
        return Look(sprite, made)
    portrait = unpack_from('<I', alfe, KRILLIN_PORTRAIT)[0] - BASE
    pixels = webfoot_lz.unpack(alfe, portrait, maximum_output=4096).data
    return Look(sprite, art.add_portrait(pixels, table))


def add_cast(art, games):
    alge = games['ALGE']
    made = [add_krillin(art, games['ALFE']),
            # Nearest colors turn Bulma's three hair shades green and grey, so choose them.
            add_from_log1(art, alge, LOG1_BULMA, 'bulma', {7: 180, 8: 173, 9: 71}),
            add_from_log1(art, alge, LOG1_GOHAN, 'gohan'),
            add_fighter(art, alge, LOG1_RADITZ, 'raditz', hurt=12),
            add_from_log1(art, alge, LOG1_CHICHI, 'chichi'),
            add_fallen(art, alge, LOG1_RADITZ, RADITZ),
            add_beam(art),
            add_from_log1(art, alge, LOG1_MEZ, 'mez'),
            add_from_log1(art, alge, LOG1_GOZ, 'goz'),
            add_stander(art, alge, LOG1_KAMI, 'kami'),
            add_fighter(art, alge, LOG1_NAPPA, 'nappa'),
            add_fallen(art, alge, LOG1_NAPPA, NAPPA),
            add_fighter(art, alge, LOG1_VEGETA, 'vegeta'),
            add_fallen(art, alge, LOG1_VEGETA, VEGETA),
            add_great_ape(art, alge),
            add_saibaman(art, alge),
            add_from_log1(art, alge, LOG1_YOUNG_GOHAN, 'gohan-gi'),
            add_magazine(art),
            add_from_log1(art, alge, LOG1_NEKO, 'neko'),
            add_stander(art, alge, LOG1_WISE_MAN, 'wise-man'),
            add_brawler(art, alge, LOG1_SNAKE, 'princess-snake'),
            add_stander(art, alge, LOG1_ATTENDANT, 'attendant'),
            add_herb(art),
            add_brawler(art, alge, LOG1_ROBBER, 'robber'),
            add_stander(art, alge, LOG1_POLICE, 'police'),
            add_stander(art, alge, LOG1_NAMEKIAN, 'namekian'),
            add_standing(art, alge, LOG1_GARDENER, GARDENER.portrait),
            add_standing(art, alge, LOG1_OLD_NAMEKIAN, OLD_NAMEKIAN.portrait),
            add_standing(art, alge, LOG1_ELDER, ELDER.portrait),
            add_standing(art, alge, LOG1_YOUNG_NAMEKIAN, YOUNG_NAMEKIAN.portrait),
            *(Look(fighter_sprite(art, alge, number), look.portrait) for number, look in zip(
                LOG1_SOLDIERS, (SOLDIER, HORNED_SOLDIER, BLUE_SOLDIER))),
            *(add_artifact(art, color) for color in ((224, 40, 32), (40, 184, 56), (56, 88, 232))),
            add_stander(art, alge, LOG1_LOST_BOY, 'lost-boy'),
            add_stander(art, alge, LOG1_MOTHER, 'mother'),
            add_brawler(art, alge, LOG1_WOLF),
            add_from_log1(art, alge, LOG1_NAMEK_VEGETA, 'vegeta2'),
            Look(add_walker(art, alge, LOG1_ARMORED_KRILLIN[0]), ARMORED_KRILLIN.portrait),
            Look(add_walker(art, alge, LOG1_ARMORED_GOHAN[0]), ARMORED_GOHAN.portrait)]
    squad = [add_fighter(art, alge, source, name, shots=(1, 1, 2, 2) if name == 'jeice' else (1, 2))
             for name, source in LOG1_SQUAD.items()]
    made += squad + [add_fallen(art, alge, source, fighter)
                     for source, fighter in zip(LOG1_SQUAD.values(), squad)]
    frieza = [add_fighter(art, alge, source, f'frieza{form}')
              for form, source in enumerate(LOG1_FRIEZA, 1)]
    made += frieza + [add_fallen(art, alge, LOG1_FRIEZA[-1], frieza[-1])]
    made.append(add_capsule(art))
    made += [add_stander(art, alge, source, name) for source, name in (
        (LOG1_SUE, 'sue'), (LOG1_CORY, 'cory'), (LOG1_SUES_FATHER, 'sues-father'),
        (LOG1_APRON_MOTHER, 'apron-mother'))]
    made += [add_flowers(art), add_boat(art), add_stepping_stone(art),
             add_brawler(art, alge, LOG1_PTERODACTYL, 'pterodactyl'), add_egg(art), add_nest(art),
             add_sapling(art), add_sapling(art), add_drawing(art, TREE_COLORS, TREE),
             Look(add_walker(art, alge, LOG1_GOHAN_APE), GREAT_APE.portrait), *add_clash(art)]
    made += [add_standing(art, alge, number, 0) for number in LOG1_ARMY]
    made += [add_drawing(art, SPRIG_COLORS, SPRIG),
             add_standing(art, alge, LOG1_NURSE[0], NURSE.portrait)]
    officers = [*zip(LOG1_OFFICERS, (SQUAD_LEADER, GENERAL, COMMANDER),
                     (NO_PAINT, NO_PAINT, BLUE_FACE))]
    made += [Look(fighter_sprite(art, alge, source[0], paint=paint), who.portrait)
             for source, who, paint in officers]
    made += [add_fallen(art, alge, *officer) for officer in officers]
    made += [add_barrier(art), add_drawing(art, FISH_COLORS, FISH), add_senzu_bag(art)]
    # Added last, so that no other portrait's number changes.
    late = [add_portrait(art, alge, LOG1_ARMORED_GOHAN[1], 'gohan-armor'),
            add_portrait(art, alge, LOG1_SOLDIER_PORTRAIT, 'soldier'),
            add_portrait(art, alge, LOG1_NAMEKIAN[1], 'dende'),
            add_portrait(art, alge, LOG1_NURSE[1], 'nurse'),
            add_portrait(art, alge, LOG1_OFFICERS[1][1], 'general'),
            add_portrait(art, alge, LOG1_OFFICERS[2][1], 'commander'),
            add_portrait(art, alge, LOG1_ARMORED_KRILLIN[1], 'krillin-armor')]
    if made != [KRILLIN, BULMA, GOHAN, RADITZ, CHICHI, FALLEN_RADITZ, BEAM, MEZ, GOZ, KAMI,
                NAPPA, FALLEN_NAPPA, VEGETA, FALLEN_VEGETA, GREAT_APE, SAIBAMAN, YOUNG_GOHAN,
                MAGAZINE, NEKO, WISE_MAN, PRINCESS_SNAKE, ATTENDANT, HERB, ROBBER, POLICE,
                NAMEKIAN, GARDENER, OLD_NAMEKIAN, ELDER, YOUNG_NAMEKIAN, SOLDIER, HORNED_SOLDIER,
                BLUE_SOLDIER, *ARTIFACTS, LOST_BOY, MOTHER, WOLF, NAMEK_VEGETA, ARMORED_KRILLIN,
                ARMORED_GOHAN, RECOOME, BURTER, JEICE, GINYU, FALLEN_RECOOME, FALLEN_BURTER,
                FALLEN_JEICE, FALLEN_GINYU, *FRIEZA, FALLEN_FRIEZA, CAPSULE, SUE, CORY,
                SUES_FATHER, APRON_MOTHER, FLOWERS, BOAT, STEPPING_STONE, PTERODACTYL, EGG, NEST,
                *SAPLINGS, NAMEK_TREE, GOHAN_APE, *CLASH, *ARMY, SMALL_HERB, NURSE, SQUAD_LEADER,
                GENERAL, COMMANDER, FALLEN_LEADER, FALLEN_GENERAL, FALLEN_COMMANDER,
                BARRIER, BIG_FISH, SENZU_BAG]:
        raise ValueError(f'Cast numbers changed: {made}')
    if late != [ARMORED_GOHAN.portrait, SOLDIER.portrait, GARDENER.portrait, NURSE.portrait,
                GENERAL.portrait, COMMANDER.portrait, ARMORED_KRILLIN.portrait]:
        raise ValueError(f'Portrait numbers changed: {late}')
