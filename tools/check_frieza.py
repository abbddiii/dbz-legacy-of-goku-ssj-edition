"""Play build/start.gba from New Game to the end of the story with a scripted player.

It plays the earlier chapters first. Captures go to local/frieza-*.png for visual review.
"""
import cast
import check_ship
import flags
import frieza as chapter
import homecoming
import ship
from check_otherworld import kaioken, leave, report
from check_ship import look_up
from check_story import MANY_TRIES
from emulator import A, B, DOWN, GOKU, check, read_build
from frieza import SUPER_SAIYAN
from music import LAST_FIGHT, TYRANT
from namek import LAB
from otherworld import LOOKOUT
from sidequests import TOWN
from story import HOME, ISLAND
from village import VILLAGE

TRIES = 6  # Fights with each of the first three forms. At least half should be won.
CREDITS = 200  # Frames to look at them. Pressing A then ends them.
LOOK, SUPER_LOOKS = GOKU + 0x14, (3, 4)


def is_super(p):
    return p.e.read(LOOK, 1)[0] in SUPER_LOOKS


def fight(p, n, done, tries=TRIES):
    if n:
        full = p.health()
        p.press_until(lambda: p.flag(flags.FORMS_TALKED[n-1]), "Frieza's words")
        check(f'form {n + 1} waits until the talking is over', p.health() >= full, p.health())
        p.e.run(40)  # The map loads again. Standing around longer gives him the first blow.
    p.free()
    p.look_on(f'frieza-{n + 1}', LAST_FIGHT if n == 3 else TYRANT)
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


def come_home(p):
    p.press_until(lambda: p.flag(flags.MET_FRIENDS), 'meeting the friends')
    p.press_until(lambda: p.flag(flags.STORY_OVER), 'the end of the story')
    p.e.tap(A, 60)
    p.e.run(CREDITS)
    p.press_until(lambda: p.flag(flags.FREE), 'the time after the credits')
    p.free()
    p.e.capture('frieza-home')
    check('Goku is back on Earth, and himself again', p.here() == HOME and not is_super(p))


def fly(p, to):
    """Fly from the blue pad of this place to another."""
    here = p.here()
    left, top, right, bottom = homecoming.FLIGHTS[here][2]
    p.go((left + right)//2, (top + bottom)//2)
    p.e.tap(A, 240)
    others = [key for key in homecoming.FLIGHTS if key != here]
    for near in others[:-1]:  # Each question offers one place, and the last one two.
        if near != to:
            p.e.tap(DOWN, 20)
        p.e.tap(A, 240)
        if near == to:
            break
    p.free()
    check(f'Goku can fly from {here} to {to}', p.here() == to, p.here())


def visit_friends(p):
    fly(p, HOME)
    fly(p, LAB)
    p.e.capture('frieza-lab')
    p.talk(cast.BRIEF, lambda: p.here() == ISLAND)
    p.free()
    fly(p, VILLAGE)
    p.e.capture('frieza-village')
    fly(p, HOME)
    fly(p, LOOKOUT)
    p.e.capture('frieza-lookout')
    x, y = p.find(cast.POPO)[0]
    p.go(x, y + 28)
    p.talk(cast.POPO, lambda: p.here() == TOWN)
    p.free()


def play(core, raw):
    p = check_ship.play(core, raw)
    leave_ship(p)
    p.press_until(lambda: p.flag(flags.FACED_FRIEZA), 'meeting Frieza')
    p.e.run(200)
    for n, beaten in enumerate(flags.FORMS_BEATEN):
        fight(p, n, beaten)
    p.press_until(lambda: p.here() == chapter.DYING_PLAINS, 'losing Krillin')
    p.e.run(200)
    p.press_until(lambda: p.flag(flags.FORMS_TALKED[2]), "Frieza's last words")
    check('Goku is a Super Saiyan', is_super(p))
    fight(p, 3, flags.FRIEZA_BEATEN, MANY_TRIES)
    p.press_until(lambda: p.flag(flags.HOME_AGAIN), 'the end of Namek')
    come_home(p)
    fly(p, ISLAND)  # Nobody can fight at home.
    kaioken(p)
    p.choose(SUPER_SAIYAN)
    p.e.run(240, B)
    p.e.capture('frieza-super')
    check('Goku can turn into a Super Saiyan', is_super(p))
    goals = p.goals()
    check('the journal has nothing left to do', not goals[0], goals)
    visit_friends(p)
    print('At the end:', report(p))
    print('Review local/frieza-*.png')
    return p


if __name__ == '__main__':
    play(*read_build())
