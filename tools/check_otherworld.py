"""Play build/start.gba from New Game to Kami's Lookout with a scripted player.

It plays the Raditz chapter first, so Goku arrives with the health, stats and experience he
earned. Pass a libretro mGBA core to override the default. Captures go to local/otherworld-*.png
for visual review.
"""
import argparse
from hashlib import sha256
from pathlib import Path

import cast
import check_story
import otherworld as chapter
from check_story import EXPERIENCE, HEALTH, POINTS, STATS
from emulator import CORE, DOWN, GOKU, LEFT, UP, check, root

LOOK = GOKU + 0x14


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


def survive(p, name):
    alive = p.clear_map()
    check(f'Goku survives {name}', alive, report(p))
    p.spend_points()


def report(p):
    most = int.from_bytes(p.e.read(HEALTH + 2, 2), 'little')
    return (f'health {p.health()} of {most}, stats {list(p.e.read(STATS, 3))}, '
            f'experience {p.e.word(EXPERIENCE)}')


def rematch(p):
    """Take the way through the grove, where Raditz waits."""
    leave(p, (360, 308), chapter.GROVE)
    check('Raditz lets Goku save first', not p.flag(chapter.FOUND_BROTHER))
    step_into(p, (130, 136), DOWN, chapter.FOUND_BROTHER, 'finding Raditz')
    p.free()
    p.win(cast.RADITZ, 'Goku can beat Raditz alone', tries=4)
    p.press_until(lambda: p.flag(chapter.BEAT_BROTHER), 'beating Raditz')
    points = p.e.read(POINTS, 1)[0]
    p.press_until(lambda: p.flag(chapter.REMATCH_OVER), 'the talk after the fight')
    check('the rematch gives stat points',
          p.e.read(POINTS, 1)[0] == points + chapter.REMATCH, report(p))
    p.free()
    p.e.capture('otherworld-rematch')
    p.spend_points()
    leave(p, (4, 80), chapter.ORCHARD)


def lunch(p):
    """Eat at King Kai's table. Goku comes in hungry, so his health is lowered first."""
    leave(p, (306, 192), chapter.ROOM)
    p.e.write(HEALTH, bytes([20, 0]))
    p.e.run(20, UP)
    p.press_until(lambda: p.health() > 20, 'eating lunch')
    p.free()
    check('lunch fills his health', p.e.read(HEALTH, 2) == p.e.read(HEALTH + 2, 2), report(p))
    p.e.capture('otherworld-house')
    leave(p, (124, 148), chapter.PLANET)


def play(core, raw):
    p = check_story.play(core, raw)
    e = p.e
    print('Goku comes to the Other World with', report(p))
    p.spend_points()

    def meet(who, flag, name=None):
        x, y = p.find(who)[0]
        p.go(x, y + 32, around=(x, y))
        p.talk(who, lambda: p.flag(flag))
        if name:
            e.capture(f'otherworld-{name}')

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
    survive(p, 'the ledge')
    meet(cast.GOZ, chapter.GOZ_LEFT_LEDGE)
    p.free()
    check('Goz runs off again', not p.find(cast.GOZ))
    leave(p, (190, 8), chapter.LAKE)
    meet(cast.GOZ, chapter.CAUGHT_GOZ, 'caught')
    p.free()
    leave(p, (4, 200), chapter.SHORE, around=p.find(cast.GOZ)[0])
    survive(p, 'the shore')
    leave(p, (300, 60), chapter.ORCHARD)
    rematch(p)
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
    lunch(p)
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
    print('Review local/otherworld-*.png')
    return p


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('rom', nargs='?', default=root / 'build/start.gba')
    parser.add_argument('--core', default=CORE)
    args = parser.parse_args()
    raw = Path(args.rom).read_bytes()
    print(args.rom, sha256(raw).hexdigest())
    play(args.core, raw)
