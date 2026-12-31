"""Play build/start.gba from New Game to the end of Frieza's ship with a scripted player.

It plays the earlier chapters first. Captures go to local/ship-*.png for visual review.
"""
import math

import atlas
import cast
import check_ginyu
import check_gohan
import check_heights
import flags
import ship as chapter
from check_namek import attempt, walk_past
from check_otherworld import aside, leave, report
from check_party import gokus
from emulator import UP, check, read_build
from music import SPACESHIP
from player import TRIES


def look_up(p, spot, done, what):
    """Stand somewhere, face up and press A until the story moves on."""
    p.go(*spot)
    p.e.run(4, UP)
    p.press_until(done, what, 30)
    p.free()


def cross_islands(p):
    p.avoid_doors = True
    p.press_until(lambda: p.flag(flags.SAW_ISLANDS), 'seeing the islands')
    p.free()
    p.e.capture('ship-islands')
    aside(p, check_heights.on_islands)
    # The first soldier stands near a door, where a blow could push Goku through.
    for shore, landing, reach in (((368, 492), (320, 264), 40), ((584, 208), (728, 172), 110)):
        attempt(p, lambda: p.go(*shore, frames=9000, reach=reach),
                lambda: p.here() == atlas.ISLANDS
                and math.dist(p.e.position(), landing) < 60)
    p.use_pad(*chapter.ISLANDS_PAD)
    p.e.capture('ship-mainland')
    walk_past(p, (940, 256), atlas.SHIP_CRATER, "Goku reaches Frieza's ship")


def fight_officers(p):
    """Beat all three officers, then undo it, because Goku can pass them by."""
    before = p.e.state()
    leader, general, commander = chapter.OFFICERS
    # In the order Goku meets them from the pad.
    for n, officer in enumerate((commander, leader, general), 1):
        if p.flag(officer.beaten):  # He came to the pad, and fell there.
            print(f'  officer {n} is beaten already')
            continue
        p.use_pad(*chapter.CRATER_PAD)
        if n > 1:
            p.lose_once(f'ship-lost-{n}', officer.spot)

        def fight(_):
            while not p.flag(officer.beaten) and p.health() > 0:
                # On the way he fights whoever comes, and after another officer he starts over.
                p.go(*officer.after, frames=9000, reach=70)
                if (not p.flag(officer.beaten) and p.find(officer.who)
                        and math.dist(p.e.position(), officer.after) < 60):
                    p.fight(officer.who)
                p.e.run(60)
            return p.flag(officer.beaten)

        p.repeat(f'Goku can beat officer {n}', TRIES, fight)
        p.press_until(lambda: p.find(officer.fallen), 'the officer falling')
        p.e.run(40)
        p.e.capture(f'ship-officer-{n}')
        p.press_until(lambda: p.flag(officer.heard), 'his last words')
        p.e.run(60)
        p.e.capture(f'ship-after-officer-{n}')
        p.free()
        check('he can walk on', p.can_walk())
        print('  won with', report(p))
    p.start_over(before, 0)


def explore_ship(p):
    p.press_until(lambda: p.flag(flags.SAW_SHIP), 'seeing the ship')
    p.free()
    check('ten guard the ship', len(p.standing()) == 10, p.standing())
    aside(p, check_heights.over_islands)
    p.spend_points()

    def reach_pad(_):
        p.go(*chapter.CRATER_PAD, frames=9000, reach=110)
        return p.health() > 0

    p.repeat('Goku reaches the save pad past the guards', TRIES, reach_pad, 'walks')
    p.use_pad(*chapter.CRATER_PAD)
    p.e.capture('ship-crater')
    fight_officers(p)
    walk_past(p, (424, 320), atlas.CORRIDOR, 'Goku gets into the ship')
    p.press_until(lambda: p.flag(flags.REGROUPED), 'finding his friends')
    p.free()
    p.e.capture('ship-corridor')
    check('the ship has its own song', p.song() == SPACESHIP, p.song())
    leave(p, (8, 104), atlas.ARMORY)
    look_up(p, (164, 120), lambda: p.flag(flags.TOOK_ARMOR), 'finding armor')
    p.e.capture('ship-armory')
    leave(p, (116, 150), atlas.CORRIDOR)
    leave(p, (240, 40), atlas.THRONE)
    p.e.capture('ship-throne')
    leave(p, (116, 150), atlas.CORRIDOR)
    leave(p, (472, 104), atlas.CHAMBER, around=p.find(cast.NAMEK_VEGETA)[0])
    p.e.capture('ship-chamber')
    before = gokus(p)
    look_up(p, (116, 124), lambda: p.here() == atlas.WATCH, 'resting')
    check_gohan.play(p, before)
    p.press_until(lambda: p.flag(flags.RESTED), 'climbing out')
    p.press_until(lambda: p.flag(flags.SHIP_DONE), 'the news')
    check('Vegeta is gone', not p.find(cast.NAMEK_VEGETA))
    print('Goku goes to meet Frieza with', report(p))
    print('Review local/ship-*.png')


def play(core, raw):
    p = check_ginyu.play(core, raw)
    cross_islands(p)
    explore_ship(p)
    return p


if __name__ == '__main__':
    play(*read_build())
