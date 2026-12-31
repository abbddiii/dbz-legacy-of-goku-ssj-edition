"""Play the World Tournament of build/start.gba with a scripted player, from after the ending.

It starts from every save in local/old-saves that was made after the ending, see check_saves.py.
With none, it plays the whole story first. Captures go to local/tournament-*.png for visual review.
"""
import cast
import check_frieza
import flags
import tournament as chapter
from atlas import (ANNOUNCERS_HOME, ARENA, CAFE, COURTYARD, GROUNDS, HOME, INFIRMARY, ISLAND,
                   LOOKOUT, STREET, TOURNAMENT_LANDING, TOWN, WAITING_ROOM)
from check_north_road import TO_STREET, visit
from check_otherworld import leave, report
from emulator import UP, check, read_build
from music import CHAMPION, TOURNAMENT
from player import HEALTH, POINTS, TRIES, Player
from rom import root

ROUNDS = (cast.CONTESTANT, TOURNAMENT), (cast.NINJA, TOURNAMENT), (cast.PICCOLO, CHAMPION)


def hear_news(p):
    if p.here() == HOME:
        check_frieza.fly(p, LOOKOUT)
    check_frieza.fly(p, HOME)
    check('Chi-Chi has news about a tournament', p.flag(flags.HEARD_OF_TOURNAMENT))
    check('the journal names it', any('World Tournament' in goal for goal in p.goals()[0]))


def go_to_town(p):
    check_frieza.fly(p, LOOKOUT)
    x, y = p.find(cast.POPO)[0]
    p.go(x, y + 28)
    p.talk(cast.POPO, lambda: p.here() == TOWN)
    p.free()


def take_plane(p):
    leave(p, TO_STREET, STREET)
    leave(p, (436, 64), CAFE)
    leave(p, (294, 196), ANNOUNCERS_HOME)
    visit(p, cast.ANNOUNCER, lambda: p.here() == TOURNAMENT_LANDING)
    p.free()
    p.e.capture('tournament-landing')


def walk_in(p):
    """Go through all the maps up to the waiting room, back out to the plane and in again."""
    p.use_pad(*chapter.PADS[TOURNAMENT_LANDING])
    leave(p, (232, 4), GROUNDS)
    p.e.write(HEALTH, bytes([20, 0]))
    p.go(276, 592)
    p.e.run(4, UP)
    p.press_until(lambda: p.health() > 20, 'the free food', 20)
    p.free()
    way = (((232, 36), COURTYARD), ((232, 68), INFIRMARY),
           ((48, 148), WAITING_ROOM))
    back = (((356, 64), INFIRMARY), ((388, 148), COURTYARD),
            ((232, 230), GROUNDS), ((232, 780), TOURNAMENT_LANDING),
            ((232, 4), GROUNDS))
    for spot, place in (*way, *back, *way):
        p.e.capture(f'tournament-place-{p.here()[1]}')
        leave(p, spot, place)
    p.e.capture('tournament-waiting-room')


def enter(p, n):
    """Let the announcer call Goku into the arena."""
    visit(p, cast.ANNOUNCER, lambda: p.here() == ARENA)
    p.e.run(100)
    p.e.capture(f'tournament-talk-{n + 1}')
    p.press_until(lambda: p.flag(flags.ROUNDS_TALKED[n]), 'the greeting')
    p.e.run(120)  # The map loads again. He waits until Goku comes near.
    p.free()


def lose(p, core, raw):
    """Fall in the first round, and go on from the save pad."""
    enter(p, 0)
    p.go(chapter.RIVAL[0] - 32, chapter.RIVAL[1])
    p.e.write(HEALTH, bytes([1, 0]))
    for _ in range(600):
        if p.health() <= 0:
            break
        p.e.run(10)
    check('Goku can lose', p.health() <= 0)
    again = Player(core, raw, p.e.battery())
    again.free()
    check('and starts again beside the arena', again.here() == WAITING_ROOM
          and not any(map(again.flag, (*flags.ROUNDS_TALKED, *flags.ROUNDS_WON))), again.here())
    return again


def win_rounds(p, tries=TRIES):
    for n, (who, song) in enumerate(ROUNDS):
        enter(p, n)
        p.look_on(f'tournament-{n + 1}', song)
        p.win(who, f'Goku can win round {n + 1}', tries)
        print(f'After round {n + 1}:', report(p))
        p.press_until(lambda: p.flag(flags.ROUNDS_WON[n]), 'the end of the round')
        p.e.run(200)
        if n < 2:
            p.free()
            check('Goku is back in the waiting room', p.here() == WAITING_ROOM, p.here())
            p.use_pad(*chapter.PADS[WAITING_ROOM])


def take_prize(p, points):
    before = p.e.read(POINTS, 1)[0]
    p.e.capture('tournament-champion')
    p.press_until(lambda: p.here() == TOURNAMENT_LANDING, 'the end of the tournament')
    p.free()
    check(f'the champion gains {points} points', p.e.read(POINTS, 1)[0] == before + points)
    check('and another tournament can begin', p.flag(flags.WON_TOURNAMENT)
          and not any(map(p.flag, (*flags.ROUNDS_TALKED, *flags.ROUNDS_WON))))


def go_home(p):
    """Bulma stands by the plane, and calls Nimbus for him."""
    x, y = p.find(cast.BULMA)[0]
    p.go(x, y + 24)
    p.talk(cast.BULMA, lambda: p.here() == ISLAND)
    p.free()


def play(p, core, raw):
    if p.here() != TOWN:
        hear_news(p)
        go_to_town(p)
    take_plane(p)
    walk_in(p)
    p.use_pad(*chapter.PADS[WAITING_ROOM])
    p = lose(p, core, raw)
    win_rounds(p)
    take_prize(p, chapter.PRIZE)
    go_home(p)
    print('Review local/tournament-*.png')


if __name__ == '__main__':
    core, raw = read_build()
    saves = []
    for path in sorted((root/'local/old-saves').rglob('*.sav')):
        p = Player(core, raw, path.read_bytes())
        p.free()
        if p.flag(flags.STORY_OVER):
            print('From', path.parent.name, path.stem, report(p))
            saves.append(path)
            play(p, core, raw)
    if not saves:
        play(check_frieza.play(core, raw), core, raw)
