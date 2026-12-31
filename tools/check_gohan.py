"""Play the part of Frieza's chapter where the player is Gohan.

tools/check_ship.py calls this on the way through the story. Captures go to local/gohan-*.png
for visual review.
"""
import cast
import flags
import gohan as chapter
import player
from atlas import CHAMBER
from check_party import give_back, is_playing, lose, playing
from emulator import B, DOWN, RIGHT, check
from music import TYRANT

TRIES = 6


def play(p, before):
    """Play as Gohan from the first line on. `before` is what Goku had before that."""
    p.press_until(lambda: p.flag(flags.GUARDS_CAME), 'the guards come')
    p.e.run(150)
    with playing(chapter.PLAYED):
        check('the player is Gohan, and his bag is empty', is_playing(p, chapter.PLAYED))
        guards = p.e.state()
        p.e.run(40, DOWN)  # Away from the guards, because a blow ends the throw.
        p.choose(chapter.MASENKO)
        energy = p.e.word(player.ENERGY)
        p.e.run(4, RIGHT)
        p.e.run(50, B)
        p.e.capture('gohan-masenko')
        check('he throws the Masenko', p.e.word(player.ENERGY) != energy)
        p.e.restore(guards)
        lose(p, flags.GOHAN_LOST, 'the guards')
    give_back(p, before, CHAMBER, 'gohan-lost')

    p.e.restore(guards)
    with playing(chapter.PLAYED):
        p.repeat('Gohan can beat the guards', TRIES, lambda n: p.clear_map(9000))
        p.press_until(lambda: p.flag(flags.FRIEZA_CAME), 'Frieza comes')
        p.look_on('gohan-frieza', TYRANT)
        frieza = p.e.state()
        lose(p, flags.GOHAN_LOST, 'Frieza')
        p.e.restore(frieza)
        p.win(cast.FRIEZA[0], 'Gohan can beat Frieza', TRIES)
        print('Gohan has', p.health(), 'health left')
        p.press_until(lambda: p.reading(), 'Frieza gets up')
    give_back(p, before, CHAMBER, 'gohan-won')
