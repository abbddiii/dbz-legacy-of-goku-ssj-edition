"""Play build/start.gba from an erased save in headless mGBA and check the opening state.

Pass a libretro mGBA core to override the default. Captures go to local/start-*.png for
visual review.
"""
import struct
import zlib

import cast
import journal
from emulator import (A, B, DOWN, GOKU, L, LEFT, RIGHT, SAVE, SAVE_SIZE, SELECT, START, STARS, UP,
                      check, open_slot, read_build)
from opening import DOORSTEP
from player import TRIES, Player
from script import SENZU_BEAN

ISLAND, HOUSE = '0501', '0502'
# Among the save's story flags and visited marks, the first lines' bit and the island's.
MARKS = {0x76: 32, 0xB6: 4}
FLIGHT_PAD = (136, 140)
PAD = (533, 450)  # The island's save pad.
CLOCK = range(0x4D0, 0x4D4)  # Save bytes that keep changing during play.
SLOT_1 = 0x10  # Battery offset. Its checksum follows the save.


def holds_goku(p, who):
    """Talk to someone once. True if that holds Goku still, False if they walked off."""
    while not p.close_in(*p.find(who)[0]):
        pass
    p.e.tap(A, 70)
    held = p.e.position()
    for key in (LEFT, RIGHT, UP, DOWN):
        p.e.run(12, key)
    return p.e.position() == held


def play(core, raw, slot):
    e = open_slot(core, raw, slot)
    check(f'slot {slot} begins on erased battery memory', set(e.battery()) == {0xFF})
    check('the story begins under the stars and goes on to the island',
          e.maps == ['0000', STARS, ISLAND], e.maps)
    save = e.read(SAVE, SAVE_SIZE)
    marks = {i: save[i] for i in range(0x50, 0xE4) if save[i]}
    check('only the first lines and the island are marked', marks == MARKS, marks)
    check('inventory is empty', not any(save[0xE4:0xE8]))
    goku = e.read(GOKU, 0x18)
    check('Goku is active in his living form', goku[0] & 1 and goku[0x14] == 0)
    check('Energy Blast is the only skill', goku[12:14] == bytes([1, 7]),
          goku[12:18].hex(' '))
    hp, max_hp, energy, max_energy = struct.unpack('<4h', e.read(GOKU + 0x16, 8))
    stats = e.read(GOKU + 0x28, 4)
    check('stats are the level 1 set', (hp, max_hp, energy, max_energy, *stats)
          == (100, 100, 40, 40, 5, 7, 6, 50), [hp, energy, *stats])
    check('experience is 0', e.read(GOKU + 0x24, 4) == bytes(4))
    e.capture(f'start-slot{slot}')
    return e


def save_and_reload(core, raw, e, slot):
    """Save on the island's pad, then load the battery memory in a fresh emulator."""
    # Change values a new game would not have, so a restart cannot pass for a load.
    e.write(GOKU + 0x16, struct.pack('<h', 57))
    e.write(GOKU + 0x24, struct.pack('<I', 60))
    e.write(SAVE + 2 + SENZU_BEAN, b'\2')
    e.walk(e.position()[0], PAD[1] - 50)
    e.walk(*PAD)
    e.tap(A, 30)
    if slot == 2:
        e.tap(DOWN, 25)
        e.tap(A, 30)
    e.run(240)
    e.capture(f'start-saved{slot}')
    e.tap(A)
    saved, place = e.read(SAVE, SAVE_SIZE), e.position()
    battery = e.battery()
    check(f'slot {slot} writes the battery', set(battery) != {0xFF})
    hp, max_hp = struct.unpack_from('<2h', saved, GOKU - SAVE + 0x16)
    check('the save pad restores health', hp == max_hp > 57, hp)
    e.run(40, UP)
    check('Goku walks after saving', e.position() != place)

    again = open_slot(core, raw, slot, battery)
    loaded = again.read(SAVE, SAVE_SIZE)
    again.capture(f'start-loaded{slot}')
    changed = [hex(i) for i in range(SAVE_SIZE) if saved[i] != loaded[i] and i not in CLOCK]
    check(f'slot {slot} loads everything it saved', not changed, changed)
    check('Goku returns to the save pad', again.here() == ISLAND and again.position() == place,
          [again.here(), again.position(), place])
    before = again.position()
    again.run(40, UP)
    check('Goku walks after loading', again.position() != before)

    return battery


def as_retail(battery):
    """Give slot 1 the checksum Buu's Fury would. The battery holds 8-byte units reversed."""
    plain = bytearray(b''.join(battery[i:i+8][::-1] for i in range(0, len(battery), 8)))
    save = plain[SLOT_1:SLOT_1+SAVE_SIZE]
    stored, = struct.unpack_from('<I', plain, SLOT_1 + SAVE_SIZE)
    check('saves carry the checksum of this build', stored == zlib.adler32(save, 2))
    struct.pack_into('<I', plain, SLOT_1 + SAVE_SIZE, zlib.adler32(save))
    return b''.join(plain[i:i+8][::-1] for i in range(0, len(plain), 8))


def spend_points(e, points, strength, power):
    """Add to STR and POW on the status screen, and return the stats and points left."""
    e.write(GOKU + 0x2C, bytes([points]))
    e.tap(START)
    e.tap(A, 20)
    for _ in range(strength):
        e.tap(RIGHT, 5)
    e.tap(DOWN, 20)
    for _ in range(power):
        e.tap(RIGHT, 5)
    e.tap(A, 20)
    return list(e.read(GOKU + 0x28, 5))


if __name__ == '__main__':
    core, raw = read_build()
    save_and_reload(core, raw, play(core, raw, 2), 2)
    e = play(core, raw, 1)
    begin = e.state()

    before = e.position()
    e.run(60, DOWN)
    check('Goku walks', e.position() != before)

    e.restore(begin)
    e.tap(START)
    e.capture('start-status')

    # The status screen shows the level, so review these. 3200 is level 9 in Legacy II.
    for experience, level in ((49, 1), (50, 2), (3200, 9), (22965105, 50),
                              (27791775, 51)):
        e.restore(begin)
        e.write(GOKU + 0x24, struct.pack('<I', experience))
        e.tap(START)
        e.capture(f'start-level{level}')

    e.restore(begin)
    stats = spend_points(e, 6, 3, 1)
    check('stat points can be spent at level 1', stats == [8, 8, 6, 50, 2], stats)
    e.restore(begin)
    stats = spend_points(e, 40, 12, 12)
    check('stats stop at the level plus 10', stats == [11, 11, 6, 50, 30], stats)

    e.restore(begin)
    e.tap(START)
    e.tap(L)
    e.capture('start-journal')

    e.restore(begin)
    e.tap(SELECT)
    e.capture('start-map')

    e.restore(begin)
    e.place(*FLIGHT_PAD)
    e.tap(A, 200)
    check('the flight pad stays closed', e.here() == ISLAND, e.here())

    e.restore(begin)
    e.write(GOKU + 0x1A, struct.pack('<h', 2))
    e.run(1300)
    check('spent energy recovers', e.read(GOKU + 0x1A, 1)[0] > 2, e.read(GOKU + 0x1A, 1)[0])

    for turn in range(3):  # Try every selectable attack.
        e.restore(begin)
        for _ in range(turn):
            e.tap(L, 20)
        e.run(120, B)
        e.run(120)
        check(f'attack {turn} causes no transformation', e.read(GOKU + 0x14, 1) == b'\0')

    # A conversation holds Goku still.
    p = Player(core, raw)
    begin = p.e.state()
    goals = p.goals()
    check('the journal names the first goal', goals == [[journal.STORY_GOALS[0][0]], []], goals)
    for who, name in ((cast.BULMA, 'bulma'), (cast.KRILLIN, 'krillin'), (cast.GOHAN, 'gohan')):
        p.e.restore(begin)
        check(f'talking to {name} opens a conversation',
              any(holds_goku(p, who) for _ in range(TRIES)))
        p.e.run(60)
        p.e.capture(f'start-{name}')

    e = p.e
    e.restore(begin)
    e.maps = [e.here()]
    for key, wanted in ((UP, HOUSE), (DOWN, ISLAND)):
        for _ in range(240):
            e.run(1, key)
            if e.here() == wanted:
                break
        e.run(150)
        check(f'door leads to {wanted}', e.here() == wanted)
        e.capture(f'start-door-{wanted}')
    check('Goku is still living after the house', e.read(GOKU + 0x14, 1) == b'\0')
    e.restore(begin)
    battery = save_and_reload(core, raw, e, 1)
    e = open_slot(core, raw, 1, as_retail(battery))
    check("a Buu's Fury save opens as a new game", e.read(GOKU + 0x24, 4) == bytes(4)
          and e.position() == DOORSTEP, e.position())
    print('Review local/start-*.png')
