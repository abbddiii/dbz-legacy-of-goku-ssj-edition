"""Play build/start.gba from New Game to the end of the Ginyu Squad with a scripted player.

It plays the earlier chapters first, so Goku has the health, stats and experience he earned.
Captures go to local/ginyu-*.png for visual review.
"""
import cast
import check_namek
import ginyu as chapter
from check_otherworld import leave, report
from emulator import LEFT, check, read_build
from saiyans import DUEL
from ship import ISLANDS

TRIES = 6  # Fights with each of the squad. At least half should be won.


def challenge(p, who, spot, called, name):
    """Heal, talk to someone and fight him, starting at different moments."""
    p.use_pad(*chapter.PAD)
    p.go(*spot)
    p.talk(who, lambda: p.flag(called))
    p.e.run(200)
    p.e.capture(f'ginyu-{name.lower()}')
    check('the fight has its own song', p.song() == DUEL, p.song())
    p.win(who, f'Goku can beat {name}', TRIES)
    p.e.run(200)
    p.free()
    check('he can walk on', p.can_walk())
    p.spend_points()
    print(f'After {name}:', report(p))


def fight_pair(p):
    p.use_pad(*chapter.PAD)
    p.go(624, 188)
    p.talk(cast.BURTER, lambda: p.flag(chapter.CALLED_PAIR))
    p.e.run(200)
    p.e.capture('ginyu-pair')
    start, won = p.e.state(), []
    for n in range(TRIES):
        p.e.restore(start)
        p.e.run(1 + 37*n)
        p.clear_map(9000)
        if p.flag(chapter.BURTER_BEATEN) and p.flag(chapter.JEICE_BEATEN) and p.health() > 0:
            won.append(p.e.state())
    check('Goku can beat Burter and Jeice', 2*len(won) >= TRIES, f'{len(won)} of {TRIES} fights')
    p.e.restore(won[-1])
    p.e.run(300)
    p.free()
    check('he can walk on', p.can_walk())
    check('both lie where they fell', p.find(cast.FALLEN_BURTER) and p.find(cast.FALLEN_JEICE))
    p.spend_points()
    p.e.capture('ginyu-pair-beaten')
    print('After Burter and Jeice:', report(p))


def play(core, raw):
    p = check_namek.play(core, raw)
    p.avoid_doors = True
    leave(p, (1384, 12), chapter.VALLEY)
    p.press_until(lambda: p.flag(chapter.ARRIVED), 'finding his friends')
    p.free()
    p.e.capture('ginyu-friends')
    p.go(224, 120)
    p.e.run(30, LEFT)
    p.e.run(120)
    p.free()
    p.e.run(120)
    check('Goku stays until his friends are safe', p.here() == chapter.VALLEY
          and p.e.position()[0] > 208, p.e.position())
    challenge(p, cast.RECOOME, (536, 288), chapter.CALLED_RECOOME, 'Recoome')
    fight_pair(p)
    challenge(p, cast.GINYU, (512, 444), chapter.CALLED_GINYU, 'Ginyu')
    p.press_until(lambda: p.flag(chapter.SQUAD_DONE), 'the talk after the fights')
    p.e.run(200)
    p.free()
    p.e.capture('ginyu-end')
    check('his friends went ahead', not p.find(cast.NAMEK_VEGETA))
    p.use_pad(*chapter.PAD)
    leave(p, (180, 120), ISLANDS)
    print('At the end:', report(p))
    print('Review local/ginyu-*.png')
    return p


if __name__ == '__main__':
    play(*read_build())
