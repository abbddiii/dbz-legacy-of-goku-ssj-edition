"""Play build/start.gba from New Game to the end of the story with a scripted player.

It plays the earlier chapters first. Captures go to local/frieza-*.png for visual review.
"""
import cast
import check_ship
import frieza as chapter
import ship
from check_otherworld import kaioken, leave, report
from check_ship import look_up
from check_story import MANY_TRIES
from emulator import B, GOKU, check, read_build
from frieza import SUPER_SAIYAN
from story import HOME, HOME_AGAIN, ISLAND

TRIES = 6  # Fights with each of the first three forms. At least half should be won.
LOOK, SUPER_LOOKS = GOKU + 0x14, (3, 4)


def is_super(p):
    return p.e.read(LOOK, 1)[0] in SUPER_LOOKS


def fight(p, n, done, tries=TRIES):
    p.free()
    p.e.capture(f'frieza-{n + 1}')
    p.win(cast.FRIEZA[n], f'Goku can beat form {n + 1} of Frieza', tries)
    print(f'After form {n + 1}:', report(p))
    p.press_until(lambda: p.flag(done), 'the end of the fight')
    p.e.run(200)  # The map loads again.


def leave_ship(p):
    leave(p, (240, 40), ship.THRONE)
    look_up(p, (116, 124), lambda: p.here() == ship.CRATER, 'flying out of the window')
    p.go(*ship.CRATER_PAD, frames=9000, reach=110)
    p.free()
    p.use_pad(*ship.CRATER_PAD)
    p.spend_points()
    look_up(p, (424, 330), lambda: p.here() == chapter.PLAINS, 'the flight to Frieza')


def play(core, raw):
    p = check_ship.play(core, raw)
    leave_ship(p)
    p.press_until(lambda: p.flag(chapter.FACED), 'meeting Frieza')
    p.e.run(200)
    for n, beaten in enumerate(chapter.BEATEN):
        fight(p, n, beaten)
    p.press_until(lambda: p.here() == chapter.DYING_PLAINS, 'losing Krillin')
    p.e.run(200)
    p.free()
    check('Goku is a Super Saiyan', is_super(p))
    fight(p, 3, chapter.FRIEZA_BEATEN, MANY_TRIES)
    p.press_until(lambda: p.flag(HOME_AGAIN), 'the end of Namek')
    p.press_until(lambda: p.flag(chapter.ENDED), 'the end of the story')
    p.free()
    p.e.capture('frieza-home')
    check('Goku is back on Earth, and himself again', p.here() == ISLAND and not is_super(p))
    kaioken(p)
    p.choose(SUPER_SAIYAN)
    p.e.run(240, B)
    p.e.capture('frieza-super')
    check('Goku can turn into a Super Saiyan', is_super(p))
    goals = p.goals()
    check('the journal has nothing left to do', not goals[0], goals)
    p.talk(cast.YOUNG_GOHAN, lambda: p.here() == HOME)
    print('At the end:', report(p))
    print('Review local/frieza-*.png')
    return p


if __name__ == '__main__':
    play(*read_build())
