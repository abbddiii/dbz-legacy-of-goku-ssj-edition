"""Add sprites and portraits to the game's tables, in its shared palette."""
from struct import pack, pack_into, unpack_from
from typing import NamedTuple

from rom import BASE, SIZE, pointers
from tools.webfoot.formats import webfoot_lz
from tools.webfoot.formats.sprite_graphics import decode_palette, swizzle_tiles

# The code's pointers to each table, and the object palette.
SPRITES, PORTRAITS, PALETTE = 0x3C0, 0x12194, 0x5652C
SPRITE_COUNT, PORTRAIT_COUNT = 297, 163
FIRST_SPRITE = 10  # The first registry entry is sprite 10.
HEADER = 84  # A sprite's header. Its first byte counts the animations that follow.
FRAME_BYTES = 2  # Where the header keeps the size of a frame.
SHADOW = slice(8, 12)  # The shadow's size and place in the header. All zero for none.
MOST_FRAME_BYTES = 4096  # The engine unpacks a frame into a space this big.
# Animations by number. An enemy asks for the ones its behavior needs.
STAND, WALK, BLAST, PUNCH, KICK, STRIKE, BLOCK, HURT, SHOOT = 0, 1, 3, 4, 5, 6, 7, 9, 18
# Original sprites whose body size and animations new fighters follow.
FIGHTER, GIANT, BRAWLER = 72, 78, 70
# The hardware's attributes for each size.
SHAPES = {(8, 16): (0xA000, 0), (16, 8): (0x6000, 0), (8, 32): (0xA000, 0x4000),
          (32, 8): (0x6000, 0x4000), (16, 16): (0x2000, 0x4000), (16, 32): (0xA000, 0x8000),
          (32, 16): (0x6000, 0x8000), (32, 32): (0x2000, 0x8000), (32, 64): (0xA000, 0xC000),
          (64, 32): (0x6000, 0xC000), (64, 64): (0x2000, 0xC000)}
FLIPPED = 0x1000
FRAME_TILES = 16  # Where a frame of one piece names its tiles.
FRAME = 16  # A frame of an animation is four pointers, one for each direction.


class Look(NamedTuple):
    """How someone appears: the number of a sprite, and of a portrait or 0 for none."""
    sprite: int
    portrait: int


class Piece(NamedTuple):
    x: int
    y: int
    width: int
    height: int
    flipped: bool
    pixels: bytes  # Color numbers from the original game's palette.


def match(colors, palette, fixed=None):
    """A table from each original color to the closest one here. Color 0 is transparent."""
    table = [0] + [min(range(1, 256), key=lambda i: sum(
        (a-b)**2 for a, b in zip(rgb, palette[i]))) for rgb in colors[1:]]
    for index, color in (fixed or {}).items():
        table[index] = color
    return bytes(table).ljust(256, b'\0')


class Art:
    def __init__(self, image):
        self.image, self.sprites, self.portraits, self.tiles = image, [], [], {}
        self.palette = decode_palette(bytes(image.data), PALETTE).rgb

    def match(self, colors, fixed=None):
        return match(colors, self.palette, fixed)

    def put_pixels(self, pixels):
        if pixels not in self.tiles:
            self.tiles[pixels] = self.image.put(webfoot_lz.build_stored(pixels))
        return self.tiles[pixels]

    def put_animation(self, frames, table):
        records = []
        for piece in (piece for frame in frames for piece in frame):
            tiles = self.put_pixels(swizzle_tiles(piece.pixels.translate(table), piece.width,
                                                  piece.height, colour_256=True))
            box = pack('<bbBB', piece.x, piece.y, piece.width, piece.height)
            shape, size = SHAPES[piece.width, piece.height]
            records.append(self.image.put(
                pack('<I', 1) + box + box
                + pack('<HHI', shape, size | FLIPPED*piece.flipped, BASE + tiles)))
        return self.image.put(pack('<I', len(frames)) + pointers(records))

    def add_sprite(self, animations, table, model=FIRST_SPRITE, shadow=True,
                   still=False):
        """Add a character. Return its sprite number.

        Animations maps numbers to frames. The model is an original sprite to copy the body
        size from. Any other animation it has shows this character standing. Something `still`,
        that nobody hits, takes no more room on a map than it needs.
        """
        header, original = self.read_sprite(model)
        # Someone who is hit flashes, drawn from a copy that has only this many bytes.
        size, = unpack_from('<H', header, FRAME_BYTES)
        size = max(0 if still else size, *(len(piece.pixels) for frames in animations.values()
                           for frame in frames for piece in frame))
        if size > MOST_FRAME_BYTES:
            raise ValueError(f'A frame of {size} bytes is too big for the engine')
        pack_into('<H', header, FRAME_BYTES, size)
        if not shadow:
            header[SHADOW] = bytes(4)
        made = {number: self.put_animation(frames, table)
                for number, frames in animations.items()}
        return self.put_sprite(header, [
            made.get(n, made[STAND] if at else None) for n, at in enumerate(original)])

    def read_sprite(self, number):
        """An original sprite's header and its animations' places, or None for a missing one."""
        image = self.image
        at = image.follow(image.follow(SPRITES) + 4*(number - FIRST_SPRITE)) + HEADER
        return bytearray(image.data[at-HEADER:at]), [
            image.follow(slot) if image.word(slot) else None
            for slot in range(at, at + 4*image.data[at-HEADER], 4)]

    def put_sprite(self, header, animations):
        """Add a sprite whose animations are stored already."""
        self.sprites.append(self.image.put(header + b''.join(
            bytes(4) if at is None else pointers([at]) for at in animations)))
        return FIRST_SPRITE + SPRITE_COUNT + len(self.sprites) - 1

    def copy_animation(self, at, table):
        """Copy an animation in other colors. Return its place."""
        image, count = self.image, self.image.word(at)
        frames = [self.copy_frame(image.follow(frame), table)
                  for frame in range(at + 4, at + 4 + FRAME*count, 4)]
        return image.put(pack('<I', count) + pointers(frames))

    def copy_frame(self, at, table):
        image = self.image
        tiles = webfoot_lz.unpack(bytes(image.data[:SIZE]), image.follow(at + FRAME_TILES)).data
        return image.put(image.data[at:at+FRAME_TILES]
                         + pointers([self.put_pixels(tiles.translate(table))]))

    def add_portrait(self, pixels, table):
        """Add a 64x64 portrait, doubling a 32x32 one. Return its number."""
        if len(pixels) == 32*32:
            pixels = bytes(pixels[y//2*32 + x//2] for y in range(64) for x in range(64))
        self.portraits.append(self.put_pixels(pixels.translate(table)))
        return PORTRAIT_COUNT + len(self.portraits) - 1

    def save(self):
        self.image.extend_table(SPRITES, SPRITE_COUNT, self.sprites)
        self.image.extend_table(PORTRAITS, PORTRAIT_COUNT, self.portraits)
