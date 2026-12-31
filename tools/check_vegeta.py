"""Play the part of the Ginyu Squad's chapter where the player is Vegeta.

tools/check_ginyu.py calls this on the way through the story. It also makes Vegeta lose, and sees
that Goku gets everything back either way. Captures go to local/vegeta-*.png for visual review.
"""
import sys
from contextlib import contextmanager

import cast
import flags
import vegeta as chapter
from atlas import VALLEY
from emulator import B, L, LEFT, SAVE, SAVE_SIZE, check
from music import TOURNAMENT
from player import Player

TRIES = 6
MONEY, CLOCK = range(0x4F4, 0x4F8), range(0x4D0, 0x4D4)  # Vegeta's enemies leave money for Goku.
FLAGS = range(0x55, 0xC5)
FIRST_RECORD, RECORD = 0x4F8, chapter.RECORD_SIZE
HEALTH = range(0x16, 0x1E)  # In a record. The end of the scene fills everyone's.
BY_CHARACTER = 'HEALTH', 'ENERGY', 'EXPERIENCE', 'STATS', 'POINTS', 'SKILLS', 'CHOSEN_SKILL'


@contextmanager
def as_vegeta():
    """Let the scripted player read Vegeta's record instead of Goku's."""
    module = sys.modules[Player.__module__]
    places = {name: getattr(module, name) for name in BY_CHARACTER}
    for name, at in places.items():
        setattr(module, name, at + RECORD*(chapter.VEGETA - chapter.GOKU))
    try:
        yield module
    finally:
        for name, at in places.items():
            setattr(module, name, at)


def gokus(save):
    """What a save holds of Goku: his record, his bag and the rest that Vegeta must not touch."""
    others = range(FIRST_RECORD + RECORD, SAVE_SIZE)
    filled = range(FIRST_RECORD + HEALTH.start, FIRST_RECORD + HEALTH.stop)
    return {at: save[at] for at in range(2, SAVE_SIZE)
            if not any(at in part for part in (MONEY, CLOCK, FLAGS, others, filled))}


def give_back(p, before, name):
    """Read to the end of the scene and compare Goku with how he was."""
    p.press_until(lambda: p.here() == VALLEY, 'the way back to Goku')
    p.e.run(150)
    p.e.capture(f'vegeta-{name}-goku')
    after = gokus(p.e.read(SAVE, SAVE_SIZE))
    changed = [hex(at) for at in before if before[at] != after[at]]
    check('the player is Goku again, with all he had',
          p.e.read(SAVE, 1)[0] == chapter.GOKU and not changed, changed)


def lose(p, module, name):
    """Fall to whoever is here, and see that the story goes on."""
    p.e.write(module.HEALTH, bytes((1, 0)))
    for _ in range(100):
        if p.flag(flags.VEGETA_LOST):
            break
        p.e.run(30)
    check(f'the story goes on when Vegeta loses to {name}', p.flag(flags.VEGETA_LOST))


def play(p, before):
    """Play as Vegeta from the first line on. `before` is the save block from before that."""
    before = gokus(before)
    p.press_until(lambda: p.flag(flags.SOLDIERS_CAME), 'the soldiers come')
    p.e.run(150)
    with as_vegeta() as module:
        check('the player is Vegeta, and his bag is empty',
              p.e.read(SAVE, 1)[0] == chapter.VEGETA
              and not any(p.e.read(chapter.BAG, chapter.BAG_SIZE)))
        soldiers = p.e.state()
        p.e.tap(L, 30)
        p.e.run(4, LEFT)
        energy = p.e.word(module.ENERGY)
        p.e.run(50, B)
        p.e.capture('vegeta-gallick-gun')
        check('he fires the Gallick Gun', p.e.word(module.ENERGY) != energy)
        p.e.restore(soldiers)
        lose(p, module, 'the soldiers')
    give_back(p, before, 'lost')

    p.e.restore(soldiers)
    with as_vegeta() as module:
        p.repeat('Vegeta can beat the soldiers', TRIES, lambda n: p.clear_map(9000))
        p.press_until(lambda: p.flag(flags.RECOOME_CAME), 'Recoome comes')
        p.look_on('vegeta-recoome', TOURNAMENT)
        recoome = p.e.state()
        lose(p, module, 'Recoome')
        p.e.restore(recoome)
        p.win(cast.RECOOME, 'Vegeta can beat Recoome', TRIES)
        print('Vegeta has', p.health(), 'health left')
        p.press_until(lambda: p.reading(), 'Recoome gets up')
    give_back(p, before, 'won')
