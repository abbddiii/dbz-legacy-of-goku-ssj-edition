"""Play the side quests of build/start.gba with a scripted player.

It does every quest up to Raditz and then fights him with the stat points they gave. The quests of
the Other World are in tools/check_otherworld.py.
Pass a libretro mGBA core to override the default. Captures go to local/sidequests-*.png for
visual review.
"""
import math

import atlas
import cast
import fishing
import flags
import journal
import worldmap
from check_otherworld import aside, survive
from emulator import B, DOWN, LEFT, RIGHT, UP, check, read_build
from player import ENERGY, EXPERIENCE, HEALTH, POINTS, STATS, TRIES, Player
from script import DYNA_CAP, HERBS, SOLAR_FLARE
from truce import TALKING

MIXING, WHITE_OUT = 0x04000050, b'\xbf\0'  # How the screen brightens during a Solar Flare.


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


def pick_herb(p):
    """Take the herb behind Goku's house along. Roshi already gave him one."""
    x, y = p.find(cast.SMALL_HERB)[0]
    p.go(x, y + 22)
    p.talk(cast.SMALL_HERB, lambda: p.flag(flags.PICKED_HERBS[0]))
    p.e.run(100)
    p.free()
    check('Goku carries herbs', p.holds(HERBS) == 2 and not p.find(cast.SMALL_HERB),
          p.holds(HERBS))


def meet_crab(p):
    """Fight the crab on the shore behind the fence. Goku has met no other enemy yet."""
    p.go(440, 320)
    p.press_until(lambda: p.flag(flags.SAW_CRAB), 'a word about the crab')
    p.free()
    p.e.capture('sidequests-crab')
    p.win(cast.CRAB, 'Goku can beat the crab')


def eat_herb(p):
    """Eat one herb. The wise man just gave Goku two more, and enemies may have dropped some."""
    before, most = p.health(), int.from_bytes(p.e.read(HEALTH + 2, 2), 'little')
    held = p.holds(HERBS)
    p.use_item(HERBS)
    check('a herb gives a quarter of his health', p.health() == before + most//4, p.health())
    check('and is gone after that', p.holds(HERBS) == held - 1 >= 3, p.holds(HERBS))


def visit_village(p):
    """Go up from the third clearing, do every quest of the forest village and come back."""
    def go(place, *spot):
        p.go(*spot)
        arrive(place)

    def arrive(place):
        p.e.run(150)
        check(f'the way leads to {place}', p.here() == place, p.here())

    def back(place):
        p.go_back(place)
        arrive(place)

    go(atlas.VILLAGE, 264, 8)
    p.avoid_doors = True
    p.e.capture('sidequests-village')
    go(atlas.HUT, 156, 212)
    p.e.write(HEALTH, bytes([20, 0]))
    p.talk(cast.MOTHER, lambda: p.e.read(HEALTH, 2) == p.e.read(HEALTH + 2, 2))
    p.free()
    check('cake fills his health', p.health() > 20, p.health())
    back(atlas.VILLAGE)
    go(atlas.FOREST, 268, 8)
    go(atlas.FORK, 240, 8)
    go(atlas.POND, 40, 8)
    points = meet(p, cast.LOST_BOY, flags.RETURNED_BOAT, 'boat')
    check('the boat brings a stat point', points == 1, points)
    cross_river(p, go, back)
    blind_wolves(p)
    survive(p, 'the wolves on the cliffs')
    x, y = p.nearest(cast.SUE)
    p.go(x, y + 28, around=(x, y))
    p.e.capture('sidequests-sue')
    p.talk(cast.SUE, lambda: p.flag(flags.FOUND_SUE))
    p.free()
    for place in atlas.FORK, atlas.FOREST, atlas.VILLAGE:
        back(place)
    p.go(400, 704)
    p.press_until(lambda: p.e.position()[1] < 690, 'Sue wants to go home')
    p.free()
    check('she does not leave the village', p.here() == atlas.VILLAGE, p.here())
    before = p.e.read(POINTS, 1)[0]
    x, y = p.nearest(cast.SUES_FATHER)
    p.go(x, y + 28, around=(x, y))
    near = math.dist(p.nearest(cast.SUE), p.e.position())
    check('Sue follows Goku', near < 40, near)
    p.e.capture('sidequests-sue-follows')
    p.talk(cast.SUES_FATHER, lambda: p.flag(flags.SUE_HOME))
    arrive(atlas.VILLAGE)
    p.free()
    points = p.e.read(POINTS, 1)[0] - before
    check('Sue gets home, and her father gives stat points', points == 2, points)
    check('and stays there', p.nearest(cast.SUE) == (192, 248), p.find(cast.SUE))
    x, y = p.nearest(cast.CORY)
    p.go(x, y + 28, around=(x, y))
    p.talk(cast.CORY, lambda: p.here() == atlas.HOLLOW)
    p.e.run(200)
    meet(p, cast.FLOWERS, flags.PICKED_FLOWERS, 'flowers')
    arrive(atlas.VILLAGE)
    points = meet(p, cast.CORY, flags.GAVE_FLOWERS, 'cory')
    check('the flowers bring a stat point', points == 1, points)
    p.use_pad(477, 600)
    p.go(400, 704)
    arrive(atlas.WOODS[2])
    p.avoid_doors = False


def catch_fish(p):
    """Tell Chi-Chi about Raditz, and catch the fish in the lake for her."""
    e = p.e
    p.go(288, 280)
    p.talk(cast.CHICHI, lambda: p.flag(flags.LEFT_HOME))
    p.free()
    p.go(248, 436)
    p.press_until(lambda: p.flag(flags.LEARNED_TO_FLY), 'the lesson in flying')
    p.free()
    check('Goku takes off', p.take_off())
    for key, frames in (UP, 12), (RIGHT, (fishing.SPOT[0] - e.position()[0])//2):
        e.run(frames, key)
    e.run(60)
    e.capture('sidequests-fish')
    p.press_until(lambda: p.flag(flags.CAUGHT_FISH), 'the fish')
    p.free()
    check('Goku catches the fish from the air', p.flying() and not p.find(cast.BIG_FISH))
    e.run(48, LEFT)
    check('and lands again', p.land(), e.position())
    points = meet(p, cast.CHICHI, flags.ATE_FISH, 'chichi')
    check('the meal brings stat points', points == 2, points)


def visit_house(p, go):
    """Goku can look around at home, and eat."""
    go(atlas.LIVING_ROOM, 264, 210)
    go(atlas.KITCHEN, 156, 272)
    p.e.write(HEALTH, bytes([20, 0]))
    p.go(130, 170)
    p.e.run(20, UP)
    p.press_until(lambda: p.health() > 20, 'a meal at home')
    p.free()
    p.e.capture('sidequests-house')
    p.go_back(atlas.LIVING_ROOM)
    p.go_back(atlas.HOME)
    p.e.run(150)


def blind_wolves(p):
    """Use the new Solar Flare as a wolf comes, and see whether it stands still."""
    begin = p.e.state()
    p.choose(SOLAR_FLARE)
    while math.dist(p.nearest(cast.WOLF), p.e.position()) > 60:
        p.go(*p.nearest(cast.WOLF), reach=40)
    came, moment = p.nearest(cast.WOLF), p.e.state()
    p.e.run(80)
    check('a wolf comes for Goku', p.nearest(cast.WOLF) != came)
    for wait in 10, 20, 30, 40:  # A blow just before the flash, or a bite during it, stops it.
        p.e.restore(moment)
        p.e.run(wait)
        p.e.tap(B, 30)
        if p.e.read(MIXING, 2) == WHITE_OUT:
            break
    p.e.capture('sidequests-flare')
    before, health = p.targets(), p.health()
    p.e.run(80)
    check('the Solar Flare stops it', p.targets() == before and p.health() == health,
          (before, p.targets()))
    p.e.run(120)
    check('and wears off', p.targets() != before)
    p.e.restore(begin)


def cross_river(p, go, back):
    """Go around from the pond to the cliffs, and on the way help the old man over the river."""
    first, second, third = atlas.STONE_CLEARINGS
    stones = dict(zip(atlas.STONE_CLEARINGS, flags.FOUND_STONES))

    def find_stone():
        check('wolves prowl around the stone', cast.WOLF in p.enemies() and p.standing())
        meet(p, cast.STEPPING_STONE, stones[p.here()], f'stone {p.here()}')
        check('Goku finds a flat stone', p.flag(stones[p.here()]))

    def call_over(done):
        p.go(240, 264)
        p.e.run(20, UP)
        p.press_until(done, 'the old man')
        p.free()

    go(third, 132, 8)
    find_stone()
    go(atlas.RIVER, 250, 8)
    p.free()
    fly_over_river(p, go, back)
    return_egg(p, back)
    call_over(lambda: not p.can_walk())
    check('three stones are needed', not p.flag(flags.STONES_LAID))
    goal = 'Find three flat stones for the old man by the river'
    check('the journal remembers them', goal in p.goals()[0])
    back(second)
    stand_still(p)
    find_stone()
    back(first)
    find_stone()
    go(second, 60, 8)
    go(atlas.RIVER, 72, 8)
    before = p.e.read(POINTS, 1)[0]
    call_over(lambda: p.flag(flags.CROSSED))
    p.e.run(200)
    p.free()
    p.e.capture('sidequests-crossed')
    points = p.e.read(POINTS, 1)[0] - before
    check('the old man crosses and gives a stat point', points == 1, points)
    check('he teaches the Solar Flare', p.flag(flags.TAUGHT_FLARE) and SOLAR_FLARE in p.skills(),
          p.skills())
    back(second)
    back(first)
    back(atlas.CLIFFS)


def fly_over_river(p, go, back):
    """Fly to the far bank and back, for what lies there, and run out of energy once."""
    e = p.e

    def hop(key, frames, lands=True):
        p.take_off()
        e.run(frames, key)
        check('Goku lands' if lands else 'he stays in the air over water',
              p.land() == lands, e.position())

    check('Goku remembers that he can fly', p.flag(flags.LEARNED_TO_FLY))
    p.go(180, 250)
    start, before = e.position(), e.read(ENERGY, 2)
    hop(UP, 30, lands=False)
    check('flying takes energy', e.read(ENERGY, 2) < before)
    e.write(ENERGY, bytes(2))
    e.run(17, RIGHT)
    e.run(60)
    check('without energy he goes back', e.position() == start and not p.flying(),
          e.position())
    check('and has what he had before the flight', e.read(ENERGY, 2) >= before)
    e.write(ENERGY, bytes(2))  # He can still fly with none.
    hop(UP, 90)
    check('he is over the river', e.position()[1] < 100, e.position())
    e.capture('sidequests-far-bank')
    aside(p, meet_dinosaur)
    go(atlas.NESTING_BANK, 380, 150)
    p.go(205, 116)
    e.run(20, UP)
    points = e.read(POINTS, 1)[0]
    p.press_until(lambda: p.flag(flags.PUSHED_ROCK), 'the rock')
    p.free()
    points = e.read(POINTS, 1)[0] - points
    check('the old rock gives stat points', points == 2, points)
    hop(DOWN, 75)
    check('and he is back', e.position()[1] > 190, e.position())
    back(atlas.RIVER)


def meet_dinosaur(p):
    """Fight the dinosaur of the far bank, which Goku can also leave alone."""
    p.go(300, 110)
    p.e.capture('sidequests-dinosaur')
    p.win(cast.DINOSAUR, 'Goku can beat the dinosaur')


def stand_still(p):
    """Let the wolves by the stone bite Goku, then see that he is safe while somebody talks."""
    x, y = p.nearest(cast.STEPPING_STONE)
    p.go(x, y + 24)
    moment, lost = p.e.state(), {}
    for talking in 0, 1:
        p.e.restore(moment)
        p.e.write(TALKING, bytes([talking]))
        health = p.health()
        p.e.run(400)
        lost[talking] = health - p.health()
    check('blows miss Goku while people talk', lost[0] > 0 == lost[1], lost)
    p.e.restore(moment)


def return_egg(p, back):
    """Win the egg back from the thief east of the river."""
    back(atlas.NESTING_BANK)
    back(atlas.LAIR)
    p.free()
    p.win(cast.PTERODACTYL, 'Goku can beat the egg thief', 4)
    p.e.run(100)
    p.free()
    meet(p, cast.EGG, flags.FOUND_EGG, 'egg')
    p.go(152, 270)
    p.e.run(100, DOWN)
    p.free()
    p.e.run(100)
    check('Goku turns back where the forest goes deeper',
          p.here() == atlas.LAIR and p.e.position()[1] < 288, p.e.position())
    back(atlas.NESTING_BANK)
    points = meet(p, cast.PTERODACTYL, flags.EGG_HOME, 'mother')
    check('the mother gives stat points', points == 2, points)
    check('the egg is back in its nest', p.find(cast.EGG) and p.here() == atlas.NESTING_BANK)
    back(atlas.RIVER)


def play(core, raw):
    p = Player(core, raw)
    e = p.e

    def go(place, *spot):
        p.go(*spot)
        e.run(150)
        check(f'the way leads to {place}', p.here() == place, p.here())

    for n in (0, 1):
        meet(p, cast.MAGAZINE, flags.FOUND_MAGAZINES[n], f'magazine {n + 1}')
    check('found magazines are gone', not p.find(cast.MAGAZINE))
    go(atlas.DOWNSTAIRS, 396, 310)
    go(atlas.UPSTAIRS, 200, 84)
    meet(p, cast.MAGAZINE, flags.FOUND_MAGAZINES[2], 'magazine 3')
    go(atlas.DOWNSTAIRS, 160, 84)
    go(atlas.ISLAND, 184, 284)
    points = meet(p, cast.ROSHI, flags.RETURNED_MAGAZINES, 'roshi')
    check('Roshi gives stat points', points == 2, points)

    for who, flag in ((cast.BULMA, flags.MET_BULMA), (cast.GOHAN, flags.MET_GOHAN),
                      (cast.KRILLIN, flags.RADITZ_LANDED)):
        p.talk(who, lambda: p.flag(flag))
        p.free()
    p.press_until(lambda: p.flag(flags.TRUCE), 'the truce')
    p.free()
    p.talk(cast.PICCOLO, lambda: p.here() == atlas.HOME)
    e.run(150)
    pick_herb(p)
    aside(p, meet_crab)
    catch_fish(p)
    visit_house(p, go)
    go(atlas.WOODS[0], 248, 460)

    ways = (460, 220), (204, 8), (300, 56), (176, 148), (220, 120), (220, 376)
    p.press_until(lambda: p.flag(flags.LEARNED_TO_FIGHT), 'the lesson in fighting')
    p.free()
    p.spend_points()
    for n, place in enumerate(atlas.WOODS):
        begin = e.state()
        for attempt in range(TRIES):
            if attempt:
                p.start_over(begin, attempt)
            check(f'Goku survives clearing {n + 1}', p.clear_map(),
                  f'health {p.health()}, experience {e.word(EXPERIENCE)}')
            # A blow can push him through an exit, where he would miss the quests. A punch beside
            # Yamcha starts his talk.
            if p.here() == place and not p.flag(flags.MET_YAMCHA):
                break
        if n == 0:
            check('Tien gives a stat point', meet(p, cast.TIEN, flags.MET_TIEN, 'tien') == 1)
            meet(p, cast.CAPSULE, flags.FOUND_CAPSULES[0], 'capsule')
            check('Goku carries a capsule', p.holds(DYNA_CAP) == 1)
            check('nobody comes back when he takes it', not p.targets(), p.targets())
        if n == 2:
            meet(p, cast.NEKO, flags.FOUND_NEKO, 'neko')
            check('Neko comes along', not p.find(cast.NEKO) and not p.targets())
            visit_village(p)
            p.clear_map()  # The clearing fills up again while he is away.
        if n == 4:
            points = meet(p, cast.WISE_MAN, flags.RETURNED_NEKO, 'wise man')
            check('the wise man gives stat points', points == 2, points)
            e.write(HEALTH, bytes([20, 0]))  # As weak as a player may get here.
            eat_herb(p)
            p.talk(cast.HERB, lambda: p.flag(flags.ATE_WOODS_HERB))
            e.run(200)
            check('the herb fills his health', e.read(HEALTH, 2) == e.read(HEALTH + 2, 2))
        if n == 5:
            points = meet(p, cast.YAMCHA, flags.MET_YAMCHA, 'yamcha')
            check('Yamcha gives a stat point', points == 1, points)
            done = [goal for goal, _, flag, _ in journal.QUESTS if p.flag(flag)]
            check('the journal lists every finished quest',
                  len(done) == 8 and p.goals()[1][-8:] == done, done)
        p.spend_points()
        go((*atlas.WOODS, atlas.RADITZ_CRATER)[n + 1], *ways[n])
    p.press_until(lambda: p.flag(flags.FOUND_RADITZ), 'meeting Raditz')
    print('Goku meets Raditz with health', p.health(), 'stats', list(e.read(STATS, 3)))
    been = {mark.place for mark in worldmap.EARTH if p.flag(mark.visited)}
    check('the map of the Earth marks where he has been',
          been == {atlas.ISLAND, atlas.HOME, atlas.VILLAGE, atlas.RADITZ_CRATER}, been)
    p.win(cast.RADITZ, 'Goku can beat Raditz with every side quest done')
    print('Review local/sidequests-*.png')


if __name__ == '__main__':
    play(*read_build())
