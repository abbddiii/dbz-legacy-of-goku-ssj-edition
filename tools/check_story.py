"""Play build/start.gba from New Game to the Other World with a scripted player.

Pass a libretro mGBA core to override the default. Captures go to local/story-*.png for
visual review.
"""
import heapq
import math
import struct

import cast
import story
from art import FIRST_SPRITE, SPRITES
from emulator import A, DOWN, GOKU, LEFT, MAP, RIGHT, SAVE, START, UP, check, open_slot, read_build
from places import ENEMY, GRAPHICS, PEOPLE, PEOPLE_COUNT, find_map
from rom import Image
from script import DANGER
from tools.webfoot.formats import map_collision

WORK_RAM, WORK_RAM_SIZE = 0x02000000, 0x40000
# Fields of a live character: its sprite, its position and, for an enemy, its health.
SPRITE, PLACE, ENEMY_HEALTH = 0x58, 0x1A0, 0x28C
# The song now playing, as a pointer into the song table.
SONG, SONGS, SONG_SIZE = 0x030038B0, 0x083BB78C, 20
HEALTH, EXPERIENCE, STATS, POINTS = GOKU + 0x16, GOKU + 0x24, GOKU + 0x28, GOKU + 0x2C

TRIES = 8  # Fights with someone strong. At least half should be won.


class Player:
    """Plays by the controls alone."""

    def __init__(self, core, raw):
        self.stuck = 0
        self.image, self.e, self.grids = Image(raw), open_slot(core, raw), {}

    def flag(self, n):
        return bool(self.e.read(SAVE + 0x55 + (n >> 3), 1)[0] >> (n & 7) & 1)

    def here(self):
        return tuple(self.e.read(MAP, 2))

    def health(self):
        return struct.unpack('<h', self.e.read(HEALTH, 2))[0]

    def song(self):
        return (self.e.word(SONG) - SONGS)//SONG_SIZE

    def find(self, who, standing=False):
        """Positions of everyone with this look, or only of enemies that are not beaten."""
        look = self.image.word(self.image.follow(SPRITES) + 4*(who.sprite - FIRST_SPRITE))
        memory, wanted = self.e.read(WORK_RAM, WORK_RAM_SIZE), struct.pack('<I', look)
        at, found = memory.find(wanted), []
        while at >= 0:
            if at % 4 == 0 and SPRITE <= at < WORK_RAM_SIZE - ENEMY_HEALTH:
                x, y = struct.unpack_from('<II', memory, at - SPRITE + PLACE)
                health = struct.unpack_from('<I', memory, at - SPRITE + ENEMY_HEALTH)[0]
                if 0 < x >> 8 < 1024 and 0 < y >> 8 < 1024 and (health or not standing):
                    found.append((x >> 8, y >> 8))
            at = memory.find(wanted, at + 1)
        return found

    def nearest(self, who):
        x, y = self.e.position()
        return min(self.find(who), key=lambda spot: abs(spot[0] - x) + abs(spot[1] - y))

    def open(self, x, y):
        grid = self.grids.get(self.here())
        if grid is None:
            graphics = self.image.word(self.image.follow(
                find_map(self.image, self.here()) + GRAPHICS))
            grid = map_collision.read_grid(bytes(self.image.data), graphics,
                                           map_collision.WALK).grid
            self.grids[self.here()] = grid
        return 0 <= x < 256 and 0 <= y < 256 and map_collision.walkable(grid, x, y)

    def route(self, x, y, around=None, tight=()):
        """Shortest route in map cells that keeps away from walls, one person and tight cells.

        Empty if there is no way.
        """
        start, goal = tuple(n//8 for n in self.e.position()), (x//8, y//8)
        queue, back, cost = [(0, start)], {start: None}, {start: 0}
        while queue:
            so_far, cell = heapq.heappop(queue)
            if cell == goal:
                route = [cell]
                while cell := back[cell]:
                    route.append(cell)
                return route[::-1]
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                near = cell[0] + dx, cell[1] + dy
                if near != goal and not self.open(*near):
                    continue
                walls = sum(not self.open(near[0] + i, near[1] + j)
                            for i in (-1, 0, 1) for j in (-1, 0, 1))
                step = 1 + 6*walls
                if near in tight or around and math.dist(
                        (near[0]*8 + 4, near[1]*8 + 4), around) < 24:
                    step += 100
                if so_far + step < cost.get(near, 1 << 30):
                    cost[near], back[near] = so_far + step, cell
                    heapq.heappush(queue, (cost[near], near))
        return []

    def toward(self, column, row):
        """The key that leads to the middle of a map cell."""
        dx, dy = (n*8 + 4 - at for n, at in zip((column, row), self.e.position()))
        return (RIGHT if dx > 0 else LEFT) if abs(dx) > 2 else DOWN if dy > 0 else UP

    def go(self, x, y, frames=4000, around=None):
        """Walk to a point, or until an exit leads elsewhere."""
        start, stuck, route, tight = self.here(), 0, [], set()
        while self.here() == start and frames > 0:
            cell = tuple(n//8 for n in self.e.position())
            if route[:1] != [cell]:
                route = self.route(x, y, around, tight)
                if not route:
                    raise SystemExit(f'No way from {self.e.position()} to {x, y} on {start}')
            if len(route) < 2:
                break
            before = self.e.position()
            key = self.toward(*route[1])
            if stuck:  # A wall can keep Goku off the middle of a cell, so just go on.
                step = route[1][0] - cell[0], route[1][1] - cell[1]
                key = {(1, 0): RIGHT, (-1, 0): LEFT, (0, 1): DOWN, (0, -1): UP}[step]
            self.e.run(2, key)
            frames -= 2
            stuck = 0 if self.e.position() != before else stuck + 1
            if stuck > 8:  # Goku is wider than a cell, so look for another way.
                tight.add(route[1])
                self.e.run(8, (LEFT, RIGHT, UP, DOWN)[frames//2 % 4])
                route = []
                frames, stuck = frames - 8, 0
        if frames <= 0:
            raise SystemExit(f'Stuck at {self.e.position()} on {start}')
        self.e.run(120)

    def close_in(self, x, y, reach=20, any_side=True):
        """Take one step toward a point. True once beside it and facing it."""
        here = self.e.position()
        dx, dy = x - here[0], y - here[1]
        sideways, along = (RIGHT if dx > 0 else LEFT), (DOWN if dy > 0 else UP)
        if abs(dy) <= 8 and abs(dx) <= reach:
            self.e.run(2, sideways)
            return True
        if any_side and abs(dx) <= 8 and abs(dy) <= reach + 12:
            self.e.run(2, along)
            return True
        self.e.run(3, along if abs(dy) > 8 else sideways)
        if self.e.position() == here:  # Caught on a corner.
            self.e.run(3, sideways if abs(dy) > 8 else along)
        return False

    def step_back(self, here):
        """Leave an enemy's spot, where blows miss, toward open ground."""
        right = self.open(here[0]//8 + 3, here[1]//8)
        self.e.run(12, RIGHT if right else LEFT)

    def talk(self, who, done):
        """Walk up to someone and press A until the story moves on."""
        for step in range(600):
            if step % 100 == 99:  # Someone else was in the way, and is talking.
                self.free()
            if self.close_in(*self.nearest(who)):
                for _ in range(16):
                    self.e.tap(A, 30)
                    if done():
                        return
        raise SystemExit(f'Talking to {who} changed nothing')

    def press_until(self, done, what, presses=200):
        for _ in range(presses):
            if done():
                return
            self.e.tap(A, 30)
        raise SystemExit(f'Never happened: {what}')

    def free(self):
        """Close any open conversation."""
        for _ in range(40):
            for key in (DOWN, UP):
                before = self.e.position()
                self.e.run(12, key)
                self.e.run(2)
                if self.e.position() != before:
                    return
            self.e.tap(A, 30)
        raise SystemExit('A conversation never ended')

    def attack(self, enemies):
        """Take one step in a fight with the nearest of these enemies.

        Return where it is if there is no way to it.
        """
        here = self.e.position()
        x, y = min(enemies, key=lambda p: abs(p[0]-here[0]) + abs(p[1]-here[1]))
        dx, dy = abs(x - here[0]), abs(y - here[1])
        if dx < 10 and dy < 14:
            self.step_back(here)
        elif dx + dy > 40 and self.open(x//8, y//8):
            route = self.route(x, y)
            if not route:
                return x, y
            self.e.run(3, self.toward(*route[1]))
        # Blows land best from the side.
        elif self.close_in(x, y, any_side=False):
            self.e.tap(A, 14)
            self.stuck = 0
        self.stuck = self.stuck + 1 if self.e.position() == here else 0
        if self.stuck > 8:  # A wall is in the way, so come from somewhere else.
            self.e.run(30, (LEFT, DOWN, RIGHT, UP)[self.e.frame % 4])
            self.stuck = 0

    def fight(self, who, frames=12000):
        """Punch the nearest enemy of this kind until one falls or Goku does."""
        end, count, before = self.e.frame + frames, len(self.find(who)), self.e.word(EXPERIENCE)
        while self.e.frame < end:
            enemies = self.find(who)
            # A beaten enemy can stay in memory for a while.
            if len(enemies) < count or self.e.word(EXPERIENCE) > before:
                return True
            if self.health() <= 0:
                return False
            self.attack(enemies)
        raise SystemExit(f'No end to the fight with {who}')

    def win(self, who, name, tries=TRIES):
        """Fight the same enemy several times, and go on from a fight Goku won."""
        start, wins = self.e.state(), []
        for n in range(tries):  # Moving at different times makes for different fights.
            self.e.restore(start)
            self.e.run(200 + 37*n, *((), (LEFT,), (DOWN,), (UP,))[n % 4])
            if self.fight(who):
                wins.append(self.e.state())
        check(name, 2*len(wins) >= tries, f'{len(wins)} of {tries} fights')
        self.e.restore(wins[-1])

    def enemies(self):
        """The looks of the enemies this map starts with."""
        at, found = find_map(self.image, self.here()), set()
        for i in range(self.image.data[at + PEOPLE_COUNT]):
            record = self.image.follow(self.image.follow(at + PEOPLE) + 4*i)
            if self.image.word(record) == ENEMY:
                found.add(cast.Look(self.image.word(record + 16), 0))
        return found

    def clear_map(self, frames=3000):
        """Fight whoever can be reached here. False if Goku falls."""
        place, end, unreachable = self.here(), self.e.frame + frames, set()

        def standing():  # Near the edge of the map, a blow could push Goku through an exit.
            return [spot for who in self.enemies() for spot in self.find(who, standing=True)
                    if spot not in unreachable and min(spot) > 48]

        while (self.e.frame < end and self.here() == place and self.health() > 0
               and (near := standing())):
            before = self.e.word(EXPERIENCE)
            unreachable.add(self.attack(near))
            if self.e.word(EXPERIENCE) > before:
                self.e.run(60)
                self.free()
        self.e.run(150)
        if self.health() > 0:  # A blow struck on a save pad opens its menu.
            self.free()
        return self.health() > 0

    def spend_points(self):
        """Raise strength as far as the level allows, then endurance, then power."""
        if points := self.e.read(POINTS, 1)[0]:
            self.e.tap(START)
            self.e.tap(A, 20)
            for moves in ((), (DOWN, DOWN), (UP,)):
                for key in (*moves, *(RIGHT,)*points):
                    self.e.tap(key, 5)
            self.e.tap(A, 20)
            self.e.tap(START, 120)

    def use_pad(self, x, y):
        """Save on a pad, which also restores health."""
        self.go(x, y)
        self.e.tap(A, 30)
        self.e.run(240)
        self.e.tap(A)
        self.e.run(40, UP)


def play(core, raw):
    p = Player(core, raw)
    e = p.e
    check('new game starts on the island', p.here() == story.ISLAND)
    p.talk(cast.BULMA, lambda: p.flag(story.MET_BULMA))
    p.free()
    p.talk(cast.GOHAN, lambda: p.flag(story.MET_GOHAN))
    p.free()
    check('nothing lands early', not p.flag(story.RADITZ_LANDED))
    p.talk(cast.KRILLIN, lambda: p.flag(story.RADITZ_LANDED))
    island_song, scene_songs = p.song(), set()
    p.press_until(lambda: scene_songs.add(p.song()) or p.flag(story.GOHAN_TAKEN),
                  'Raditz takes Gohan')
    e.run(200)
    check('Raditz brings his own song, and it ends when he leaves',
          DANGER in scene_songs and p.song() == island_song != DANGER, scene_songs)
    check('Gohan and Raditz are gone', not p.find(cast.GOHAN) and not p.find(cast.RADITZ))
    check('Piccolo is here', len(p.find(cast.PICCOLO)) == 1)
    p.press_until(lambda: p.flag(story.TRUCE), 'the truce')
    p.free()
    e.capture('story-truce')
    p.talk(cast.PICCOLO, lambda: p.here() == story.HOME)
    check('Nimbus reaches home', p.here() == story.HOME)
    e.run(150)
    p.go(288, 280)
    p.talk(cast.CHICHI, lambda: p.flag(story.LEFT_HOME))
    p.free()
    e.capture('story-home')

    p.go(248, 460)
    check('the bridge leads to the woods', p.here() == story.WOODS[0], p.here())
    paths = (460, 220), (204, 8), (300, 56), (176, 148), (220, 120), (220, 376)
    after = story.WOODS[1:] + [story.CRATER]
    while p.here() != story.CRATER:
        n = story.WOODS.index(p.here())
        check(f'Goku survives clearing {n + 1}', p.clear_map(),
              f'health {p.health()}, experience {e.word(EXPERIENCE)}')
        if p.here() == story.WOODS[n]:  # A blow can push him back through an exit.
            p.spend_points()
            p.go(*paths[n])
            check(f'clearing {n + 1} leads on', p.here() == after[n], p.here())

    p.press_until(lambda: p.flag(story.FOUND_RADITZ), 'meeting Raditz')
    e.capture('story-raditz')
    stats = list(e.read(STATS, 3))
    print('Goku meets Raditz with health', p.health(), 'stats', stats, 'experience',
          e.word(EXPERIENCE))
    p.win(cast.RADITZ, 'a player who fought through the woods can beat Raditz')
    beam = set()
    p.press_until(lambda: beam.update(p.find(cast.BEAM)) or p.flag(story.RADITZ_DEAD),
                  'the last blow')
    check('the Special Beam Cannon is fired', len(beam) > 1, sorted(beam))
    e.run(200)
    e.capture('story-farewell')
    p.press_until(lambda: p.here() == story.OFFICE, 'the Other World')
    check('Goku has a halo', e.read(GOKU + 0x14, 1) == b'\2')
    p.press_until(lambda: p.flag(story.MET_YEMMA), 'meeting King Yemma')
    p.free()
    p.go(232, 372)
    e.capture('story-yemma')
    print('Review local/story-*.png')
    return p


if __name__ == '__main__':
    play(*read_build())
