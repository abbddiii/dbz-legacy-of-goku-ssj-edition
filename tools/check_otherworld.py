"""Play the chapter after Raditz in headless mGBA, from King Yemma to Kami's Lookout.

The build is the real game with one change: a new game begins in King Yemma's office with the
halo on. Captures go to local/otherworld-*.png for visual review. Pass a libretro mGBA core to
override the default.
"""
import argparse

import cast
import opening
import otherworld as chapter
import story
from check_story import LEVEL_4, Player, set_stats
from emulator import CORE, GOKU, LEFT, UP, check
from rom import read_games
from script import travel, wear
from start import build

POINTS, LOOK = GOKU + 0x2C, GOKU + 0x14


def build_from_office():
    original = opening.travel
    opening.travel = lambda *_: wear(cast.DEAD_GOKU) + travel(story.OFFICE, 232, 416)
    try:
        return build(read_games())
    finally:
        opening.travel = original


def leave(p, exit, wanted, around=None):
    p.go(*exit, around=around)
    check(f'the way leads to {wanted}', p.here() == wanted, p.here())


def step_into(p, spot, key, flag, name):
    """Walk to the edge of a scene, step into it and read until its flag goes up."""
    p.go(*spot)
    p.e.run(40, key)
    p.e.run(20)
    p.e.capture(f'otherworld-{name}')
    p.press_until(lambda: p.flag(flag), name)


def play(core):
    p = Player(core, build_from_office())
    e = p.e
    set_stats(p, *LEVEL_4)

    def meet(who, flag, name=None):
        x, y = p.find(who)[0]
        p.go(x, y + 32, around=(x, y))
        p.talk(who, lambda: p.flag(flag))
        if name:
            e.capture(f'otherworld-{name}')

    p.press_until(lambda: p.flag(story.MET_YEMMA), 'meeting King Yemma')
    p.free()
    leave(p, (232, 464), (1, 5))
    leave(p, (344, 308), (1, 2))
    leave(p, (4, 156), chapter.SNAKE_WAY)
    step_into(p, (180, 172), LEFT, chapter.LONG_WALK, 'road')
    e.run(200)
    check('the road repeats', p.here() == chapter.SNAKE_WAY and e.position()[0] > 800)
    step_into(p, (180, 172), LEFT, chapter.LANDED, 'fall')
    p.free()
    check('Goku is in HFIL', p.here() == chapter.LANDING, p.here())

    meet(cast.MEZ, chapter.MET_MEZ, 'mez')
    p.free()
    leave(p, (322, 8), chapter.BEND, around=p.find(cast.MEZ)[0])
    meet(cast.GOZ, chapter.GOZ_LEFT_BEND, 'goz')
    p.free()
    check('Goz runs off', not p.find(cast.GOZ))
    leave(p, (300, 100), chapter.LEDGE)
    p.heal()
    check('a level 4 Goku can beat a zombie', p.fight(chapter.ZOMBIE[1]), f'health {p.health()}')
    meet(cast.GOZ, chapter.GOZ_LEFT_LEDGE)
    p.free()
    check('Goz runs off again', not p.find(cast.GOZ))
    leave(p, (190, 8), chapter.LAKE)
    meet(cast.GOZ, chapter.CAUGHT_GOZ, 'caught')
    p.free()
    leave(p, (4, 200), chapter.SHORE, around=p.find(cast.GOZ)[0])
    leave(p, (300, 60), chapter.ORCHARD)
    p.go(455, 280)
    e.run(20, UP)
    p.press_until(lambda: p.flag(chapter.ATE_FRUIT), 'taking the fruit')
    e.run(200)
    e.capture('otherworld-fruit')
    p.press_until(lambda: p.here() == chapter.PLANET, 'the crack to King Kai')
    e.run(200)

    points = e.read(POINTS, 1)[0]
    meet(cast.KING_KAI, chapter.MET_KAI, 'kai')
    p.free()
    for flag in chapter.BUBBLES_RAN:
        meet(cast.BUBBLES, flag, 'bubbles')
        p.free()
    check('Bubbles is caught', not p.find(cast.BUBBLES))
    meet(cast.KING_KAI, chapter.GREGORY_STARTED)
    p.free()
    for flag in chapter.GREGORY_RAN:
        meet(cast.GREGORY, flag, 'gregory')
        p.free()
    meet(cast.KING_KAI, chapter.TRAINED, 'trained')
    check('Goku has stat points to spend', e.read(POINTS, 1)[0] == points + chapter.TRAINING)
    p.press_until(lambda: p.flag(chapter.HOME), "Kami's welcome")
    p.free()
    check('Goku is on the Lookout', p.here() == chapter.LOOKOUT, p.here())
    check('he is alive again', e.read(LOOK, 1) == b'\0')
    e.capture('otherworld-home')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--core', default=CORE)
    play(parser.parse_args().core)
    print('Review local/otherworld-*.png')
