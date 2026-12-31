"""Load saves made with an earlier build in build/start.gba, and see whether Goku can go on.

The scripted player of the other checks keeps a save from every pad it uses, in a folder of
local/saves that has the first eight digits of the build's hash as its name. Copy that folder to
local/old-saves when a build goes out to players, and run this on later ones.
"""

import journal
from check_start import CLOCK, SLOT_1
from emulator import SAVE, SAVE_SIZE, check, read_build
from player import HEALTH, Player, story_step
from rom import root

# What may change before this looks: whether a scene holds Goku, his health, his energy, the clock.
HEALTH_AT, ENERGY_AT = HEALTH - SAVE, HEALTH - SAVE + 8
MOVING = 1, HEALTH_AT, HEALTH_AT + 1, ENERGY_AT, ENERGY_AT + 1, *CLOCK


def saved_block(battery):
    """What slot 1 holds. The battery keeps 8-byte units reversed."""
    plain = b''.join(battery[i:i+8][::-1] for i in range(0, len(battery), 8))
    return plain[SLOT_1:SLOT_1+SAVE_SIZE]


def open_save(core, raw, name, battery):
    p = Player(core, raw, battery)
    saved, loaded = saved_block(battery), p.e.read(SAVE, SAVE_SIZE)
    changed = [hex(i) for i in range(SAVE_SIZE) if saved[i] != loaded[i] and i not in MOVING]
    check(f'{name} loads everything it saved', not changed, changed)
    p.free()  # A scene may begin where he saved.
    for _ in range(4):
        if p.can_walk():
            break
        p.e.run(20)  # An enemy just hit him.
    check('Goku can walk on', p.can_walk(), (p.here(), p.e.position()))
    steps, now = [goal for goal, _ in journal.STORY_GOALS], story_step(p)
    todo, done = p.goals()
    ahead = [goal for goal in todo if goal in steps]  # Side quests go on after the story.
    check('the journal knows how far he is', ahead[:1] == steps[now:now+1]
          and done[:now] == steps[:now], todo)


if __name__ == '__main__':
    core, raw = read_build()
    saves = sorted((root/'local/old-saves').rglob('*.sav'))
    check('there are old saves', saves)
    for path in saves:
        open_save(core, raw, f'{path.parent.name}/{path.stem}', path.read_bytes())
