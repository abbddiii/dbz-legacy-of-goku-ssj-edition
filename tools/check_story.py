"""Play build/start.gba from New Game to the Other World with a scripted player.

Pass a libretro mGBA core to override the default. Captures go to local/story-*.png for
visual review.
"""
import argparse
import heapq
import math
import struct
from hashlib import sha256
from pathlib import Path

import cast
import story
from art import FIRST_SPRITE, SPRITES
from emulator import A, CORE, DOWN, GOKU, LEFT, MAP, RIGHT, SAVE, UP, check, open_slot, root
from places import GRAPHICS, find_map
from rom import Image
from tools.webfoot.formats import map_collision

WORK_RAM, WORK_RAM_SIZE = 0x02000000, 0x40000
SPRITE, PLACE = 0x58, 0x1A0  # Fields of a live character: its sprite and its position.
HEALTH, STRENGTH = GOKU + 0x16, GOKU + 0x28
EFFECTIVE, EXPERIENCE = GOKU + 0x4C, GOKU + 0x24

# Health, strength, power, endurance and experience after fighting through the woods once.
LEVEL_4 = 142, 10, 9, 8, 330


class Player:
    def __init__(self, core, raw):
        self.image, self.e, self.grids = Image(raw), open_slot(core, raw), {}

    def flag(self, n):
        return bool(self.e.read(SAVE + 0x55 + (n >> 3), 1)[0] >> (n & 7) & 1)

    def here(self):
        return tuple(self.e.read(MAP, 2))

    def health(self):
        return struct.unpack('<h', self.e.read(HEALTH, 2))[0]

    def heal(self):
        self.e.write(HEALTH, self.e.read(HEALTH + 2, 2))

    def find(self, who):
        """Positions of every live character with this look."""
        look = self.image.word(self.image.follow(SPRITES) + 4*(who.sprite - FIRST_SPRITE))
        memory, wanted = self.e.read(WORK_RAM, WORK_RAM_SIZE), struct.pack('<I', look)
        at, found = memory.find(wanted), []
        while at >= 0:
            if at % 4 == 0 and SPRITE <= at < WORK_RAM_SIZE - PLACE:
                x, y = struct.unpack_from('<II', memory, at - SPRITE + PLACE)
                if 0 < x >> 8 < 1024 and 0 < y >> 8 < 1024:
                    found.append((x >> 8, y >> 8))
            at = memory.find(wanted, at + 1)
        return found

    def open(self, x, y):
        grid = self.grids.get(self.here())
        if grid is None:
            graphics = self.image.word(self.image.follow(
                find_map(self.image, self.here()) + GRAPHICS))
            grid = map_collision.read_grid(bytes(self.image.data), graphics,
                                           map_collision.WALK).grid
            self.grids[self.here()] = grid
        return 0 <= x < 256 and 0 <= y < 256 and map_collision.walkable(grid, x, y)

    def route(self, x, y, around=None):
        """Shortest route in map cells that keeps away from walls and from one person."""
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
                if around and math.dist((near[0]*8 + 4, near[1]*8 + 4), around) < 24:
                    step += 100
                if so_far + step < cost.get(near, 1 << 30):
                    cost[near], back[near] = so_far + step, cell
                    heapq.heappush(queue, (cost[near], near))
        raise SystemExit(f'No way from {self.e.position()} to {x, y} on {self.here()}')

    def go(self, x, y, frames=4000, around=None):
        """Walk to a point, or until an exit leads elsewhere. Enemies can't stop this player."""
        start, stuck = self.here(), 0
        while self.here() == start and frames > 0:
            route = self.route(x, y, around)
            if len(route) < 2:
                break
            before = self.e.position()
            dx, dy = (n*8 + 4 - at for n, at in zip(route[1], before))
            key = (RIGHT if dx > 0 else LEFT) if abs(dx) > 2 else DOWN if dy > 0 else UP
            self.e.run(2, key)
            frames -= 2
            stuck = 0 if self.e.position() != before else stuck + 1
            if stuck > 8:
                self.e.run(8, (LEFT, RIGHT, UP, DOWN)[frames//2 % 4])
                frames, stuck = frames - 8, 0
            self.heal()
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
        return False

    def step_back(self, here):
        """Leave an enemy's spot, where blows miss, toward open ground."""
        right = self.open(here[0]//8 + 3, here[1]//8)
        self.e.run(12, RIGHT if right else LEFT)

    def talk(self, who, done):
        """Walk up to someone and press A until the story moves on."""
        for _ in range(600):
            if self.close_in(*self.find(who)[0]):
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

    def fight(self, who, frames=12000):
        """Punch the nearest enemy of this kind until one falls or Goku does."""
        start, count = self.e.frame, len(self.find(who))
        experience = self.e.word(EXPERIENCE)
        while self.e.frame < start + frames:
            enemies = self.find(who)
            # A beaten enemy can stay in memory for a while.
            if len(enemies) < count or self.e.word(EXPERIENCE) > experience:
                return True
            if self.health() <= 0:
                return False
            here = self.e.position()
            nearest = min(enemies, key=lambda p: abs(p[0]-here[0]) + abs(p[1]-here[1]))
            if abs(nearest[0] - here[0]) < 10 and abs(nearest[1] - here[1]) < 14:
                self.step_back(here)
            # Blows land best from the side.
            if self.close_in(*nearest, any_side=False):
                self.e.tap(A, 14)
        raise SystemExit(f'No end to the fight with {who}')


def set_stats(player, health, strength, power, endurance, experience):
    e = player.e
    e.write(STRENGTH, bytes([strength, power, endurance]))
    e.write(EFFECTIVE, struct.pack('<4H', strength, power, endurance, endurance))
    e.write(HEALTH, struct.pack('<HH', health, health))
    e.write(EXPERIENCE, struct.pack('<I', experience))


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
    p.press_until(lambda: p.flag(story.GOHAN_TAKEN), 'Raditz takes Gohan')
    e.run(200)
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
    woods = e.state()
    before = e.word(EXPERIENCE)
    check('a level 1 Goku can beat a bandit', p.fight(cast.BANDIT), f'health {p.health()}')
    e.run(120)
    check('it gives experience', e.word(EXPERIENCE) == before + 22, e.word(EXPERIENCE) - before)
    e.restore(woods)

    for n, exit in enumerate(((460, 220), (204, 8), (300, 56), (176, 148), (220, 120)), 1):
        p.go(*exit)
        check(f'clearing {n + 1}', p.here() == story.WOODS[n], p.here())
    p.go(220, 376)
    check('the woods lead to the crash site', p.here() == story.CRATER, p.here())

    set_stats(p, *LEVEL_4)
    p.press_until(lambda: p.flag(story.FOUND_RADITZ), 'meeting Raditz')
    e.run(200)
    e.capture('story-raditz')
    check('a level 4 Goku can beat Raditz', p.fight(cast.RADITZ), f'health {p.health()}')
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


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('rom', nargs='?', default=root / 'build/start.gba')
    parser.add_argument('--core', default=CORE)
    args = parser.parse_args()
    raw = Path(args.rom).read_bytes()
    print(args.rom, sha256(raw).hexdigest())
    play(args.core, raw)
