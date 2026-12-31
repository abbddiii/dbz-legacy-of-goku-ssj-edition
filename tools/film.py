"""Play the short films of The Legacy of Goku.

The original stores them in Autodesk's FLIC format, 120 by 80 pixels, with a new picture every
seven frames of the console. Here every picture is packed on its own, as the tiles of a map, so
the console's own program can unpack it. Two layers show it at twice its size, one pixel apart and
half see-through, which softens the large pixels.
"""
from struct import pack, unpack_from

from log1 import pack_lz77
from rom import BASE, pointers
from script import COMMANDS, SHOW_WISH

WIDTH, HEIGHT = 120, 80
HEADER, PICTURE_HEADER, PIECE_HEADER = 128, 16, 6
COLORS, CHANGES, RUNS = 4, 12, 15  # The kinds of pieces the original's films use.
ACROSS, DOWN, BLANK = WIDTH//8, HEIGHT//8, WIDTH*HEIGHT//64  # In tiles.

# The engine runs one state at a time: a table of routines and what they share. It calls STEP on
# every frame until that returns 1. This is the table of the state that shows the first screen.
FIRST_STATE, ROUTINES, START, STEP = 0x49354, 12, 1, 5
RUN_STATE, SET_ASIDE, FILL = 0x3D8A0, 0x3D5B8, 0x4912C
ENGINE = 0x0805561C  # The engine leaves the layers alone while a byte of what this names is 0.
MAP, PALETTE = 0x0600F800, 0x05000000
LAYERS, BLEND, KEYS, NO_KEYS = 0x04000008, 0x04000050, 0x04000130, 0x3FF
TIMER = 0x0400010C  # At 1024 cycles a step, a picture's seven frames take it 1920 steps.
SCREEN, DISPLAY = 0x1F00, 0x0C02  # Where the map is, and the two layers that can be enlarged.
HALF, WHOLE = 0x80, 0x100  # Steps through a picture per pixel.

# Play the film in r0.
PLAY = bytes.fromhex('10b5 0446 1020 2f4b 00f0 58f8 2e49 0160 4460 2b4b 00f0 52f8 10bd')
# Copy the parts at the head of the film to their places, and start the console's third timer,
# which nothing else uses. The state is in r0.
BEGIN = bytes.fromhex(
    '70b5 0646 0021 c160 2a4a 1268 5170 0124 a406 8022 2280 0322 d203 0620 0006 254b 00f0 3ff8'
    '7568 07cd 0bdf 07cd 0028 fbd1 7560 2180 2449 8922 0a80 8322 4a80 0022 0a80 b260 70bd')
# When its time has come, show the picture that is ready and unpack the next one out of sight. That
# can take longer than a frame, so this goes by the timer instead of counting frames. Any button
# ends the film. It goes back to its caller through r3, like PLAY.
GO_ON = bytes.fromhex(
    '30b5 0446 1b49 0988 1b4a 9142 21d1 1c49 0888 a268 801a 0004 19d4 0f21 c901 5218 a260 0121'
    '8906 e268 9300 144d 2b43 8b81 0133 cb81 0123 5a40 e260 6568 01cd 0028 07d0 6560 9103 0622'
    '1206 8918 12df 0020 30bd 0b49 0020 4880 0120 30bd 1847 c046')

WISH = 0x4E4F44  # Shenron over Kame House, in the original.
# Show the film of the wish from a script. Afterwards the engine looks after the layers again. It
# would draw over the film's last picture, so the layers are off until a map loads.
SHOW = bytes.fromhex(
    '70b5 074c 2468 6578 0648 074b 00f0 06f8 0421 0906 0020 0880 6570 70bd 1847 c046')


def read_film(data, at):
    """The film's 256 colors as they are in memory, and its pictures, one byte per pixel."""
    count = unpack_from('<H', data, at + 6)[0]
    at += HEADER
    colors, screen, pictures = [], bytearray(WIDTH*HEIGHT), []
    for _ in range(count):
        size, _, pieces = unpack_from('<I2H', data, at)
        piece = at + PICTURE_HEADER
        for _ in range(pieces):
            length, kind = unpack_from('<IH', data, piece)
            body = data[piece+PIECE_HEADER:piece+length]
            if kind == COLORS:
                if body[:4] != bytes((1, 0, 0, 0)):
                    raise ValueError('Only whole palettes are supported')
                rgb = [value >> 3 for value in body[4:]]
                colors = [r | g << 5 | b << 10 for r, g, b in zip(*[iter(rgb)]*3)]
            elif kind == CHANGES:
                change_lines(screen, body)
            elif kind == RUNS:
                draw_runs(screen, body)
            else:
                raise ValueError(f'Unknown piece {kind} in a film')
            piece += length
        pictures.append(bytes(screen))
        at += size
    return colors, pictures


def draw_runs(screen, body):
    """Draw a whole picture: each line is a count to skip, then runs of one color or of many."""
    at = 0
    for line in range(HEIGHT):
        x, at = line*WIDTH, at + 1
        while x < (line + 1)*WIDTH:
            count, at = body[at], at + 1
            if count < 128:
                screen[x:x+count], at = body[at:at+1]*count, at + 1
            else:
                count = 256 - count
                screen[x:x+count], at = body[at:at+count], at + count
            x += count


def change_lines(screen, body):
    """Change parts of some lines. Here the long counts are those of one color."""
    first, lines = unpack_from('<2H', body)
    at = 4
    for line in range(first, first + lines):
        x, parts, at = line*WIDTH, body[at], at + 1
        for _ in range(parts):
            x, count, at = x + body[at], body[at+1], at + 2
            if count < 128:
                screen[x:x+count], at = body[at:at+count], at + count
            else:
                count = 256 - count
                screen[x:x+count], at = body[at:at+1]*count, at + 1
            x += count


def in_tiles(picture):
    return b''.join(picture[at:at+8] for top in range(0, HEIGHT, 8) for left in range(0, WIDTH, 8)
                    for at in range(top*WIDTH + left, (top + 8)*WIDTH + left, WIDTH))


def add_film(image, data, at):
    """Bring a film over. Return where it is."""
    colors, pictures = read_film(data, at)
    rows = [bytes(range(y*ACROSS, (y + 1)*ACROSS)) + bytes([BLANK]) for y in range(DOWN)]
    # The far layer is one pixel lower and further right, and both are at twice their size.
    layers = pack('<4H', 0, 0, SCREEN, SCREEN + 1) + bytes(16) + b''.join(
        pack('<4H2i', HALF, 0, 0, HALF, -shift, -shift) for shift in (0, HALF))
    head = b''.join(pack('<3I', BASE + image.put(part), to, len(part)//2) for part, to in (
        (b''.join(rows).ljust(256, bytes([BLANK])), MAP), (pack('<256H', *colors), PALETTE),
        (layers, LAYERS), (bytes.fromhex('4408 0808'), BLEND)))
    frames = pointers(image.put(pack_lz77(in_tiles(picture))) for picture in pictures)
    return image.put(head + pack('<3I', 0, DISPLAY, 0) + frames + bytes(4))


def add_player(image):
    """Add the routine that plays the film in r0. Return where it is."""
    routines = [(FIRST_STATE + at) & 0xFFFFFFFF
                for at in unpack_from(f'<{ROUTINES}I', image.data, FIRST_STATE)]
    code = image.free
    routines[START] = code + len(PLAY) + 1
    routines[STEP] = code + len(PLAY + BEGIN) + 1
    table = code + len(PLAY + BEGIN + GO_ON) + 9*4
    return image.put(PLAY + BEGIN + GO_ON + pack(
        '<9I', *(BASE + at + 1 for at in (RUN_STATE, SET_ASIDE)), BASE + table, ENGINE,
        BASE + FILL + 1, KEYS, NO_KEYS, SCREEN, TIMER) + pack(
        f'<{ROUTINES}I', *((at - table) & 0xFFFFFFFF for at in routines)))


def add_wish(image, data, play):
    """Make the script command that shows Shenron. `play` is the player's place."""
    image.point(COMMANDS + 4*SHOW_WISH, image.put(
        SHOW + pack('<3I', ENGINE, BASE + add_film(image, data, WISH), BASE + play + 1)) + 1)
