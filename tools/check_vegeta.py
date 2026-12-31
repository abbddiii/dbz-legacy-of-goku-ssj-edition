"""Play the part of the Ginyu Squad's chapter where the player is Vegeta.

tools/check_ginyu.py calls this on the way through the story. Captures go to local/vegeta-*.png
for visual review.
"""
import cast
import flags
import player
import vegeta as chapter
from atlas import VALLEY
from check_party import give_back, is_playing, lose, playing
from emulator import B, L, LEFT, check
from music import TOURNAMENT
from player import MANY_TRIES

TRIES = 6


def play(p, before):
    """Play as Vegeta from the first line on. `before` is what Goku had before that."""
    p.press_until(lambda: p.flag(flags.SOLDIERS_CAME), 'the soldiers come')
    p.e.run(150)
    with playing(chapter.PLAYED):
        check('the player is Vegeta, and his bag is empty', is_playing(p, chapter.PLAYED))
        soldiers = p.e.state()
        p.e.tap(L, 30)
        p.e.run(4, LEFT)
        energy = p.e.word(player.ENERGY)
        p.e.run(50, B)
        p.e.capture('vegeta-gallick-gun')
        check('he fires the Gallick Gun', p.e.word(player.ENERGY) != energy)
        p.e.restore(soldiers)
        lose(p, flags.VEGETA_LOST, 'the soldiers')
    give_back(p, before, VALLEY, 'vegeta-lost')

    p.e.restore(soldiers)
    with playing(chapter.PLAYED):
        p.repeat('Vegeta can beat the soldiers', MANY_TRIES, lambda n: p.clear_map(9000))
        p.press_until(lambda: p.flag(flags.RECOOME_CAME), 'Recoome comes')
        p.look_on('vegeta-recoome', TOURNAMENT)
        recoome = p.e.state()
        lose(p, flags.VEGETA_LOST, 'Recoome')
        p.e.restore(recoome)
        p.win(cast.RECOOME, 'Vegeta can beat Recoome', TRIES)
        print('Vegeta has', p.health(), 'health left')
        p.press_until(lambda: p.reading(), 'Recoome gets up')
    give_back(p, before, VALLEY, 'vegeta-won')
