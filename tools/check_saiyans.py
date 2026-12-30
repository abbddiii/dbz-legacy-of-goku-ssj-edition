"""Play build/start.gba from New Game to Vegeta's escape with a scripted player.

It plays the earlier chapters first, so Goku has the health, stats and experience he earned.
Pass a libretro mGBA core to override the default. Captures go to local/saiyans-*.png for visual
review.
"""
import math

import cast
import check_otherworld
import namek
import otherworld
import saiyans as chapter
from check_otherworld import aside, leave, report, survive
from check_story import MANY_TRIES, SKILLS
from emulator import SAVE, check, read_build
from script import DANGER, KAIOKEN

PADS = {otherworld.WASTES: (235, 222), chapter.CAMP: (60, 110)}
TRIES = 6  # Fights with Nappa and the Great Ape. At least half should be won.


def meet(p, who):
    """Walk up to the nearest enemy of a kind."""
    for _ in range(300):
        enemies = p.find(who, standing=True)
        if min(math.dist(at, p.e.position()) for at in enemies) < 50:
            return
        p.attack(enemies)
    raise SystemExit('No enemy came near Goku')


def older_save(p):
    """Use a save pad with a Goku who trained before King Kai taught the Kaio-ken."""
    at, flag = SAVE + 0x55 + (otherworld.TAUGHT_KAIOKEN >> 3), otherworld.TAUGHT_KAIOKEN & 7
    p.e.write(at, bytes([p.e.read(at, 1)[0] & ~(1 << flag)]))
    skills = [skill for skill in p.skills() if skill != KAIOKEN]
    p.e.write(SKILLS, bytes([len(skills), *skills]))
    for _ in range(2):
        p.use_pad(*PADS[otherworld.WASTES])
        p.free()
    check('a save pad teaches the Kaio-ken once', p.skills() == [*skills, KAIOKEN], p.skills())


def play(core, raw):
    p = check_otherworld.play(core, raw)
    e = p.e
    p.spend_points()
    print('Goku leaves the Lookout with', report(p))
    p.go(300, 408, around=p.find(cast.KAMI)[0])
    p.talk(cast.KAMI, lambda: p.here() == otherworld.WASTES)
    p.press_until(lambda: p.flag(chapter.LANDED), 'landing')
    p.free()
    e.capture('saiyans-landing')

    ways = (60, 8), (140, 8), (620, 140), (380, 8), (4, 228), (104, 8)
    places = [otherworld.WASTES, *chapter.PATH, chapter.CAMP, chapter.FIELD]
    for n, way in enumerate(ways):
        if places[n] == chapter.PATH[0]:
            meet(p, cast.SAIBAMAN)
            e.capture('saiyans-saibaman')
        survive(p, f'place {n + 1}')
        e.capture(f'saiyans-path-{n + 1}')
        if places[n] in PADS:
            p.use_pad(*PADS[places[n]])
        if n == 0:
            aside(p, older_save)
        leave(p, way, places[n + 1])

    p.press_until(lambda: p.flag(chapter.FOUND_SAIYANS), 'meeting the Saiyans')
    e.run(200)
    e.capture('saiyans-nappa')
    check('the fight has its own song', p.song() == chapter.DUEL, p.song())
    p.win(cast.NAPPA, 'Goku can beat Nappa', TRIES)
    p.press_until(lambda: p.flag(chapter.NAPPA_DEAD), "Nappa's end")
    e.run(200)
    p.free()
    p.spend_points()
    p.talk(cast.VEGETA, lambda: p.flag(chapter.CHALLENGED))
    e.run(200)
    print('Before Vegeta:', report(p))
    e.capture('saiyans-vegeta')
    p.win(cast.VEGETA, 'Goku can beat Vegeta', MANY_TRIES)
    p.press_until(lambda: p.flag(chapter.VEGETA_BEATEN), 'the change')
    e.run(200)
    e.capture('saiyans-ape')
    check('the Great Ape has his own song', p.song() == DANGER, p.song())
    p.free()
    p.spend_points()
    print('Before the Great Ape:', report(p))
    p.win(cast.GREAT_APE, 'Goku can beat the Great Ape', TRIES)
    p.press_until(lambda: p.flag(chapter.TAIL_CUT), 'the tail')
    e.run(200)
    e.capture('saiyans-mercy')
    p.press_until(lambda: p.flag(chapter.SPARED), 'mercy')
    p.press_until(lambda: p.flag(chapter.ENDED), 'the end')
    e.capture('saiyans-end')
    p.press_until(lambda: p.here() == namek.LAB, 'the next chapter')
    print('At the end:', report(p))
    print('Review local/saiyans-*.png')
    return p


if __name__ == '__main__':
    play(*read_build())
