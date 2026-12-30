"""Play the side quests of build/start.gba with a scripted player.

Goku's stats and health are raised for the woods, because tools/check_story.py covers the fights.
Pass a libretro mGBA core to override the default. Captures go to local/sidequests-*.png for
visual review.
"""
from struct import pack

import cast
import sidequests as quests
import story
from check_story import HEALTH, POINTS, STATS, Player
from emulator import LEFT, UP, check, read_build


def nearest(p, who):
    x, y = p.e.position()
    return min(p.find(who), key=lambda spot: abs(spot[0] - x) + abs(spot[1] - y))


def meet(p, who, flag, name):
    """Go to someone, talk until a flag goes up, and return the stat points that brought."""
    before = p.e.read(POINTS, 1)[0]
    x, y = nearest(p, who)
    p.go(x, y + 28, around=(x, y))
    p.e.run(20, UP)
    p.e.capture(f'sidequests-{name}')
    p.press_until(lambda: p.flag(flag), name)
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
    e.write(STATS, bytes([60, 60, 60]))
    e.write(HEALTH, pack('<2H', 999, 999))

    ways = (460, 220), (204, 8), (300, 56), (176, 148), (220, 120)
    for n, place in enumerate(story.WOODS):
        p.clear_map()
        if n == 0:
            check('Tien gives a stat point', meet(p, cast.TIEN, quests.MET_TIEN, 'tien') == 1)
        if n == 2:
            meet(p, cast.NEKO, quests.FOUND_NEKO, 'neko')
            check('Neko comes along', not p.find(cast.NEKO))
            p.clear_map()
        if n == 4:
            points = meet(p, cast.WISE_MAN, quests.RETURNED_NEKO, 'wise man')
            check('the wise man gives stat points', points == 2, points)
        if n == 5:
            points = meet(p, cast.YAMCHA, quests.MET_YAMCHA, 'yamcha')
            check('Yamcha gives a stat point', points == 1, points)
        else:
            go(story.WOODS[n + 1], *ways[n])
    print('Review local/sidequests-*.png')


if __name__ == '__main__':
    play(*read_build())
