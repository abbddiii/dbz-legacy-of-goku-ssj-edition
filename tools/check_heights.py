"""Fly to the finds on Namek that nobody can walk to. The checks of Namek's chapters call these."""
import math

import cast
import flags
import heights as chapter
import herbs
from atlas import EMPTY_HOUSE, ISLANDS, TEMPLE_GATE, VALLEY
from check_otherworld import LOOK, leave, report
from emulator import B, RIGHT, UP, check
from kaioken import METER, RED_GOKU
from player import ENERGY, HEALTH, POINTS
from script import KAIOKEN

BELOW = 20  # How far below something Goku stands when he takes it.


def fly(p, *spots):
    """Goku has no energy left, but a flight gives him what he needs and takes it back."""
    p.e.write(ENERGY, bytes(2))
    landed = p.fly(*spots)
    check('a flight gives no energy', p.e.read(ENERGY, 1)[0] < 5)
    # An animal below can push him aside as he lands.
    check(f'Goku flies to {spots[-1]}', landed and math.dist(p.e.position(), spots[-1]) < 16,
          p.e.position())


def beat_animals(p):
    p.e.write(HEALTH, p.e.read(HEALTH + 2, 2))
    check('a rested Goku beats whoever is there', p.clear_map())


def find(p, what, spot, taken):
    beat_animals(p)
    p.go(*below(spot))
    p.e.capture(f'heights-{taken}')
    p.e.run(4, UP)
    p.talk(what, lambda: p.flag(taken))
    p.e.run(150)
    p.free()
    check('he can walk on, and it is gone', p.can_walk() and not p.find(what))


def below(spot):
    return spot[0], spot[1] + BELOW


def fly_red(p):
    """Changing back in the air would drop Goku into the water. Needs a place without enemies."""
    e = p.e

    def is_red():
        return e.read(LOOK, 1)[0] == RED_GOKU

    e.write(ENERGY, e.read(ENERGY + 2, 2))  # With none he can't gather power.
    p.choose(KAIOKEN)
    e.run(150, B)
    e.run(30)
    check('Goku turns red', is_red())
    e.write(METER, bytes([6, 0]))  # Enough for two seconds, and he stays up for five.
    check('he flies with the Kaio-ken', p.take_off() and is_red())
    e.run(300)
    check('it lasts in the air', p.flying() and is_red())
    p.land()
    e.run(200)
    check('and ends on the ground', e.read(LOOK, 1)[0] == 0 and p.can_walk())


def on_gate(p):
    check('Goku knows how to fly', p.flag(flags.LEARNED_TO_FLY))
    pad = p.e.position()
    herb, bean = chapter.HERB_SPOTS[TEMPLE_GATE], chapter.BEAN_SPOTS[TEMPLE_GATE]
    fly(p, (pad[0], 120), below(herb))
    if not p.flag(flags.PICKED_NAMEK_HERB):  # A punch at the animals beside it picks it too.
        find(p, cast.SMALL_HERB, herb, flags.PICKED_NAMEK_HERB)
    # Only a narrow gap between the cliffs leads there.
    fly(p, (herb[0], 86), (bean[0], 86), below(bean))
    find(p, cast.SENZU_BAG, bean, flags.FOUND_BEANS[0])
    fly(p, (456, 84), (456, 120), (pad[0], pad[1] + 16))


def on_pillar(p):
    pad, bean = p.e.position(), chapter.BEAN_SPOTS[VALLEY]
    # The original lets him up on the pillar from the south only.
    fly(p, (pad[0], 420), (bean[0], 420), below(bean))
    find(p, cast.SENZU_BAG, bean, flags.FOUND_BEANS[1])
    fly(p, (bean[0], 420), (pad[0], 420))


def on_islands(p):
    leave(p, (164, 510), EMPTY_HOUSE)
    p.go(176, 120)
    p.e.run(4, UP)
    p.press_until(lambda: p.flag(flags.MISSED_NAMEK_BOY), 'the empty house')
    p.free()
    p.e.capture('heights-empty-house')
    goal = 'Find who fled from the empty house on Namek'
    check('the journal remembers it', goal in p.goals()[0])
    p.go_back(ISLANDS)
    fly(p, (56, 552), (56, 96), below(chapter.BOY_SPOT))
    p.e.capture('heights-boy')
    beat_animals(p)
    fly_red(p)
    points = p.e.read(POINTS, 1)[0]
    p.talk(cast.YOUNG_NAMEKIAN, lambda: p.flag(flags.FOUND_NAMEK_BOY))
    p.press_until(lambda: p.here() == EMPTY_HOUSE, 'the flight home')
    p.e.run(100)
    p.e.capture('heights-brothers')
    p.press_until(lambda: p.flag(flags.NAMEK_BOY_HOME), 'the brothers')
    p.e.run(200)
    p.free()
    check('his brother gives stat points', p.e.read(POINTS, 1)[0] == points + 2, report(p))
    check('the journal counts it as done', goal in p.goals()[1])
    p.go_back(ISLANDS)
    herb = herbs.SPOTS[ISLANDS]
    fly(p, (136, 600), (560, 600), (560, 460), below(herb))
    find(p, cast.SMALL_HERB, herb, flags.PICKED_HERBS[4])
    p.take_off()
    p.e.run(100, RIGHT)
    check('he can not fly on to the east', p.e.position()[0] < 728 and p.here() == ISLANDS,
          p.e.position())
    p.land()
    p.e.place(769, 336)
    p.e.run(150)
    check('he stays down where he could only hover', not p.take_off() and p.can_walk())
    p.e.place(850, 340)
    p.e.run(150)
    fly(p, (850, 540), below(chapter.BIG_HERB))
    find(p, cast.HERB, chapter.BIG_HERB, flags.ATE_ISLAND_HERB)


def over_village(p):
    """The sky over the village opens once the elder has asked for help."""
    pad = p.e.position()
    p.set_flag(flags.MET_ELDER, False)
    check('Goku can not fly there before', not p.take_off())
    p.set_flag(flags.MET_ELDER, True)
    fly(p, (pad[0], 150), (88, 150), (88, 64))
    p.e.capture('heights-village')


def over_islands(p):
    """From Frieza's ship back to the first island and east again, past every soldier."""
    p.go_back(ISLANDS)
    fly(p, (904, 330), (56, 330), (56, 584))
    fly(p, (56, 330), (850, 330))
    check('nobody carries him over any more', p.can_walk())


def over_crater(p):
    """In front of the ship, where he takes off for Frieza if he is asked to."""
    start = 424, 344
    p.go(*start)
    fly(p, (424, 440), (640, 440), (424, 440), start)
    p.e.capture('heights-crater')
