"""How the story begins, told over a sky full of stars, as in The Legacy of Goku."""
from random import Random

from atlas import ISLAND, STARS
from log1 import Map
from maps import VIEW, replace_map, stamp
from opening import DOORSTEP
from places import ALWAYS, open_place
from script import Say, travel, wait

WIDTH, HEIGHT = VIEW[0]//8, VIEW[1]//8
BLACK, WHITE = (0, 0, 0), (248, 248, 248)
COLORS = [BLACK, BLACK, (72, 72, 104), (136, 136, 176), WHITE, (248, 224, 144)]
NIGHT, FAINT, DIM, BRIGHT, GOLD = bytes([1])*64, 2, 3, 4, 5
# Pixels around the middle of a star. Most are single pixels.
SPECK = {(0, 0): BRIGHT}
STAR = {**SPECK, (1, 0): DIM, (-1, 0): DIM, (0, 1): DIM, (0, -1): DIM}
GOLDEN = {**STAR, (0, 0): GOLD}
KINDS = [({(0, 0): FAINT}, 110), ({(0, 0): DIM}, 60), (SPECK, 30), (STAR, 7), (GOLDEN, 3)]
WORDS = ['Our story begins with Goku, a hero with a kind heart and a huge appetite.',
         'He grew up looking for adventure with his friends. That was a long time ago.',
         'Now, after five years, they all meet again at the house of his old teacher, '
         'Master Roshi.',
         'And Goku is bringing someone new: his little son, Gohan...']


def draw_stars():
    """A sky as large as the screen. It is in front of everyone, so Goku isn't seen in it."""
    sky, dice = [NIGHT]*(WIDTH*HEIGHT), Random(1)
    for star, count in KINDS:
        for _ in range(count):
            stamp(sky, WIDTH, star, [dice.randrange(2, size - 2) for size in VIEW])
    return sky


def add_prologue(image, text):
    sky = open_place(image, text, STARS)
    sky.regions = []
    empty, open_ground = [bytes(64)]*(WIDTH*HEIGHT), [True]*(WIDTH*HEIGHT)
    replace_map(image, sky, Map(WIDTH, HEIGHT, [draw_stars(), empty, empty], open_ground,
                                open_ground, open_ground, COLORS), [])
    sky.scene([wait(60), *(Say(0, words) for words in WORDS), travel(ISLAND, *DOORSTEP)], ALWAYS)
    sky.save()
