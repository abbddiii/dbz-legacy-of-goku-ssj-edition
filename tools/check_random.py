"""Let a player who presses anything loose in build/start.gba, and see whether the game survives.

He starts from the saves in local/saves and local/old-saves, wanders through exits, fights, talks,
opens the menus and saves. Now and then this checks that the game still runs, that Goku can walk,
and that whatever he saved loads. Each run is different. It prints the seed of a failure, and
SEED=n repeats it. MINUTES says how long to play, 2 unless told otherwise.
"""
import os
import random
import struct
import time

import places
from emulator import A, B, DOWN, L, LEFT, MAP, R, RIGHT, SELECT, START, UP, check, read_build
from player import HEALTH, LOADED, WORK_RAM, WORK_RAM_SIZE, Player
from rom import root

WAYS, BUTTONS = (UP, DOWN, LEFT, RIGHT), (*[A]*6, *[B]*3, L, R, START, SELECT)


def wander(p, dice):
    """Head for an exit, play with the menus, or press something."""
    e, what = p.e, dice.random()
    if what < .06:
        here = places.Place(p.image, None, struct.unpack('<2B', e.read(MAP, 2)))
        ways = [struct.unpack_from('<4H', p.image.data, at + 8) for at in here.exits()]
        if ways:
            left, top, right, bottom = dice.choice(ways)
            try:
                p.go((left + right)//2, (top + bottom)//2, frames=900)
            except SystemExit:  # No way there from here, or somebody stopped him.
                pass
    elif what < .12:
        e.tap(START, dice.randint(5, 60))
        for _ in range(dice.randint(2, 14)):
            e.run(dice.randint(2, 6), dice.choice((*WAYS, A, A, A, B, L, R, START, SELECT)))
            e.run(dice.choice((1, 5, 20, 40)))
    elif what < .2:  # Two quick taps of R let Goku fly on some maps.
        for _ in range(2):
            e.run(4, R)
            e.run(7)
        e.run(dice.randint(5, 90), dice.choice(WAYS))
    else:
        keys = dice.sample(WAYS, dice.random() < .85) + dice.sample(BUTTONS, dice.random() < .45)
        e.run(dice.choice((4, 10, 30, 60, 90)), *keys)
        e.run(dice.choice((1, 3, 12)))


def problem(p):
    """What is wrong with the game, if anything."""
    e = p.e
    if e.word(LOADED) > places.LOADED_LIMIT:
        return f'{e.word(LOADED)} regions and exits'
    before = e.read(WORK_RAM, WORK_RAM_SIZE)
    for _ in range(10):  # Nothing moves for two seconds while the game saves.
        e.run(20)
        e.tap(A, 20)
        if e.read(WORK_RAM, WORK_RAM_SIZE) != before:
            break
    else:
        return 'frozen'
    for _ in range(3):
        for _ in range(5):  # Leave the menus.
            e.tap(B, 14)
        if p.flying():  # Over a closed shore he can only land.
            p.land()
            e.run(200)
        try:
            p.free()
            return None
        except SystemExit as reason:
            found = str(reason)
        e.run(200)  # He may have fallen or left the game, so start again.
        for key in START, A, A:
            e.tap(key, 200)
    return found


def play(core, raw, battery, dice, rounds):
    p, saved = Player(core, raw, battery), []
    for n in range(1, rounds + 1):
        if dice.random() < .9:  # A dead man finds nothing.
            p.e.write(HEALTH, p.e.read(HEALTH + 2, 2))
        wander(p, dice)
        if p.e.battery() != battery:
            battery = p.e.battery()
            saved.append(battery)
        if n % 60 == 0 and (found := problem(p)):
            p.e.capture('random-problem')
            return f'{found} on {p.here()}', saved
    return None, saved


if __name__ == '__main__':
    core, raw = read_build()
    end = time.time() + 60*float(os.environ.get('MINUTES', 2))
    seed = int(os.environ.get('SEED', time.time()))
    saves = [path for folder in ('saves', 'old-saves')
             for path in sorted((root/'local'/folder).rglob('*.sav'))]
    games = 0
    while games == 0 or time.time() < end:
        dice = random.Random(seed + games)
        start = dice.choice([None, *saves])
        where = f'seed {seed + games}, from {start.relative_to(root) if start else "a new game"}'
        found, saved = play(core, raw, start and start.read_bytes(), dice, 300)
        check('the game goes on', not found, f'{where}: {found}' if found else where)
        for battery in saved[-2:]:
            found = problem(Player(core, raw, battery))
            check('what he saved loads', not found, f'{where}: {found}' if found else '')
        games += 1
