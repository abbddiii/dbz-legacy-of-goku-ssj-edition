"""Steps through the woods and the forest village with a scripted player.

tools/check_story.py and tools/check_sidequests.py share them. Captures go to local/forest-*.png
for visual review.
"""
import math

import atlas
import cast
import flags
from emulator import UP, check
from player import EXPERIENCE, POINTS
from script import SOLAR_FLARE
from wise_man import UNDER_SKULL

LEDGES, GLADE, LAST_CLEARING = atlas.WOODS[2], *atlas.WOODS[4:]
# Where each clearing leads on, and to what.
WAYS = dict(zip(atlas.WOODS, zip(
    ((460, 220), (204, 8), (300, 56), (176, 148), (220, 120), (220, 376)),
    (*atlas.WOODS[1:5], atlas.STUMP, atlas.RADITZ_CRATER))))
WAY_BACK = [*atlas.WOODS[2:5], atlas.STUMP, atlas.WISE_MANS_HOUSE]
SKULL, WISE_MANS_SIDE = (184, 32), (120, 120)
PAD = 477, 600  # In the village.


def arrive(p, place):
    p.e.run(150)
    check(f'the way leads to {place}', p.here() == place, p.here())


def go(p, place, *spot):
    p.go(*spot)
    arrive(p, place)


def back(p, *places):
    for place in places:
        p.go_back(place)
        arrive(p, place)


def meet(p, who, flag, name, spot=None):
    """Go to someone, talk until a flag goes up, and return the stat points that brought.

    Goku stands below them, or else at a spot of his own.
    """
    before = p.e.read(POINTS, 1)[0]
    x, y = p.nearest(who)
    p.go(*(spot or (x, y + 28)), around=(x, y))
    p.e.run(20, UP)
    p.e.capture(name)
    p.talk(who, lambda: p.flag(flag))
    p.e.run(200)
    p.free()
    return p.e.read(POINTS, 1)[0] - before


def cross_woods(p, goal):
    """Fight through the clearings until they lead to `goal`."""
    while p.here() != goal:
        here = p.here()
        if here == atlas.WISE_MANS_HOUSE:  # A blow pushed him back there.
            climb_to_skull(p)
            continue
        n = atlas.WOODS.index(here) + 1
        check(f'Goku survives clearing {n}', p.clear_map(),
              f'health {p.health()}, experience {p.e.word(EXPERIENCE)}')
        if p.here() == here:  # A blow can push him back through an exit.
            p.spend_points()
            spot, after = WAYS[here]
            p.go(*spot)
            check(f'clearing {n} leads on', p.here() == after, p.here())


def go_back_to_ledges(p):
    """From the wise man's house to where Neko sits, past animals that are back."""
    while p.here() != LEDGES:
        if p.here() == GLADE and p.health() < p.most_health()//2 and p.find(cast.HERB):
            p.talk(cast.HERB, lambda: p.flag(flags.ATE_WOODS_HERB))
            p.e.run(200)
        p.go_back(WAY_BACK[WAY_BACK.index(p.here()) - 1])
        p.e.run(150)


def fetch_neko(p):
    check('Goku survives the ledges', p.clear_map())
    meet(p, cast.NEKO, flags.FOUND_NEKO, 'forest-neko')
    check('Neko comes along', not p.find(cast.NEKO))


def enter_house(p):
    """Up the steps to the stump, from the clearing before it."""
    p.go(174, 290)
    p.go(160, 128)
    p.e.capture('forest-stump')
    p.go(160, 96)
    arrive(p, atlas.WISE_MANS_HOUSE)


def meet_wise_man(p):
    enter_house(p)
    p.e.capture('forest-house')
    meet(p, cast.WISE_MAN, flags.MET_WISE_MAN, 'forest-wise-man',
         WISE_MANS_SIDE)
    for _ in range(2):  # He says so every time.
        p.go(SKULL[0], SKULL[1] + 28)
        p.e.run(60, UP)
        p.e.run(60)
        p.free()
        p.e.run(120)
        # Closing the talk takes a step, which is longer in a second run. The skull is 60 away.
        check('the skull is no way out yet', p.here() == atlas.WISE_MANS_HOUSE
              and math.dist(p.e.position(), UNDER_SKULL) < 24, p.e.position())


def return_boat(p):
    points = meet(p, cast.LOST_BOY, flags.RETURNED_BOAT, 'forest-boat')
    check('the boat brings a stat point', points == 1, points)


def bring_sue_home(p):
    """From the cliffs, once the wolves there are beaten."""
    x, y = p.nearest(cast.SUE)
    p.go(x, y + 28, around=(x, y))
    p.e.capture('forest-sue')
    p.talk(cast.SUE, lambda: p.flag(flags.FOUND_SUE))
    p.free()
    back(p, atlas.FORK, atlas.FOREST, atlas.VILLAGE)
    p.go(400, 704)
    p.press_until(lambda: p.e.position()[1] < 690, 'Sue wants to go home')
    p.free()
    check('she does not leave the village', p.here() == atlas.VILLAGE, p.here())
    before = p.e.read(POINTS, 1)[0]
    x, y = p.nearest(cast.SUES_FATHER)
    p.go(x, y + 28, around=(x, y))
    near = math.dist(p.nearest(cast.SUE), p.e.position())
    check('Sue follows Goku', near < 40, near)
    p.e.capture('forest-sue-follows')
    p.talk(cast.SUES_FATHER, lambda: p.flag(flags.SUE_HOME))
    arrive(p, atlas.VILLAGE)
    p.free()
    points = p.e.read(POINTS, 1)[0] - before
    check('Sue gets home, and her father gives stat points', points == 2, points)
    check('and stays there', p.nearest(cast.SUE) == (192, 248), p.find(cast.SUE))


def bring_flowers(p):
    x, y = p.nearest(cast.CORY)
    p.go(x, y + 28, around=(x, y))
    p.talk(cast.CORY, lambda: p.here() == atlas.HOLLOW)
    p.e.run(200)
    meet(p, cast.FLOWERS, flags.PICKED_FLOWERS, 'forest-flowers')
    arrive(p, atlas.VILLAGE)
    points = meet(p, cast.CORY, flags.GAVE_FLOWERS, 'forest-cory')
    check('the flowers bring a stat point', points == 1, points)


def leave_village(p):
    """Rest on the save pad first."""
    p.use_pad(*PAD)
    p.go(400, 704)
    arrive(p, LEDGES)


def quiet_forest(p):
    """The four quests, by the shortest way."""
    fetch_neko(p)
    go(p, atlas.VILLAGE, 264, 8)
    p.avoid_doors = True
    p.use_pad(*PAD)  # There are three wolves at once on the cliffs.
    go(p, atlas.FOREST, 268, 8)
    go(p, atlas.FORK, 240, 8)
    go(p, atlas.POND, 40, 8)
    return_boat(p)
    back(p, atlas.FORK)
    p.go_back(atlas.CLIFFS)
    arrive(p, atlas.CLIFFS)
    check('Goku survives the wolves on the cliffs',
          p.clear_map() and all(map(p.flag, flags.WOLVES_BEATEN)), p.health())
    bring_sue_home(p)
    bring_flowers(p)
    leave_village(p)
    p.avoid_doors = False


def hear_forest(p):
    """Tell the wise man that the forest is quiet."""
    points = meet(p, cast.WISE_MAN, flags.FOREST_QUIET, 'forest-quiet', WISE_MANS_SIDE)
    check('Neko brings two stat points', points == 2 and p.flag(flags.RETURNED_NEKO), points)
    check('and his master teaches the Solar Flare', SOLAR_FLARE in p.skills(), p.skills())
    check('Neko is home', p.find(cast.NEKO))


def climb_to_skull(p):
    p.go(*SKULL)
    p.e.capture('forest-skull')
    arrive(p, LAST_CLEARING)


def play(p):
    """From the first clearing to the last one, meeting the wise man before the quests."""
    cross_woods(p, atlas.STUMP)
    meet_wise_man(p)
    go_back_to_ledges(p)
    quiet_forest(p)
    cross_woods(p, atlas.STUMP)
    enter_house(p)
    hear_forest(p)
    climb_to_skull(p)
    p.spend_points()
