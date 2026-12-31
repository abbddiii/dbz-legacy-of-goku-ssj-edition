"""What the checks of the parts share where the player is somebody other than Goku.

They make him lose and win, and see that Goku gets everything back either way.
"""
from contextlib import contextmanager

import player
from emulator import SAVE, SAVE_SIZE, check
from party import BAG, BAG_SIZE, GOKU, RECORD_SIZE

MONEY, CLOCK = range(0x4F4, 0x4F8), range(0x4D0, 0x4D4)  # Enemies leave their money for Goku.
FLAGS = range(0x55, 0xC5)
SCOUTER_SORTED = range(0xE1, 0xE2)  # The switch may raise a bit here. See scanned.py.
FIRST_RECORD = 0x4F8
# In a record: how long until he can change his look again, that look and what is left of it, which
# ends with a part, and health and energy, which the end of a part fills.
PASSING = range(4, 8), range(0x14, 0x15), range(0x16, 0x20)
BY_CHARACTER = 'HEALTH', 'ENERGY', 'EXPERIENCE', 'STATS', 'POINTS', 'SKILLS', 'CHOSEN_SKILL'


@contextmanager
def playing(member):
    """Let the scripted player read this character's record instead of Goku's."""
    places = {name: getattr(player, name) for name in BY_CHARACTER}
    for name, at in places.items():
        setattr(player, name, at + RECORD_SIZE*(member.number - GOKU))
    try:
        yield
    finally:
        for name, at in places.items():
            setattr(player, name, at)


def is_playing(p, member):
    return (p.e.read(SAVE, 1)[0] == member.number and not any(p.e.read(BAG, BAG_SIZE))
            and p.skills() == list(member.skills))


def gokus(p):
    """What the save holds of Goku: his record, his bag and the rest that nobody may touch."""
    save = p.e.read(SAVE, SAVE_SIZE)
    others = range(FIRST_RECORD + RECORD_SIZE, SAVE_SIZE)
    own = [range(FIRST_RECORD + part.start, FIRST_RECORD + part.stop) for part in PASSING]
    changing = MONEY, CLOCK, FLAGS, SCOUTER_SORTED, others, *own
    return {at: save[at] for at in range(2, SAVE_SIZE) if not any(at in part for part in changing)}


def give_back(p, before, place, name):
    """Read to the end of the part and compare Goku with how he was."""
    p.press_until(lambda: p.here() == place, 'the way back to Goku')
    p.e.run(150)
    p.e.capture(f'{name}-goku')
    after = gokus(p)
    changed = [hex(at) for at in before if before[at] != after[at]]
    check('the player is Goku again, with all he had',
          p.e.read(SAVE, 1)[0] == GOKU and not changed, changed)


def lose(p, flag, name):
    """Fall to whoever is here, and see that the story goes on."""
    p.e.write(player.HEALTH, bytes((1, 0)))
    for _ in range(100):
        if p.flag(flag):
            break
        p.e.run(30)
    check(f'the story goes on after losing to {name}', p.flag(flag))
