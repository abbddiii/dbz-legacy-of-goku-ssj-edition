"""Play build/start.gba from New Game to the end of the temple on Namek with a scripted player.

It plays the earlier chapters first, so Goku has the health, stats and experience he earned.
Captures go to local/namek-*.png for visual review.
"""
import math

import atlas
import cast
import check_creatures
import check_heights
import check_saiyans
import flags
import namek as chapter
import worldmap
from check_otherworld import aside, leave, report
from check_scouter import check_scouter
from emulator import A, B, DOWN, LEFT, RIGHT, UP, check, read_build
from frieza import SUPER_SAIYAN
from levels import SPEED
from player import HEALTH, POINTS
from script import KAIOKEN
from speed import STEP

TRIES = 4  # Walks past the soldiers. At least half should succeed.


def visit(p, door, house, who):
    """Go into a house, talk to whoever lives there and come back out."""
    leave(p, door, house)
    x, y = p.find(who)[0]
    p.go(x, y + 24)
    p.talk(who, lambda: True)
    p.free()
    p.e.capture(f'namek-house-{house[1]}')
    leave(p, (120, 150), atlas.NAMEK_LANDING)


def walk_past(p, spot, wanted, name):
    """Fight through to an exit, taking on soldiers at different distances. Go on from a success."""
    here = p.here()

    def walk(n):
        for _ in range(6):  # A scene can carry him off his way, or a fight into a house.
            if p.here() == wanted or p.health() <= 0:
                break
            if p.here() != here:
                p.go_back(here)
            elif p.route(*spot):
                p.go(*spot, frames=9000, reach=70 + 30*n)
        print('  came to', p.here(), 'with', report(p))
        return p.here() == wanted and p.health() > 0

    p.repeat(name, TRIES, walk, 'walks')


def use_computer(p):
    """Go down to the lab's computer, look at everyone the Scouter has seen and come back."""
    start, (left, _, right, bottom) = p.e.position(), chapter.COMPUTER
    p.go((left + right)//2, bottom - 4)
    p.e.run(20, UP)
    p.e.tap(A, 150)
    p.e.capture('namek-computer')
    check('the computer in the lab opens', not p.can_walk())
    p.e.tap(B, 60)
    p.e.tap(B, 90)
    check('and closes', p.can_walk())
    p.go(*start)
    aside(p, check_scouter)


def trip(p):
    e, p.avoid_doors = p.e, True
    p.press_until(lambda: p.flag(flags.MET_BRIEF), 'meeting Dr. Brief')
    p.free()
    e.capture('namek-lab')
    missing = {mark.place for mark in worldmap.EARTH if not p.flag(mark.visited)}
    check('the map of the Earth marks where he has been', not missing, missing)
    use_computer(p)
    print('Goku leaves Earth with', report(p))
    p.talk(cast.BRIEF, lambda: p.here() == atlas.GOKUS_SHIP)
    p.press_until(lambda: p.flag(flags.HEARD_KAI), "King Kai's news")
    p.press_until(lambda: p.here() == atlas.NAMEK_LANDING, 'landing')
    p.press_until(lambda: p.flag(flags.LANDED_ON_NAMEK), 'a look around')
    p.free()
    p.spend_points()
    e.capture('namek-landing')
    p.use_pad(*chapter.LANDING_PAD)


def village(p):
    visit(p, (356, 430), atlas.OLD_HOUSE, cast.ELDER)
    check('the elder asks for help', p.flag(flags.MET_ELDER))
    p.use_pad(*chapter.LANDING_PAD)
    aside(p, check_heights.over_village)
    walk_past(p, (88, 10), atlas.TEMPLE_GATE, 'Goku can fight his way to the temple')
    p.press_until(lambda: p.flag(flags.SAW_TEMPLE), 'seeing the temple')
    p.free()
    p.spend_points()
    p.use_pad(*chapter.GATE_PAD)
    p.e.capture('namek-gate')
    aside(p, plant_trees)
    check_creatures.outside_temple(p)
    aside(p, check_heights.on_gate)  # The animals up there are beaten now.
    p.use_pad(*chapter.GATE_PAD)


def plant(p, n):
    """Go to the nth sapling past the soldiers and plant it."""
    who, flag = cast.SAPLINGS[n % 2], flags.PLANTED[n]
    x, y = p.find(who)[0]

    def dig():
        for _ in range(2):
            if p.route(x, y + 24):
                p.go(x, y + 24, frames=9000, reach=110)
            near = [spot for spot in p.standing() if math.dist(spot, p.e.position()) < 110]
            if not near:
                break
            p.clear_map()  # A dinosaur can stand on the spot, and in a second run it lasts longer.
        if p.health() > 0 and math.dist(p.e.position(), (x, y)) < 60 and not near:
            p.talk(who, lambda: p.flag(flag))

    attempt(p, dig, lambda: p.flag(flag), 3*TRIES)
    p.e.run(120)
    p.free()
    p.e.capture(f'namek-sapling-{n + 1}')


def walk_to_pad(p):
    """Walk across the landing place to its pad, past soldiers and animals. He can fall."""
    for _ in range(TRIES):  # A fight can lead him through a door.
        p.go(*chapter.LANDING_PAD, frames=9000, reach=60)
        if p.here() == atlas.NAMEK_LANDING or p.health() <= 0:
            break
        p.go_back(atlas.NAMEK_LANDING)
    return p.here() == atlas.NAMEK_LANDING and p.health() > 0


def plant_trees(p):
    """Plant the saplings outside the temple, then those by the village, and tell the gardener."""
    p.clear_map(9000)
    p.use_pad(*chapter.GATE_PAD)
    plant(p, 2)
    plant(p, 3)
    p.go_back(atlas.NAMEK_LANDING)
    p.repeat('Goku can walk back to the village', TRIES, lambda n: walk_to_pad(p), 'walks')
    p.use_pad(*chapter.LANDING_PAD)
    p.clear_map(9000)
    if p.here() != atlas.NAMEK_LANDING:  # He followed an enemy into a house.
        p.go_back(atlas.NAMEK_LANDING)
    p.use_pad(*chapter.LANDING_PAD)
    plant(p, 0)
    x, y = p.find(cast.GARDENER)[0]
    p.go(x, y + 28)
    p.talk(cast.GARDENER, lambda: p.flag(flags.ASKED_FOR_TREES))
    p.free()
    check('three trees are not enough', not p.flag(flags.SAVED_TREES))
    goal = 'Plant the four saplings on Namek'
    check('the journal remembers the saplings', goal in p.goals()[0])
    plant(p, 1)
    p.go(x, y + 28)
    points = p.e.read(POINTS, 1)[0]
    p.talk(cast.GARDENER, lambda: p.flag(flags.SAVED_TREES))
    p.e.run(200)
    p.free()
    check('the gardener gives stat points', p.e.read(POINTS, 1)[0] == points + 2, report(p))
    check('the journal counts it as done', goal in p.goals()[1])
    print('Goku saved the trees with', report(p))


def attempt(p, act, worked, tries=TRIES):
    """Act at different moments until it works. A blow can push Goku through a door."""
    start = p.e.state()
    for n in range(tries):
        p.start_over(start, n)
        act()
        check('Goku survives', p.health() > 0, report(p))
        p.free()
        if worked():
            return
    raise SystemExit('Soldiers pushed Goku off his way every time')


def ride(p, *stops):
    """Step on one warp pad after another, fighting looters on the way. The last stop is no pad."""
    for pad, after in zip(stops, stops[1:]):
        attempt(p, lambda: p.go(*pad, frames=9000, reach=110), lambda: p.route(*after))


def beat_carrier(p, way_out):
    """Beat the looter who has the blue artifact."""
    _, spot = chapter.LOOTERS[chapter.CARRIER]

    def beat():
        end = p.e.frame + 9000
        while (p.health() > 0 and p.route(*spot) and p.e.frame < end
               and not p.flag(flags.LOOTERS_BEATEN[chapter.CARRIER])):
            p.go(*spot, frames=9000, reach=200)
            p.e.run(20, (LEFT, UP, RIGHT, DOWN)[p.e.frame % 4])

    attempt(p, beat, lambda: p.route(*way_out))
    p.press_until(lambda: p.flag(flags.FOUND_ARTIFACTS[2]), 'finding an artifact')
    print('Goku has the blue artifact with', report(p))
    p.free()
    p.spend_points()


def rest(p):
    """Walk out of the temple's first room, save outside, which heals, and come back."""
    p.go(840, 1880)
    p.go(840, 1911)
    p.use_pad(*chapter.GATE_PAD)
    p.go(476, 424)


def attack_at_edges(p):
    """Throw everything off the map from its four edges. A Spirit Bomb that grew above the top of
    the screen froze the game."""
    start = p.e.state()
    spots = {UP: (1344, 40), DOWN: (48, 1736), LEFT: (48, 1650), RIGHT: (1656, 136)}
    for key, spot in spots.items():
        for skill in set(p.skills()) - {KAIOKEN, SUPER_SAIYAN}:  # They throw nothing.
            p.e.restore(start)
            p.choose(skill)
            p.e.write(HEALTH + 4, p.e.read(HEALTH + 6, 2))  # All of his energy.
            p.e.place(*spot)
            p.e.run(60)  # The screen follows him there.
            p.e.run(2, key)
            p.e.run(140, B)
            used = p.e.read(HEALTH + 4, 2) != p.e.read(HEALTH + 6, 2)
            p.e.run(200)
            p.open_menu()
            check(f'skill {skill} works at the edge near {spot}', used, p.e.position())


def temple(p):
    p.avoid_doors = True
    p.go(476, 424)
    check('Goku is in the temple', p.here() == atlas.TEMPLE, p.here())
    p.e.capture('namek-temple')
    p.talk(cast.NAMEKIAN, lambda: True)
    p.free()
    # The pads lead to rooms whose exits all go back to the entrance in the end.
    ride(p, (64, 1872), (672, 1040), chapter.LOOTERS[chapter.CARRIER][1])
    beat_carrier(p, (1760, 48))
    ride(p, (1760, 48), (840, 1904))
    rest(p)
    ride(p, (64, 1872), (960, 1008), (1184, 1392), (1616, 144), (1400, 1880))
    p.e.capture('namek-throne')
    for n, (_, (x, y), _) in enumerate(chapter.PEDESTALS):
        p.go(x, y + 16)
        p.e.run(4, UP)
        p.press_until(lambda: p.flag(flags.PLACED_ARTIFACTS[n]), 'placing an artifact', 10)
        p.e.run(200)
        p.e.capture(f'namek-pedestal-{n + 1}')
    p.press_until(lambda: p.flag(flags.TEMPLE_DONE), 'the temple opening')
    check('Goku is faster', p.speed() >= SPEED + 2*STEP, p.speed())
    p.e.run(200)
    check('the way north is open', p.e.position()[1] < 800, p.e.position())
    p.free()
    p.go(1384, 60)
    p.e.capture('namek-hall')
    aside(p, attack_at_edges)
    print('At the end:', report(p))
    print('Review local/namek-*.png')


def play(core, raw):
    p = check_saiyans.play(core, raw)
    trip(p)
    village(p)
    temple(p)
    return p


if __name__ == '__main__':
    play(*read_build())
