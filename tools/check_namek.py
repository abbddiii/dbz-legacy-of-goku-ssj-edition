"""Play build/start.gba from New Game to the end of the temple on Namek with a scripted player.

It plays the earlier chapters first, so Goku has the health, stats and experience he earned.
Captures go to local/namek-*.png for visual review.
"""
import cast
import check_saiyans
import namek as chapter
from check_otherworld import leave, report
from emulator import DOWN, LEFT, RIGHT, UP, check, read_build

TRIES = 4  # Walks past the soldiers. At least half should succeed.


def visit(p, door, house, who):
    """Go into a house, talk to whoever lives there and come back out."""
    leave(p, door, house)
    x, y = p.find(who)[0]
    p.go(x, y + 24)
    p.talk(who, lambda: True)
    p.free()
    p.e.capture(f'namek-house-{house[1]}')
    leave(p, (120, 150), chapter.LANDING)


def walk_past(p, spot, wanted, name):
    """Fight through to an exit, taking on soldiers at different distances. Go on from a success."""
    start, here, done = p.e.state(), p.here(), []
    for n in range(TRIES):
        p.e.restore(start)
        for _ in range(3):  # A scene can carry him off his way.
            if p.here() == here and p.health() > 0:
                if p.route(*spot):
                    p.go(*spot, frames=9000, reach=70 + 30*n)
                else:  # Such as flying in at a door.
                    p.e.run(360)
        if p.here() == wanted and p.health() > 0:
            done.append(p.e.state())
        print('  came to', p.here(), 'with', report(p))
    check(name, 2*len(done) >= TRIES, f'{len(done)} of {TRIES} walks')
    p.e.restore(done[-1])


def trip(p):
    e, p.avoid_doors = p.e, True
    p.press_until(lambda: p.flag(chapter.MET_BRIEF), 'meeting Dr. Brief')
    p.free()
    e.capture('namek-lab')
    print('Goku leaves Earth with', report(p))
    p.talk(cast.BRIEF, lambda: p.here() == chapter.SHIP)
    p.press_until(lambda: p.flag(chapter.HEARD_KAI), "King Kai's news")
    p.press_until(lambda: p.here() == chapter.LANDING, 'landing')
    p.press_until(lambda: p.flag(chapter.LANDED), 'a look around')
    p.free()
    p.spend_points()
    e.capture('namek-landing')
    p.use_pad(*chapter.LANDING_PAD)


def village(p):
    visit(p, (356, 430), chapter.OLD_HOUSE, cast.ELDER)
    check('the elder asks for help', p.flag(chapter.MET_ELDER))
    p.use_pad(*chapter.LANDING_PAD)
    walk_past(p, (88, 10), chapter.TEMPLE_GATE, 'Goku can fight his way to the temple')
    p.press_until(lambda: p.flag(chapter.SAW_TEMPLE), 'seeing the temple')
    p.free()
    p.spend_points()
    p.use_pad(*chapter.GATE_PAD)
    p.e.capture('namek-gate')


def attempt(p, act, worked):
    """Act at different moments until it works. A blow can push Goku through a door."""
    start = p.e.state()
    for n in range(TRIES):
        p.e.restore(start)
        p.e.run(1 + 37*n)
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


def take_artifact(p, n, way_out):
    """Beat the looter who carries an artifact."""
    _, spot = chapter.LOOTERS[chapter.CARRIERS[n]]

    def beat():
        end = p.e.frame + 9000
        while (p.health() > 0 and p.route(*spot) and p.e.frame < end
               and not p.flag(chapter.LOOTERS_BEATEN + chapter.CARRIERS[n])):
            p.go(*spot, frames=9000, reach=200)
            p.e.run(20, (LEFT, UP, RIGHT, DOWN)[p.e.frame % 4])

    attempt(p, beat, lambda: p.route(*way_out))
    p.press_until(lambda: p.flag(chapter.FOUND[n]), 'finding an artifact')
    print(f'Goku has artifact {n + 1} with', report(p))
    p.free()
    p.spend_points()


def temple(p):
    p.avoid_doors = True
    p.go(476, 424)
    check('Goku is in the temple', p.here() == chapter.TEMPLE, p.here())
    p.e.capture('namek-temple')
    # The pads lead to rooms whose exits all go back to the entrance in the end.
    first, second, third = (chapter.LOOTERS[n][1] for n in chapter.CARRIERS)
    ride(p, (320, 1840), (208, 192), first)
    take_artifact(p, 0, (576, 720))
    ride(p, (576, 720), (352, 1840), second)
    take_artifact(p, 1, (1056, 1040))
    ride(p, (1056, 1040), (64, 1872), (672, 1040), third)
    take_artifact(p, 2, (1760, 48))
    ride(p, (1760, 48), (840, 1904))
    p.go(840, 1911)
    p.use_pad(*chapter.GATE_PAD)
    p.go(476, 424)
    ride(p, (64, 1872), (960, 1008), (1184, 1392), (1616, 144), (1400, 1880))
    p.e.capture('namek-throne')
    for n, (_, (x, y), _) in enumerate(chapter.PEDESTALS):
        p.go(x, y + 16)
        p.e.run(4, UP)
        p.press_until(lambda: p.flag(chapter.PLACED[n]), 'placing an artifact', 10)
        p.e.run(200)
        p.e.capture(f'namek-pedestal-{n + 1}')
    p.press_until(lambda: p.flag(chapter.TEMPLE_DONE), 'the temple opening')
    p.e.run(200)
    check('the way north is open', p.e.position()[1] < 800, p.e.position())
    p.free()
    p.go(1384, 60)
    p.e.capture('namek-hall')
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
