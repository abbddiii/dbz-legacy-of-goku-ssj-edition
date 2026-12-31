"""Play build/start.gba from New Game to Vegeta's escape with a scripted player.

It plays the earlier chapters first, so Goku has the health, stats and experience he earned.
Pass a libretro mGBA core to override the default. Captures go to local/saiyans-*.png for visual
review.
"""
import math

import atlas
import cast
import check_north_road
import flags
import saiyans as chapter
from check_otherworld import aside, leave, report, survive
from emulator import B, DOWN, LEFT, RIGHT, UP, check, read_build
from music import BRAWL, DUEL, MONSTER
from player import HEALTH, MANY_TRIES, POINTS, SKILLS, Player
from script import KAIOKEN, SPIRIT_BOMB

PADS = {atlas.WASTES: (235, 222), atlas.CAMP: (60, 110)}
TRIES = 6  # Fights with Nappa. At least half should be won.
BOMB = 100  # The least health that a full Spirit Bomb should take from Vegeta.
HEALTH_UNIT = 1024  # An enemy's health is kept in these fractions.


def meet(p, who):
    """Walk up to the nearest enemy of a kind."""
    for _ in range(300):
        enemies = p.find(who, standing=True)
        if min(math.dist(at, p.e.position()) for at in enemies) < 50:
            return
        p.attack(enemies)
    raise SystemExit('No enemy came near Goku')


def older_save(p):
    """Use a save pad with a Goku who trained when King Kai taught the Kamehameha alone."""
    new = [KAIOKEN, SPIRIT_BOMB]
    for taught in flags.TAUGHT_KAIOKEN, flags.TAUGHT_SPIRIT_BOMB:
        p.set_flag(taught, False)
    skills = [skill for skill in p.skills() if skill not in new]
    p.e.write(SKILLS, bytes([len(skills), *skills]))
    for _ in range(2):
        p.use_pad(*PADS[atlas.WASTES])
        p.free()
    check('a save pad teaches the newer attacks once', p.skills() == [*skills, *new], p.skills())


def older_ending(p):
    """Enter the battlefield as in a save from when the story ended with Vegeta's escape."""
    for step in range(flags.FOUND_SAIYANS, flags.VEGETA_GONE + 1):
        p.set_flag(step, True)
    leave(p, (104, 8), atlas.BATTLEFIELD)
    p.press_until(lambda: p.here() == atlas.LAB, 'the way on from an older ending')
    p.press_until(lambda: p.flag(flags.MET_BRIEF), 'meeting Dr. Brief')
    check('an older save goes on to Namek', True)


def visit_base(p):
    """Hear out the three soldiers and find what lies behind the barracks."""
    for soldier in cast.ARMY:
        p.talk(soldier, p.reading)
        p.e.run(60)
        p.e.capture(f'saiyans-soldier-{soldier.sprite}')
        p.free()
    points = p.e.read(POINTS, 1)[0]
    x, y = p.find(cast.CAPSULE)[0]
    p.go(x, y + 24)
    p.talk(cast.CAPSULE, lambda: p.flag(flags.FOUND_WEIGHTS))
    p.free()
    check('the training weights give a point', p.e.read(POINTS, 1)[0] == points + 1)
    p.pick_herbs()


def throw_bomb(p, who):
    """Gather a full Spirit Bomb, with health to stand the blows, and throw it at an enemy."""
    e = p.e
    p.choose(SPIRIT_BOMB)
    e.write(HEALTH, e.read(HEALTH + 2, 2))
    (x, y), (there_x, there_y) = e.position(), p.find(who)[0]
    dx, dy = there_x - x, there_y - y
    e.run(2, (RIGHT if dx > 0 else LEFT) if abs(dx) > abs(dy) else DOWN if dy > 0 else UP)
    before = p.characters(who)[0][2]
    e.run(140, B)
    e.capture('saiyans-bomb')
    e.run(240)
    return before - p.characters(who)[0][2] >= BOMB*HEALTH_UNIT


def hear_ape(p):
    p.e.run(200)
    check('the Great Ape has his own song', p.song() == MONSTER, p.song())


def play(core, raw):
    p = check_north_road.play(core, raw)
    e = p.e
    p.press_until(lambda: p.flag(flags.PICCOLO_DEAD), 'landing')
    p.free()
    p.spend_points()
    print('Goku comes to the wastelands with', report(p))
    e.capture('saiyans-landing')

    ways = (60, 8), (140, 8), (620, 140), (380, 8), (4, 228), (80, 8), (104, 8)
    places = [atlas.WASTES, *atlas.WASTELAND_PATH, atlas.ARMY_BASE, atlas.CAMP, atlas.BATTLEFIELD]
    for n, way in enumerate(ways):
        if places[n] in chapter.REMARKS:
            said, health = chapter.REMARKS[places[n]][0], p.health()
            e.run(300)
            p.press_until(lambda: p.flag(said), "Goku's remark")
            p.free()
            check('nobody hits Goku while he talks', p.health() == health, report(p))
        if places[n] == atlas.CAMP:
            p.press_until(lambda: p.flag(flags.KAI_CALLED), "King Kai's call")
            p.free()
        if places[n] == atlas.WASTELAND_PATH[0]:
            meet(p, cast.SAIBAMAN)
            e.capture('saiyans-saibaman')
        survive(p, f'place {n + 1}')
        e.capture(f'saiyans-path-{n + 1}')
        if places[n] == atlas.ARMY_BASE:
            aside(p, visit_base)
        if places[n] in PADS:
            p.use_pad(*PADS[places[n]])
        if n == 0:
            aside(p, older_save)
        if places[n] == atlas.CAMP:
            aside(p, older_ending)
        leave(p, way, places[n + 1])

    p.press_until(lambda: p.flag(flags.FOUND_SAIYANS), 'meeting the Saiyans')
    p.look_on('saiyans-nappa', BRAWL)
    p.look_for_shots(cast.NAPPA)
    p.win(cast.NAPPA, 'Goku can beat Nappa', TRIES)
    p.press_until(lambda: p.flag(flags.NAPPA_DEAD), "Nappa's end")
    e.run(200)
    p.free()
    p.spend_points()
    aside(p, Player.pick_herbs)
    p.talk(cast.VEGETA, lambda: p.flag(flags.CHALLENGED))
    p.look_on('saiyans-vegeta', DUEL)
    print('Before Vegeta:', report(p))
    p.look_for_shots(cast.VEGETA)
    aside(p, lambda p: p.repeat('the Spirit Bomb hits Vegeta hard', TRIES,
                                lambda n: throw_bomb(p, cast.VEGETA), 'throws'))
    p.win(cast.VEGETA, 'Goku can beat Vegeta', MANY_TRIES)
    p.press_until(lambda: p.flag(flags.VEGETA_BEATEN), 'the last attack')
    p.press_until(lambda: p.find(cast.CLASH[0]), 'the two beams')
    p.press_until(lambda: p.flag(flags.BEAMS_MET), 'the change')
    e.run(200)
    e.capture('saiyans-ape')
    p.press_until(lambda: p.flag(flags.APE_TALKED), "the Great Ape's words")
    aside(p, hear_ape)
    p.spend_points()
    print('Before the Great Ape:', report(p))
    p.win(cast.GREAT_APE, 'Goku can beat the Great Ape', MANY_TRIES)
    p.press_until(lambda: p.flag(flags.TAIL_CUT), 'the tail')
    e.run(200)
    p.press_until(lambda: p.flag(flags.GOHAN_CHANGED), "Gohan's change")
    e.run(260)
    e.capture('saiyans-gohan-ape')
    p.press_until(lambda: p.flag(flags.GOHAN_BACK), "Gohan's own tail")
    e.run(200)
    e.capture('saiyans-mercy')
    p.press_until(lambda: p.flag(flags.SPARED), 'mercy')
    p.press_until(lambda: p.flag(flags.VEGETA_GONE), 'the end')
    e.capture('saiyans-end')
    p.press_until(lambda: p.here() == atlas.INFIRMARY, 'the hospital')
    e.run(200)
    e.capture('saiyans-hospital')
    p.press_until(lambda: p.here() == atlas.LAB, 'the next chapter')
    print('At the end:', report(p))
    print('Review local/saiyans-*.png')
    return p


if __name__ == '__main__':
    play(*read_build())
