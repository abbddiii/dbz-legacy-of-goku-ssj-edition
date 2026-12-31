"""Things drawn for this game: beams, plants, stones and whatever else lies around.

Small ones are rows of color numbers, with dots where nothing is drawn.
"""
from math import cos, pi

from art import BLAST, FIGHTER, KICK, PUNCH, STAND, STRIKE, WALK, Look, Piece

PLANTED_POSE = 1  # A sapling lies on its side, and in this pose it stands.
# Which pose shows the two beams where. Vegeta's is alone in the first two.
FIRED, NEAR, AT_GOKU, MIDDLE, AT_VEGETA = BLAST, PUNCH, WALK, KICK, STRIKE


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
    side = 16 if len(rows) <= 13 and max(map(len, rows)) <= 16 else 32
    empty = '.' * side
    cells = [empty]*(side - 3 - len(rows)) + [row.center(side, '.') for row in rows] + [empty]*3
    pixels = bytes(int(cell) if cell != '.' else 0 for row in cells for cell in row)
    frame = [Piece(8 - side//2, 8 - side, side, side, False, pixels)]*4
    return [frame, frame], art.match([(0, 0, 0), *colors])


def add_drawing(art, colors, rows):
    """Something drawn as rows of color numbers with dots around them."""
    animation, table = draw(art, colors, rows)
    return Look(art.add_sprite({STAND: animation}, table, still=True), 0)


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
