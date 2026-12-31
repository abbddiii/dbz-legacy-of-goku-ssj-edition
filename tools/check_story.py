"""Play build/start.gba from New Game to the Other World with a scripted player.

Pass a libretro mGBA core to override the default. Captures go to local/story-*.png for
visual review.
"""
import atlas
import cast
import flags
import journal
from emulator import A, GOKU, MAP, UP, check, open_slot, read_build
from music import DANGER
from player import EXPERIENCE, HEALTH, STATS, Player, story_step

TITLE_SONG = 45


def lose_once(p):
    """Fall to the first bandits, see that the title waits for the player, and go back."""
    before, place = p.e.state(), p.here()
    p.wait_for_enemy()
    p.e.place(*p.standing()[0])
    p.e.write(HEALTH, bytes((1, 0)))
    for _ in range(100):
        if p.here() != place:
            break
        p.e.run(30)
    p.press_until(lambda: p.song() == TITLE_SONG, 'the title')
    p.e.run(300)
    p.e.capture('story-lost')
    check('the title waits after a lost fight', p.song() == TITLE_SONG and not p.in_menu())
    p.e.restore(before)


def play(core, raw):
    return first_chapter(Player(core, raw))


def first_chapter(p):
    """From Kame House to King Yemma. A second run through the story goes the same way."""
    e = p.e
    check('new game starts on the island', p.here() == atlas.ISLAND)
    p.talk(cast.BULMA, lambda: p.flag(flags.MET_BULMA))
    p.free()
    p.talk(cast.GOHAN, lambda: p.flag(flags.MET_GOHAN))
    p.free()
    p.go(332, 528)  # The turtle's beach. Straight there, the sea can be in the way.
    p.talk(cast.TURTLE, p.reading)
    e.run(60)
    e.capture('story-turtle')
    p.free()
    check('nothing lands early', not p.flag(flags.RADITZ_LANDED))
    p.set_flag(flags.PROLOGUE, False)  # As in a save from before the game had first lines.
    p.talk(cast.KRILLIN, lambda: p.flag(flags.RADITZ_LANDED))
    island_song, scene_songs = p.song(), set()
    p.press_until(lambda: scene_songs.add(p.song()) or p.flag(flags.GOHAN_TAKEN),
                  'Raditz takes Gohan')
    e.run(200)
    check('Raditz brings his own song, and it ends when he leaves',
          DANGER in scene_songs and p.song() == island_song != DANGER, scene_songs)
    check('an older save skips the first lines later on', not p.flag(flags.PROLOGUE))
    p.set_flag(flags.PROLOGUE, True)
    check('Gohan and Raditz are gone', not p.find(cast.GOHAN) and not p.find(cast.RADITZ))
    check('Piccolo is here', len(p.find(cast.PICCOLO)) == 1)
    p.press_until(lambda: p.flag(flags.TRUCE), 'the truce')
    p.free()
    e.capture('story-truce')
    p.talk(cast.PICCOLO, lambda: p.here() == atlas.HOME)
    check('Nimbus reaches home', p.here() == atlas.HOME)
    e.run(150)
    p.go(288, 280)
    p.talk(cast.CHICHI, lambda: p.flag(flags.LEFT_HOME))
    p.free()
    e.capture('story-home')

    p.go(248, 436)
    p.press_until(lambda: p.flag(flags.LEARNED_TO_FLY), 'the lesson in flying')
    p.free()
    p.go(248, 460)
    check('the bridge leads to the woods', p.here() == atlas.WOODS[0], p.here())
    paths = (460, 220), (204, 8), (300, 56), (176, 148), (220, 120), (220, 376)
    after = atlas.WOODS[1:] + [atlas.RADITZ_CRATER]
    p.press_until(lambda: p.flag(flags.LEARNED_TO_FIGHT), 'the lesson in fighting')
    p.free()
    lose_once(p)
    while p.here() != atlas.RADITZ_CRATER:
        n = atlas.WOODS.index(p.here())
        check(f'Goku survives clearing {n + 1}', p.clear_map(),
              f'health {p.health()}, experience {e.word(EXPERIENCE)}')
        if p.here() == atlas.WOODS[n]:  # A blow can push him back through an exit.
            p.spend_points()
            p.go(*paths[n])
            check(f'clearing {n + 1} leads on', p.here() == after[n], p.here())

    p.press_until(lambda: p.flag(flags.FOUND_RADITZ), 'meeting Raditz')
    e.capture('story-raditz')
    stats = list(e.read(STATS, 3))
    print('Goku meets Raditz with health', p.health(), 'stats', stats, 'experience',
          e.word(EXPERIENCE))
    p.look_for_shots(cast.RADITZ)
    p.win(cast.RADITZ, 'a player who fought through the woods can beat Raditz')
    beam = set()
    p.press_until(lambda: beam.update(p.find(cast.BEAM)) or p.flag(flags.RADITZ_DEAD),
                  'the last blow')
    check('the Special Beam Cannon is fired', len(beam) > 1, sorted(beam))
    e.run(200)
    e.capture('story-farewell')
    p.press_until(lambda: p.here() == atlas.OFFICE, 'the Other World')
    check('Goku has a halo', e.read(GOKU + 0x14, 1) == b'\2')
    p.press_until(lambda: p.flag(flags.MET_YEMMA), 'meeting King Yemma')
    p.free()
    p.go(232, 372)
    e.capture('story-yemma')
    steps, now = [goal for goal, _ in journal.STORY_GOALS], story_step(p)
    check('the journal sends Goku on', p.goals() == [steps[now:now+1], steps[:now]], steps[now])
    print('Review local/story-*.png')
    return p


def save_in_office(p, core, raw):
    """Save with one of King Yemma's assistants, then load that save in a fresh emulator."""
    p.go(188, 424)
    p.e.run(20, UP)
    p.e.tap(A, 30)
    p.e.run(240)
    p.e.tap(A)
    place, goku, battery = p.e.position(), p.e.read(GOKU, 0x30), p.e.battery()
    again = open_slot(core, raw, battery=battery)
    again.capture('story-loaded')
    check("King Yemma's assistant saves the game",
          tuple(again.read(MAP, 2)) == atlas.OFFICE and again.position() == place
          and again.read(GOKU, 0x30) == goku, again.position())


if __name__ == '__main__':
    core, raw = read_build()
    save_in_office(play(core, raw), core, raw)
