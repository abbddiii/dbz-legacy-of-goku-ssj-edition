"""New signs for Pepper Town, whose streets are Hercule City's in this game's own art."""
from maps import BEHIND, FRONT, OVERHEAD, Picture
from sidequests import TOWN

STONE = {*range(9, 16), 0x74}  # The grays of the statues.
# Capital letters, seven pixels high.
LETTERS = {
    'A': ' ### |#   #|#   #|#####|#   #|#   #|#   #',
    'B': '#### |#   #|#   #|#### |#   #|#   #|#### ',
    'C': ' ### |#   #|#    |#    |#    |#   #| ### ',
    'E': '#####|#    |#    |#### |#    |#    |#####',
    'F': '#####|#    |#    |#### |#    |#    |#    ',
    'K': '#   #|#  # |# #  |##   |# #  |#  # |#   #',
    'N': '#   #|##  #|##  #|# # #|#  ##|#  ##|#   #',
    'O': ' ### |#   #|#   #|#   #|#   #|#   #| ### ',
    'P': '#### |#   #|#   #|#### |#    |#    |#    ',
    'R': '#### |#   #|#   #|#### |# #  |#  # |#   #',
    'T': '#####|  #  |  #  |  #  |  #  |  #  |  #  ',
    'W': '#   #|#   #|#   #|# # #|# # #|## ##|#   #',
    ' ': '   |   |   |   |   |   |   ',
}


def write(words, middle, top, gap, bold=False):
    """The pixels of a line of letters around the middle of a sign."""
    pixels, x = set(), 0
    for letter in words:
        rows = LETTERS[letter].split('|')
        for y, row in enumerate(rows):
            for column in (n for n, mark in enumerate(row) if mark == '#'):
                pixels |= {(x + column + more, top + y) for more in range(1 + bold)}
        x += len(rows[0]) + bold + gap
    left = middle - (x - gap)//2
    return {(left + x, y) for x, y in pixels}


def board(left, top, right, bottom, color):
    """A plain piece of a sign to write on."""
    return {(x, y): color for x in range(left, right) for y in range(top, bottom)}


def shaded(letters, face, shadow):
    return {(x + 1, y): shadow for x, y in letters} | dict.fromkeys(letters, face)


def paint_bank(image):
    letters = write('PEPPER TOWN BANK', 524, 14, 2)
    Picture(image, TOWN, BEHIND).paint(
        board(464, 14, 584, 21, 0x22) | shaded(letters, 0x27, 0x26))


def paint_cafe(image, street):
    """Two statues of Hercule carry the sign. Nobody knows him yet, so it hangs on the wall."""
    letters = write('PEPPER CAFE', 508, 9, 2, bold=True)
    lintel = Picture(image, street, OVERHEAD)  # The wall over the door, with their elbows.
    lintel.paint({spot: 0 for spot in board(424, 19, 464, 45, 0) if lintel.color(*spot) in STONE})
    Picture(image, street, FRONT).paint(
        board(446, 21, 572, 96, 0) | board(456, 9, 564, 18, 0x0B)
        # Their hands were on the lower edge.
        | board(449, 18, 566, 19, 0x0C) | board(449, 19, 565, 20, 0x0A)
        | board(449, 20, 566, 21, 0x0C)
        | shaded(letters, 0x09, 0x01))


def take_down_poster(image, street):
    """Hercule's face, on the wall at the right end of the street."""
    wall = Picture(image, street, BEHIND)
    bricks = 704, 16  # A clean piece of the wall, and how far its pattern goes until it repeats.
    wall.paint({(x, y): wall.color(bricks[0] + x % bricks[1], y)
                for x, y in board(720, 40, 744, 73, 0)})


def paint_desk(image, cafe):
    """The letters HC on the desk become PC."""
    Picture(image, cafe, BEHIND).paint(
        board(154, 229, 157, 231, 0x6D) | board(157, 234, 159, 237, 0x6A))


def paint_signs(image, street, cafe):
    paint_bank(image)
    paint_cafe(image, street)
    take_down_poster(image, street)
    paint_desk(image, cafe)
