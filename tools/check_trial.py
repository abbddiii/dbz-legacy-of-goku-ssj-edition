"""Play build/trial.gba in headless mGBA and check the practice room's wall and both defeats.

Pass a libretro mGBA core to override the default. Captures go to local/trial-*.png.
"""
import argparse
import struct
from pathlib import Path

from emulator import A, CORE, GOKU, LEFT, PLAYER, RIGHT, START, Emulator, check, root

SNAKE_WAY, ROOM = '0101', '2001'
WALL = 288  # The room blocks the cells left of this. Snake Way itself does not.


def place(e, x, y):
    e.write(e.word(e.word(PLAYER) + 4) + 0x1A0, struct.pack('<2I', x << 8, y << 8))
    e.run(5)


def walk_until(e, key, wanted, limit=400):
    for _ in range(limit):
        e.run(1, key)
        if e.here() == wanted:
            e.run(60)
            return
    raise SystemExit(f'No way from {e.here()} to {wanted}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('rom', nargs='?', default=root / 'build/trial.gba')
    parser.add_argument('--core', default=CORE)
    args = parser.parse_args()
    e = Emulator(args.core, Path(args.rom).read_bytes())
    for frame in range(9200):  # Skip through the retail opening.
        e.run(1, *([START if frame < 960 else A] if frame >= 600 and frame % 60 < 5 else []))
    outside = e.state()
    walk_until(e, RIGHT, ROOM)
    inside = e.state()

    # The exit is in front of the wall, so approach the wall from behind.
    for state, name, blocked in ((outside, 'Snake Way', False), (inside, 'the room', True)):
        e.restore(state)
        place(e, 330, 176)
        e.run(60, LEFT)
        check(f'wall in {name}: {blocked}', (e.position()[0] == WALL) == blocked, e.position())

    e.restore(inside)
    e.write(GOKU + 0x28, bytes([250] * 3))  # Strength, power and endurance, then the totals.
    e.write(GOKU + 0x54, struct.pack('<4H', 250, 250, 250, 250))
    before = e.word(GOKU + 0x24)
    for _ in range(100):
        e.run(8, RIGHT if e.position()[0] < 225 else LEFT)
        e.tap(A, 10)
        if e.word(GOKU + 0x24) != before:
            break
    e.run(60)
    check('beating the enemy gives experience', e.word(GOKU + 0x24) > before)
    e.capture('trial-won')
    for _ in range(5):
        e.tap(A)
    walk_until(e, RIGHT, SNAKE_WAY)
    walk_until(e, RIGHT, ROOM)
    check('the room can be entered again', True)
    e.capture('trial-again')

    e.restore(inside)
    e.write(GOKU + 0x16, struct.pack('<h', 1))
    while e.position()[0] < 215 and e.read(GOKU + 0x16, 2) != bytes(2):
        e.run(1, RIGHT)
    e.run(600)
    check('losing takes Goku out of the room', e.here() != ROOM, e.here())
    e.capture('trial-lost')
    print('Review local/trial-*.png')
