"""Play build/start.gba from New Game to the end of the Ginyu Squad with a scripted player.

It plays the earlier chapters first, so Goku has the health, stats and experience he earned.
Captures go to local/ginyu-*.png for visual review.
"""
import atlas
import cast
import check_heights
import check_namek
import check_vegeta
import flags
import ginyu as chapter
from check_otherworld import aside, leave, report
from check_party import gokus
from emulator import LEFT, check, read_build
from music import CHAMPION, TOURNAMENT

TRIES = 6  # Fights with each of the squad. At least half should be won.


def challenge(p, who, spot, called, name, song):
    """Heal, talk to someone and fight him, starting at different moments."""
    p.use_pad(*chapter.PAD)
    p.go(*spot)
    p.talk(who, lambda: p.flag(called))
    p.look_on(f'ginyu-{name.lower()}', song)
    p.look_for_shots(who)
    p.win(who, f'Goku can beat {name}', TRIES)
    p.e.run(200)
    p.free()
    check('he can walk on', p.can_walk())
    p.spend_points()
    print(f'After {name}:', report(p))


def fight_pair(p):
    p.use_pad(*chapter.PAD)
    p.go(624, 188)
    p.talk(cast.BURTER, lambda: p.flag(flags.CALLED_PAIR))
    p.look_on('ginyu-pair', TOURNAMENT)
    p.look_for_shots(cast.BURTER)
    p.look_for_shots(cast.JEICE)

    def fight(n):
        return (p.clear_map(9000) and p.flag(flags.BURTER_BEATEN)
                and p.flag(flags.JEICE_BEATEN))

    p.repeat('Goku can beat Burter and Jeice', TRIES, fight)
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
    before = gokus(p)
    leave(p, (1384, 12), atlas.VALLEY)
    check_vegeta.play(p, before)
    p.press_until(lambda: p.flag(flags.SAW_SQUAD), 'finding his friends')
    p.free()
    check('he can not fly past the squad', not p.take_off())
    p.e.capture('ginyu-friends')
    p.go(224, 120)
    p.e.run(30, LEFT)
    p.e.run(120)
    p.free()
    p.e.run(120)
    check('Goku stays until his friends are safe', p.here() == atlas.VALLEY
          and p.e.position()[0] > 208, p.e.position())
    challenge(p, cast.RECOOME, (536, 288), flags.CALLED_RECOOME, 'Recoome', TOURNAMENT)
    fight_pair(p)
    challenge(p, cast.GINYU, (512, 444), flags.CALLED_GINYU, 'Ginyu', CHAMPION)
    p.press_until(lambda: p.flag(flags.SQUAD_DONE), 'the talk after the fights')
    p.e.run(200)
    p.free()
    p.e.capture('ginyu-end')
    check('his friends went ahead', not p.find(cast.NAMEK_VEGETA))
    p.use_pad(*chapter.PAD)
    aside(p, check_heights.on_pillar)
    check_namek.walk_past(p, (180, 120), atlas.ISLANDS, 'Goku leaves the valley')
    print('At the end:', report(p))
    print('Review local/ginyu-*.png')
    return p


if __name__ == '__main__':
    play(*read_build())
