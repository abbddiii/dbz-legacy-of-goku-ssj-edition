"""Play build/start.gba from New Game to the wastelands with a scripted player.

It plays the earlier chapters first, then walks the road from the Lookout, and has a look at
everything beside it. Pass a libretro mGBA core to override the default. Captures go to
local/road-*.png for visual review.
"""

import atlas
import cast
import check_otherworld
import flags
import north_road as road
import worldmap
from check_otherworld import aside, leave, report, survive
from emulator import A, DOWN, LEFT, UP, check, read_build
from player import HEALTH, POINTS
from script import DYNA_CAP, SENZU_BEAN

TO_WOODS, TO_WASTES, TO_BANK = (104, 4), (4, 144), (520, 236)
TO_TOWN, TO_STREET, TO_LOOKOUT = (212, 632), (520, 8), (620, 148)


def visit(p, who, done=None):
    """Walk up to someone and talk until something has happened, or just until they answer."""
    x, y = p.find(who)[0]
    p.go(x, y + 24)
    p.talk(who, done or p.reading)


def earns(p, name, points, act):
    before = p.e.read(POINTS, 1)[0]
    act()
    p.e.run(200)
    p.free()
    check(name, p.e.read(POINTS, 1)[0] == before + points, report(p))


def beat_wolves(p):
    survive(p, 'the wolves', back=lambda: leave(p, TO_WOODS, atlas.NORTH_WOODS))


def find_boy(p):
    """Climb to the ledge in the woods and fly the boy home."""
    p.go(road.LEDGE[0] + 24, road.LEDGE[1])
    p.e.capture('road-boy')
    p.talk(cast.LOST_BOY, lambda: p.flag(flags.FOUND_BOY))
    p.press_until(lambda: p.here() == atlas.TOWN, 'the flight to town')
    p.e.run(200)
    earns(p, 'the mother gives stat points', 2,
          lambda: visit(p, cast.MOTHER, lambda: p.flag(flags.BOY_HOME)))


def take_capsule(p):
    if p.flag(flags.FOUND_CAPSULE):  # A punch beside it in the last fight already took it.
        return
    x, y = p.find(cast.CAPSULE)[0]
    p.go(x, y + 20)
    standing = len(p.standing())
    p.talk(cast.CAPSULE, lambda: p.flag(flags.FOUND_CAPSULE))
    p.e.run(200)
    p.free()
    check('only the capsule goes', not p.find(cast.CAPSULE) and len(p.standing()) == standing,
          p.standing())


def rob_no_more(p):
    """Beat the robbers and look into the bank."""
    survive(p, 'the bank robbers')
    check('all robbers are beaten', all(map(p.flag, flags.ROBBERS_BEATEN)))
    p.go(464, 136)
    p.e.run(20, UP)
    earns(p, 'the police give stat points', 2, lambda: p.press_until(
        lambda: p.flag(flags.SAVED_BANK), 'thanks from the police'))
    leave(p, (394, 80), atlas.BANK)
    p.e.run(100)
    p.e.capture('road-bank')
    visit(p, cast.TOWNSPEOPLE[1])
    p.free()
    leave(p, (120, 156), atlas.TOWN)


def trade_capsules(p):
    """Give the inventor every capsule Goku has found."""
    beans, capsules = p.holds(SENZU_BEAN), p.holds(DYNA_CAP)
    # One more may be left from an earlier playthrough.
    check('Goku carries his capsules', capsules >= 2, capsules)
    while left := p.holds(DYNA_CAP):
        visit(p, cast.INVENTOR, lambda: p.holds(DYNA_CAP) < left)
        p.press_until(lambda: p.holds(SENZU_BEAN) + p.holds(DYNA_CAP) == beans + capsules,
                      'the trade')
        p.e.capture('road-trade')
        p.free()
    check('he has a Senzu Bean for each', p.holds(SENZU_BEAN) == beans + capsules)


def answer(p, second):
    """Talk to the announcer. `second` numbers the questions where Goku takes the second answer."""
    visit(p, cast.ANNOUNCER)
    question = 0
    for line in range(20):
        if not p.reading():
            return
        p.e.run(110)
        if line >= 2 and not line % 2:  # Two greetings, then a hint before each question.
            question += 1
            if question - 1 in second:
                p.e.tap(DOWN, 20)
            p.e.capture('road-quiz')
        p.e.tap(A, 40)
    raise SystemExit('The announcer never stopped')


def visit_homes(p):
    """See the boy at home and answer the announcer's questions."""
    leave(p, (436, 64), atlas.CAFE)
    leave(p, (10, 196), atlas.MOTHERS_HOME)
    p.e.run(100)
    p.e.capture('road-home')
    check('the boy is at home', p.find(cast.LOST_BOY))
    p.e.write(HEALTH, bytes([20, 0]))
    visit(p, cast.MOTHER, lambda: p.health() > 20)
    p.free()
    check('his mother feeds Goku', p.e.read(HEALTH, 2) == p.e.read(HEALTH + 2, 2))
    leave(p, (120, 156), atlas.CAFE)
    leave(p, (294, 196), atlas.ANNOUNCERS_HOME)
    p.e.run(100)
    earns(p, 'a wrong answer gives nothing', 0, lambda: answer(p, ()))
    check('and he may try again', not p.flag(flags.PASSED_QUIZ))
    earns(p, 'three right answers give a stat point', 1, lambda: answer(p, (2,)))
    leave(p, (120, 156), atlas.CAFE)
    leave(p, (152, 312), atlas.STREET)


def side_street(p):
    """Do all there is to do beside the road."""
    leave(p, (436, 64), atlas.CAFE)
    p.e.run(100)
    p.e.capture('road-cafe')
    leave(p, (152, 312), atlas.STREET)
    leave(p, TO_BANK, atlas.TOWN)
    p.e.run(200)
    p.e.capture('road-town')
    rob_no_more(p)
    visit(p, cast.MOTHER, lambda: p.flag(flags.ASKED_FOR_BOY))
    p.free()
    leave(p, TO_STREET, atlas.STREET)
    checkup(p)
    leave(p, TO_WOODS, atlas.NORTH_WOODS)
    beat_wolves(p)
    take_capsule(p)
    find_boy(p)
    leave(p, TO_STREET, atlas.STREET)
    leave(p, (176, 80), atlas.WORKSHOP)
    p.e.run(100)
    p.e.capture('road-workshop')
    trade_capsules(p)
    leave(p, (120, 156), atlas.STREET)
    visit_homes(p)
    leave(p, TO_WASTES, atlas.WASTES)


def checkup(p):
    p.clear_map()  # A squirrel's bite counts when he has this little left.
    p.e.write(HEALTH, bytes([20, 0]))
    visit(p, cast.NURSE, lambda: p.health() > 20)
    p.e.capture('road-nurse')
    p.free()
    check('the nurse fills his health', p.e.read(HEALTH, 2) == p.e.read(HEALTH + 2, 2))


def see_town(p, inside):
    p.press_until(lambda: p.flag(flags.IN_TOWN), 'the first sight of town')
    p.e.run(40, inside)  # Away from the exit he came by.
    p.free()


def town_first(p):
    """Come to town without the boy, be turned back twice, and do all there is beside the road."""
    leave(p, TO_TOWN, atlas.STREET)
    see_town(p, DOWN)
    for _ in range(2):
        p.go(60, 144)
        p.e.run(60, LEFT)
        p.press_until(p.reading, 'the closed road')
        p.e.run(100)
        p.e.capture('road-closed')
        p.press_until(lambda: p.flag(flags.ASKED_FOR_BOY), "the policeman's words")
        p.free()
        p.set_flag(flags.ASKED_FOR_BOY, False)
        check('the road west is closed without the boy', p.here() == atlas.STREET, p.here())
    side_street(p)


def way_back(p):
    p.press_until(lambda: p.flag(flags.PICCOLO_DEAD), 'the wastelands')
    p.free()
    leave(p, (150, 308), atlas.STREET)
    p.e.run(100)
    leave(p, TO_WASTES, atlas.WASTES)
    p.e.run(100)
    check('Goku goes back and forth', p.can_walk())
    leave(p, (150, 308), atlas.STREET)
    leave(p, TO_LOOKOUT, atlas.LOOKOUT)
    p.e.run(100)
    p.e.capture('road-lookout')
    check('Kami died with Piccolo', not p.find(cast.KAMI))
    x, y = p.find(cast.POPO)[0]
    p.go(x, y + 28)
    p.talk(cast.POPO, lambda: p.here() == atlas.NORTH_WOODS)


def play(core, raw):
    p = check_otherworld.play(core, raw)
    p.spend_points()
    print('Goku leaves the Lookout with', report(p))
    p.go(300, 408, around=p.find(cast.KAMI)[0])
    p.talk(cast.KAMI, lambda: p.here() == atlas.NORTH_WOODS)
    p.press_until(lambda: p.flag(flags.ON_ROAD), 'landing in the snow')
    p.free()
    p.e.capture('road-woods')
    beat_wolves(p)
    p.use_pad(*road.PAD)
    p.free()
    aside(p, town_first)
    find_boy(p)
    leave(p, TO_STREET, atlas.STREET)
    see_town(p, UP)
    p.e.capture('road-street')
    check('the map of the Earth marks the town', p.flag(next(
        mark.visited for mark in worldmap.EARTH if mark.place == atlas.STREET)))
    checkup(p)
    p.go(264, 88)
    p.e.run(20, UP)
    p.press_until(p.reading, 'the news')
    p.e.run(60)
    p.e.capture('road-news')
    p.free()
    leave(p, TO_WASTES, atlas.WASTES)
    p.e.run(60)
    aside(p, way_back)
    print('Review local/road-*.png')
    return p


if __name__ == '__main__':
    play(*read_build())
