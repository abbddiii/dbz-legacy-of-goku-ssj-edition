"""Play build/start.gba from New Game to Kami's Lookout with a scripted player.

It plays the Raditz chapter first, so Goku arrives with the health, stats and experience he
earned. Pass a libretro mGBA core to override the default. Captures go to local/otherworld-*.png
for visual review.
"""
import math

import cast
import check_story
import otherworld as chapter
import sidequests as quests
from check_story import EXPERIENCE, HEALTH, POINTS, STATS
from emulator import A, B, DOWN, GOKU, LEFT, UP, check, read_build
from kaioken import RED_GOKU
from script import BROTHERS, DUEL, KAIOKEN, KAMEHAMEHA, SENZU_BEAN, SPIRIT_BOMB

LOOK = GOKU + 0x14


def leave(p, exit, wanted, around=None):
    p.go(*exit, around=around)
    check(f'the way leads to {wanted}', p.here() == wanted, p.here())


def step_into(p, spot, key, flag, name):
    """Walk to the edge of a scene, step into it and read until its flag goes up."""
    p.go(*spot)
    p.e.run(40, key)
    p.e.run(20)
    p.e.capture(f'otherworld-{name}')
    p.press_until(lambda: p.flag(flag), name)


def beat_all(p, back=None):
    """Beat everyone on a map. `back` returns to it where no exit leads there.

    Return whether Goku did, and whom he left standing.
    """
    place, left = p.here(), []
    for _ in range(5):
        if not p.clear_map():
            break
        if p.here() != place:  # A blow pushed him through an exit.
            back() if back else p.go_back(place)
        elif not (left := [spot for spot in p.targets() if p.route(*spot)]):
            break
    return p.health() > 0 and p.here() == place and not left, left


def survive(p, name, back=None):
    done, left = beat_all(p, back)
    check(f'Goku survives {name}', done,
          f'{report(p)}, left standing: {left}' if left else report(p))
    p.spend_points()


def report(p):
    most = int.from_bytes(p.e.read(HEALTH + 2, 2), 'little')
    return (f'health {p.health()} of {most}, stats {list(p.e.read(STATS, 3))}, '
            f'experience {p.e.word(EXPERIENCE)}')


def rematch(p):
    """Rest on the save pad in the grove, as a hurt player would, then meet Raditz."""
    leave(p, (360, 308), chapter.GROVE)
    quiet = p.song()
    check('Raditz lets Goku save first', not p.flag(chapter.FOUND_BROTHER))
    p.use_pad(144, 88)
    p.free()
    step_into(p, (130, 136), DOWN, chapter.FOUND_BROTHER, 'finding Raditz')
    p.free()
    p.look_on('otherworld-raditz', BROTHERS)
    p.win(cast.RADITZ, 'Goku can beat Raditz alone', tries=4)
    p.press_until(lambda: p.flag(chapter.BEAT_BROTHER), 'beating Raditz')
    points = p.e.read(POINTS, 1)[0]
    p.press_until(lambda: p.flag(chapter.REMATCH_OVER), 'the talk after the fight')
    check('the rematch gives stat points',
          p.e.read(POINTS, 1)[0] == points + chapter.REMATCH, report(p))
    p.free()
    check('the song ends with the rematch', p.song() == quiet, p.song())
    p.e.capture('otherworld-rematch')
    p.spend_points()
    leave(p, (16, 80), chapter.ORCHARD)


def dance(p):
    """Say yes to Princess Snake, and beat her."""
    quiet = p.song()
    x, y = p.find(cast.PRINCESS_SNAKE)[0]
    p.go(x, y + 28)
    p.e.run(20, UP)
    p.press_until(lambda: p.flag(quests.DANCED), 'the dance')
    p.free()
    p.look_on('otherworld-snake-fight', DUEL)
    p.win(cast.PRINCESS_SNAKE, 'Goku can beat Princess Snake', tries=4)
    points = p.e.read(POINTS, 1)[0]
    p.press_until(lambda: p.flag(quests.SNAKE_OVER), 'the talk after the dance')
    p.e.run(200)
    check('the song ends with the dance', p.song() == quiet, p.song())
    p.e.capture('otherworld-snake')
    p.free()
    check('Princess Snake gives a stat point', p.e.read(POINTS, 1)[0] == points + 1, report(p))


def lost_spirits(p):
    """Search the dead end above the landing, and lead each spirit back to the attendant."""
    ways, back = [(80, 4), (100, 4), (100, 4)], [(148, 236), (48, 316), (176, 316)]
    paths = [chapter.LANDING, *chapter.SIDE_PATHS]
    p.talk(cast.ATTENDANT, lambda: p.flag(quests.ASKED_FOR_SPIRITS))
    p.free()
    for n, found in enumerate(quests.SPIRITS):
        for way, key in zip(ways, paths[1:n+2]):
            leave(p, way, key)
            p.repeat('Goku survives the side path', 4, lambda n: beat_all(p)[0])
            p.spend_points()
            if key == paths[2]:
                p.use_pad(128, 172)
        p.talk(cast.SPIRIT, lambda: p.flag(quests.LED[n]))
        p.free()
        for way, key in zip(back[n::-1], paths[n::-1]):
            leave(p, way, key)
            check('no zombie comes near the spirit', not p.find(chapter.ZOMBIE[1], standing=True))
        near = min(math.dist(spot, p.e.position()) for spot in p.find(cast.SPIRIT))
        check('the spirit follows Goku', near < 40, near)
        p.e.capture('otherworld-spirit')
        points = p.e.read(POINTS, 1)[0]
        p.talk(cast.ATTENDANT, lambda: p.flag(found))
        p.press_until(lambda: len(p.find(cast.SPIRIT)) == n + 1, 'the spirit gets back in line')
        p.free()
    check('the attendant gives stat points', p.e.read(POINTS, 1)[0] == points + 2, report(p))


def ask_too_early(p):
    """Go straight on without helping anyone. Goz won't race, and the barrier holds."""
    leave(p, (322, 8), chapter.BEND, around=p.find(cast.MEZ)[0])
    x, y = p.find(cast.GOZ)[0]
    p.go(x, y + 28)
    p.talk(cast.GOZ, p.reading)
    p.free()
    check('Goz has no time yet', p.find(cast.GOZ) and not p.flag(chapter.GOZ_LEFT_BEND))
    leave(p, (300, 100), chapter.LEDGE)
    beat_all(p)
    leave(p, (190, 8), chapter.LAKE)
    check('nobody waits by the lake', not p.find(cast.GOZ))
    leave(p, (4, 200), chapter.SHORE)
    beat_all(p)
    leave(p, (300, 60), chapter.ORCHARD)
    p.go(456, 300)
    p.e.capture('otherworld-barrier')
    for _ in range(4):
        p.e.run(30, UP)
        p.e.tap(A, 30)
    check('the barrier keeps Goku from the fruit', p.reading() and not p.flag(chapter.PICKED_FRUIT),
          p.e.position())
    p.free()


def eat_bean(p):
    """Eat a Senzu Bean from the bag, and have Korin give Goku another."""
    p.talk(cast.KORIN, lambda: True)
    p.free()
    check('Korin gives one bean at a time', p.holds(SENZU_BEAN) == 1, p.holds(SENZU_BEAN))
    p.e.write(HEALTH, bytes([20, 0]))
    p.use_item(SENZU_BEAN)
    check('a bean from the bag fills his health',
          p.e.read(HEALTH, 2) == p.e.read(HEALTH + 2, 2) and not p.holds(SENZU_BEAN), report(p))
    p.talk(cast.KORIN, lambda: p.holds(SENZU_BEAN))
    p.free()


def aside(p, quest):
    """Play a side quest, then go on as if Goku had walked past it, so that the chapter is
    checked without its rewards."""
    start = p.e.state()
    quest(p)
    p.e.restore(start)


def lunch(p):
    """Eat at King Kai's table. Goku comes in hungry, so his health is lowered first."""
    leave(p, (306, 192), chapter.ROOM)
    p.e.write(HEALTH, bytes([20, 0]))
    p.e.run(20, UP)
    p.press_until(lambda: p.health() > 20, 'eating lunch')
    p.free()
    check('lunch fills his health', p.e.read(HEALTH, 2) == p.e.read(HEALTH + 2, 2), report(p))
    p.e.capture('otherworld-house')
    leave(p, (124, 148), chapter.PLANET)


REST = 1000  # Frames. After one transformation Goku can't start another for 15 seconds.


def kaioken(p):
    """Hold B to use the Kaio-ken, and wait until he could do it again."""
    e = p.e

    def look():
        return e.read(LOOK, 1)[0]

    check('Goku knows the Kaio-ken', KAIOKEN in p.skills(), p.skills())
    p.choose(KAIOKEN)
    e.run(60, B)
    e.capture('otherworld-gathering')
    e.run(90, B)
    e.run(40)
    e.capture('otherworld-kaioken')
    check('holding B turns Goku red', look() == RED_GOKU, look())
    for seconds in range(1, 61):
        e.run(60)
        if look() != RED_GOKU:
            break
    check('the Kaio-ken runs out', look() == 0, f'after {seconds} seconds')
    e.run(REST)
    check('Goku can walk on', p.can_walk())


def play(core, raw):
    p = check_story.play(core, raw)
    e = p.e
    print('Goku comes to the Other World with', report(p))
    p.spend_points()

    def meet(who, flag, name=None):
        x, y = p.find(who)[0]
        p.go(x, y + 32, around=(x, y))
        p.talk(who, lambda: p.flag(flag))
        if name:
            e.capture(f'otherworld-{name}')

    leave(p, (232, 464), (1, 5))
    leave(p, (344, 308), (1, 2))
    leave(p, (4, 156), chapter.SNAKE_WAY)
    aside(p, dance)
    step_into(p, (180, 172), LEFT, chapter.LONG_WALK, 'road')
    e.run(200)
    check('the road repeats', p.here() == chapter.SNAKE_WAY and e.position()[0] > 800)
    step_into(p, (180, 172), LEFT, chapter.LANDED, 'fall')
    p.free()
    check('Goku is in HFIL', p.here() == chapter.LANDING, p.here())

    meet(cast.MEZ, chapter.MET_MEZ, 'mez')
    p.free()
    aside(p, ask_too_early)
    lost_spirits(p)
    p.use_pad(116, 250)
    p.free()
    leave(p, (322, 8), chapter.BEND, around=p.find(cast.MEZ)[0])
    meet(cast.GOZ, chapter.GOZ_LEFT_BEND, 'goz')
    p.free()
    check('Goz runs off', not p.find(cast.GOZ))
    leave(p, (300, 100), chapter.LEDGE)
    survive(p, 'the ledge')
    meet(cast.GOZ, chapter.GOZ_LEFT_LEDGE)
    p.free()
    check('Goz runs off again', not p.find(cast.GOZ))
    leave(p, (190, 8), chapter.LAKE)
    meet(cast.GOZ, chapter.CAUGHT_GOZ, 'caught')
    p.free()
    check('Goz sits down', p.find(cast.GOZ))
    leave(p, (4, 200), chapter.SHORE, around=p.find(cast.GOZ)[0])
    survive(p, 'the shore')
    leave(p, (300, 60), chapter.ORCHARD)
    rematch(p)
    check('the barrier is gone', not p.find(cast.BARRIER))
    p.go(455, 280)
    e.run(20, UP)
    p.press_until(lambda: p.flag(chapter.PICKED_FRUIT), 'taking the fruit')
    e.run(200)
    e.capture('otherworld-fruit')
    p.press_until(lambda: p.here() == chapter.PLANET, 'the crack to King Kai')
    e.run(200)

    points = e.read(POINTS, 1)[0]
    meet(cast.KING_KAI, chapter.MET_KAI, 'kai')
    p.free()
    lunch(p)
    for flag in chapter.BUBBLES_RAN:
        meet(cast.BUBBLES, flag, 'bubbles')
        p.free()
    check('Bubbles is caught', not p.find(cast.BUBBLES))
    meet(cast.KING_KAI, chapter.GREGORY_STARTED)
    p.free()
    for flag in chapter.GREGORY_RAN:
        meet(cast.GREGORY, flag, 'gregory')
        p.free()
    meet(cast.KING_KAI, chapter.TRAINED, 'trained')
    check('King Kai teaches his attacks',
          p.skills()[1:] == [KAMEHAMEHA, KAIOKEN, SPIRIT_BOMB], p.skills())
    check('Goku has stat points to spend', e.read(POINTS, 1)[0] == points + chapter.TRAINING)
    p.press_until(lambda: p.flag(chapter.HOME), "Kami's welcome")
    p.free()
    check('Goku is on the Lookout', p.here() == chapter.LOOKOUT, p.here())
    check('he is alive again', e.read(LOOK, 1) == b'\0')
    e.capture('otherworld-home')
    e.write(HEALTH, bytes([20, 0]))
    p.talk(cast.KORIN, lambda: p.health() > 20)
    p.free()
    check("Korin's Senzu Bean fills his health", e.read(HEALTH, 2) == e.read(HEALTH + 2, 2))
    aside(p, eat_bean)
    aside(p, kaioken)
    print('Review local/otherworld-*.png')
    return p


if __name__ == '__main__':
    play(*read_build())
