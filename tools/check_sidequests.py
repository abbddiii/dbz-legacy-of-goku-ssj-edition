"""Play the side quests of build/start.gba with a scripted player.

It does every quest up to Raditz and then fights him with the stat points they gave. The quests of
the Other World are in tools/check_otherworld.py.
Pass a libretro mGBA core to override the default. Captures go to local/sidequests-*.png for
visual review.
"""
import math

import cast
import sidequests as quests
import story
import village
from check_otherworld import survive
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


def visit_village(p):
    """Go up from the third clearing, do every quest of the forest village and come back."""
    def go(place, *spot):
        p.go(*spot)
        p.e.run(150)
        check(f'the way leads to {place}', p.here() == place, p.here())

    def fly(who, spot, name):
        """Say yes to someone, and expect the cloud to set Goku down at a spot."""
        x, y = p.nearest(who)
        p.go(x, y + 28, around=(x, y))
        p.talk(who, lambda: math.dist(p.e.position(), spot) < 40)
        p.e.run(200)
        p.e.capture(f'sidequests-{name}')

    go(village.VILLAGE, 264, 8)
    p.avoid_doors = True
    p.e.capture('sidequests-village')
    fly(cast.LOST_BOY, village.ISLET, 'islet')
    p.press_until(lambda: p.flag(village.FOUND_BOAT), 'finding the boat')
    p.e.run(200)
    p.free()
    points = meet(p, cast.LOST_BOY, village.RETURNED_BOAT, 'boat')
    check('the boat brings a stat point', points == 1, points)
    go(village.BOYS_HOUSE, 268, 660)
    p.e.capture('sidequests-boys-house')
    go(village.VILLAGE, 156, 152)
    go(village.SUES_HOUSE, 980, 684)
    p.e.write(HEALTH, bytes([20, 0]))
    p.talk(cast.MOTHER, lambda: p.e.read(HEALTH, 2) == p.e.read(HEALTH + 2, 2))
    p.free()
    check('cake fills his health', p.health() > 20, p.health())
    go(village.VILLAGE, 156, 152)

    p.go(800, 96, reach=110)
    survive(p, 'the wolves on the hill')
    before = p.e.read(POINTS, 1)[0]
    p.go(800, 96)
    p.e.capture('sidequests-sue')
    p.talk(cast.SUE, lambda: p.flag(village.FOUND_SUE))
    p.press_until(lambda: p.flag(village.SUE_HOME), 'the way home')
    p.e.run(200)
    p.free()
    points = p.e.read(POINTS, 1)[0] - before
    check('Sue gets home, and her father gives stat points', points == 2, points)
    fly(cast.CORY, village.HOLLOW, 'hollow')
    meet(p, cast.FLOWERS, village.PICKED_FLOWERS, 'flowers')
    points = meet(p, cast.CORY, village.GAVE_FLOWERS, 'cory')
    check('the flowers bring a stat point', points == 1, points)
    p.go_back(story.WOODS[2])
    p.e.run(150)
    check('the way back leads to the woods', p.here() == story.WOODS[2], p.here())
    p.avoid_doors = False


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
            visit_village(p)
            p.clear_map()  # The clearing fills up again while he is away.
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
