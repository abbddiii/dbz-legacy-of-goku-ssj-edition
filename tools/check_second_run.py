"""Play the whole of build/start.gba, start the story over and play its first chapter again.

Pass a libretro mGBA core to override the default. Captures go to local/second-*.png for
visual review.
"""
import atlas
import check_frieza
import check_story
import flags
from check_otherworld import leave
from emulator import A, DOWN, SAVE, UP, check, read_build
from player import EXPERIENCE, STATS

BAG, BAG_SIZE = SAVE + 2, 83


def kept(p):
    """What a second run must not touch: skills, experience, stats and the bag."""
    return p.skills(), p.e.word(EXPERIENCE), p.e.read(STATS, 5), p.e.read(BAG, BAG_SIZE)


def find_notebook(p):
    leave(p, (264, 210), atlas.LIVING_ROOM)
    p.press_until(lambda: p.flag(flags.HEARD_OF_HOMEWORK), "a word about Gohan's homework")
    p.e.run(120)
    p.e.run(40, UP)  # Away from the door.
    leave(p, (308, 180), atlas.HALL)
    p.e.run(90)
    leave(p, (100, 78), atlas.GOHANS_ROOM)
    p.e.run(90)
    p.go(164, 90)
    p.e.run(20, UP)


def answer(p, moves):
    """Read the notebook up to its question, and choose."""
    for _ in range(6):
        p.e.tap(A, 90)
    p.e.capture('second-question')
    for key in moves:
        p.e.tap(key, 20)
    p.e.tap(A, 400)


def start_over(p):
    before = kept(p)
    answer(p, ())
    p.free()
    check('Goku can leave it for later', p.flag(flags.STORY_OVER) and p.here() == atlas.GOHANS_ROOM)
    p.go(164, 90)
    p.e.run(20, UP)
    answer(p, (DOWN,))
    check('the story starts over at Kame House', p.here() == atlas.ISLAND, p.here())
    check('Goku keeps his level, skills and bag', kept(p) == before, p.skills())
    up = {name for n, name in flags.NAMES.items() if p.flag(n)}
    check('only what he learned stays in his memory', up <= {
        'SECOND_RUN', 'LEARNED_TO_FIGHT', 'LEARNED_TO_FLY', 'PROLOGUE'}, up)


def play(core, raw):
    p = check_frieza.play(core, raw)
    p.go_back(atlas.STREET)
    p.go_back(atlas.LOOKOUT)
    p.e.run(150)
    check_frieza.fly(p, atlas.HOME)
    p.e.run(150)
    find_notebook(p)
    start_over(p)
    before = p.e.word(EXPERIENCE)
    check_story.first_chapter(p)
    # The first time, everything up to Raditz brings about 600.
    gained = p.e.word(EXPERIENCE) - before
    check('the enemies were the stronger ones', gained > 2000, gained)
    print('Review local/second-*.png')
    return p


if __name__ == '__main__':
    play(*read_build())
