"""Play the side quests of build/start.gba with a scripted player.

It does every quest up to Raditz and then fights him with the stat points they gave. The quests of
the Other World are in tools/check_otherworld.py.
Pass a libretro mGBA core to override the default. Captures go to local/sidequests-*.png for
visual review.
"""
import cast
import sidequests as quests
import story
from check_story import EXPERIENCE, HEALTH, POINTS, STATS, Player
from emulator import LEFT, UP, check, read_build
from script import DYNA_CAP


def meet(p, who, flag, name):
    """Go to someone, talk until a flag goes up, and return the stat points that brought."""
    before = p.e.read(POINTS, 1)[0]
    x, y = p.nearest(who)
    p.go(x, y + 28, around=(x, y))
    p.e.run(20, UP)
    p.e.capture(f'sidequests-{name}')
    p.talk(who, lambda: p.flag(flag))
    p.e.run(200)
    p.free()
    return p.e.read(POINTS, 1)[0] - before


def play(core, raw):
    p = Player(core, raw)
    e = p.e

    def go(place, *spot):
        p.go(*spot)
        e.run(150)
        check(f'the way leads to {place}', p.here() == place, p.here())

    for n in (0, 1):
        meet(p, cast.MAGAZINE, quests.MAGAZINES[n], f'magazine {n + 1}')
    check('found magazines are gone', not p.find(cast.MAGAZINE))
    go((5, 2), 396, 310)
    go(quests.UPSTAIRS, 200, 84)
    meet(p, cast.MAGAZINE, quests.MAGAZINES[2], 'magazine 3')
    go((5, 2), 160, 84)
    go(story.ISLAND, 184, 284)
    points = meet(p, cast.ROSHI, quests.RETURNED_MAGAZINES, 'roshi')
    check('Roshi gives stat points', points == 2, points)

    for who, flag in ((cast.BULMA, story.MET_BULMA), (cast.GOHAN, story.MET_GOHAN),
                      (cast.KRILLIN, story.RADITZ_LANDED)):
        p.talk(who, lambda: p.flag(flag))
        p.free()
    p.press_until(lambda: p.flag(story.TRUCE), 'the truce')
    p.free()
    p.talk(cast.PICCOLO, lambda: p.here() == story.HOME)
    e.run(150)
    go(story.WOODS[0], 248, 460)
    p.spend_points()

    ways = (460, 220), (204, 8), (300, 56), (176, 148), (220, 120), (220, 376)
    for n, place in enumerate(story.WOODS):
        check(f'Goku survives clearing {n + 1}', p.clear_map(),
              f'health {p.health()}, experience {e.word(EXPERIENCE)}')
        if p.here() != place:  # A blow pushed him through an exit.
            p.go_back(place)
        if n == 0:
            check('Tien gives a stat point', meet(p, cast.TIEN, quests.MET_TIEN, 'tien') == 1)
            meet(p, cast.CAPSULE, quests.CAPSULES[0], 'capsule')
            check('Goku carries a capsule', p.holds(DYNA_CAP) == 1)
            check('nobody comes back when he takes it', not p.targets(), p.targets())
        if n == 2:
            meet(p, cast.NEKO, quests.FOUND_NEKO, 'neko')
            check('Neko comes along', not p.find(cast.NEKO) and not p.targets())
        if n == 4:
            points = meet(p, cast.WISE_MAN, quests.RETURNED_NEKO, 'wise man')
            check('the wise man gives stat points', points == 2, points)
            e.write(HEALTH, bytes([20, 0]))  # As weak as a player may get here.
            p.talk(cast.HERB, lambda: p.flag(quests.ATE_HERB))
            e.run(200)
            check('the herb fills his health', e.read(HEALTH, 2) == e.read(HEALTH + 2, 2))
        if n == 5:
            points = meet(p, cast.YAMCHA, quests.MET_YAMCHA, 'yamcha')
            check('Yamcha gives a stat point', points == 1, points)
        p.spend_points()
        go((*story.WOODS, story.CRATER)[n + 1], *ways[n])
    p.press_until(lambda: p.flag(story.FOUND_RADITZ), 'meeting Raditz')
    print('Goku meets Raditz with health', p.health(), 'stats', list(e.read(STATS, 3)))
    p.win(cast.RADITZ, 'Goku can beat Raditz with every side quest done')
    print('Review local/sidequests-*.png')


if __name__ == '__main__':
    play(*read_build())
