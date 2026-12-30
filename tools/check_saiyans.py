"""Play build/start.gba from New Game to Vegeta's escape with a scripted player.

It plays the earlier chapters first, so Goku has the health, stats and experience he earned.
Pass a libretro mGBA core to override the default. Captures go to local/saiyans-*.png for visual
review.
"""
import argparse
from hashlib import sha256
from pathlib import Path

import cast
import check_otherworld
import otherworld
import saiyans as chapter
from check_otherworld import leave, report, survive
from emulator import CORE, check, root
from script import DANGER

PADS = {otherworld.WASTES: (235, 222), chapter.CAMP: (60, 110)}
TRIES = 6  # Fights with each Saiyan. At least half should be won.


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
        survive(p, f'place {n + 1}')
        e.capture(f'saiyans-path-{n + 1}')
        if places[n] in PADS:
            p.use_pad(*PADS[places[n]])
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
    p.win(cast.VEGETA, 'Goku can beat Vegeta', TRIES)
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
    p.free()
    e.capture('saiyans-end')
    print('At the end:', report(p))
    print('Review local/saiyans-*.png')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('rom', nargs='?', default=root / 'build/start.gba')
    parser.add_argument('--core', default=CORE)
    args = parser.parse_args()
    raw = Path(args.rom).read_bytes()
    print(args.rom, sha256(raw).hexdigest())
    play(args.core, raw)
