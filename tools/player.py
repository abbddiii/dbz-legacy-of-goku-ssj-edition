"""The scripted player, who plays build/start.gba by the controls alone.

It finds its way across maps, talks to people and fights. The checks of the chapters use it.
"""
import heapq
import itertools
import math
import random
import struct
import sys
from hashlib import sha256
from pathlib import Path

import cast
import journal
from art import BLAST, FIRST_SPRITE, HEADER, SPRITES
from emulator import (A, B, DOWN, GOKU, L, LEFT, MAP, R, RIGHT, SAVE, START, UP, check,
                      open_slot)
from flags import PICKED_HERBS
from herbs import SPOTS
from places import (ENEMY, GRAPHICS, LOADED_LIMIT, ON_ARRIVAL, PEOPLE, PEOPLE_COUNT, SAVE_PAD,
                    Place, find_map)
from rom import BASE, Image, root
from script import HERBS
from tools.webfoot.formats import map_collision

WORK_RAM, WORK_RAM_SIZE = 0x02000000, 0x40000
# Fields of a live character: its sprite, its position and, for an enemy, its health.
SPRITE, PLACE, ENEMY_HEALTH = 0x58, 0x1A0, 0x28C
ANIMATION = 0x50  # Zero when the sprite lacks the animation. Nothing is drawn then.
FLIGHT = 30  # Frames in which an energy blast reaches Goku, or misses him.
# The first word of an enemy, and of a character that the game has removed. The rest of that one
# stays in memory for a while.
FIGHTER, REMOVED = 0x0804C484, 0x0804E454
# The song now playing, as a pointer into the song table.
SONG, SONGS, SONG_SIZE = 0x030038B0, 0x083BB78C, 20
TITLE_SONG = 45
DICE = 0x03004A5C  # Eight bytes. They only change when the game asks for a random number.
LOADED = 0x03002A64  # How many regions and exits the map has loaded.
THINGS, TEXT_BOX = 0x03001C50, 0x08049F60  # What is on the map, count first, and one kind.
# The sound channels, their sizes, and in each its state and its row in the table of sounds.
CHANNELS, CHANNEL_COUNT, CHANNEL_SIZE, STATE, SOUND = 0x03003E5C, 16, 0x40, 0x10, 0x28
SOUND_TABLE, SOUND_SIZE, REPEATING = 0x083192A8, 12, 0x101
AURA = 54  # The hum around Goku while he is transformed. The game ends it with that.
HEALTH, ENERGY, EXPERIENCE = GOKU + 0x16, GOKU + 0x1A, GOKU + 0x24
STATS, POINTS = GOKU + 0x28, GOKU + 0x2C
MENU_PART = 0x08049880  # Only in memory while the menu is open.
JOURNAL, GOAL_LISTS = 0x080498C4, (0x12C, 0x1D0)  # The open journal, and its goals by text number.
# What a character does right now. The routines for flying are the only ones in new space.
ACTION, NEW_SPACE = 0x14, 0x08800000
SKILLS, CHOSEN_SKILL = GOKU + 0x0C, GOKU + 0x15  # The list starts with its length.

TRIES = 8  # Fights with someone strong. At least half should be won.
MANY_TRIES = 12  # For the closest fights, so that chance fails a good build less often.
QUIET = 3000  # A fight without a blow for this many frames goes nowhere.

SIDES = {LEFT: (-1, 0), RIGHT: (1, 0), UP: (0, -1), DOWN: (0, 1)}


def position(record):
    return tuple(n >> 8 for n in struct.unpack_from('<2i', record, PLACE))


class Player:
    """Plays by the controls alone."""

    def __init__(self, core, raw, battery=None):
        self.image, self.e, self.stuck = Image(raw), open_slot(core, raw, battery=battery), 0
        self.waiting = 0  # Steps beside an enemy without a blow.
        self.tight = set()  # Cells where something stopped Goku since his last blow.
        self.grids, self.exits, self.crowding = {}, {}, {}  # What is known of each map.
        self.avoid_doors = False  # Whether routes keep away from exits that lead elsewhere.

    def flag(self, n):
        return bool(self.e.read(SAVE + 0x55 + (n >> 3), 1)[0] >> (n & 7) & 1)

    def set_flag(self, n, up):
        """Change a save flag in memory, to stand in for a save from an older build."""
        at = SAVE + 0x55 + (n >> 3)
        old = self.e.read(at, 1)[0]
        self.e.write(at, bytes([old | 1 << (n & 7) if up else old & ~(1 << (n & 7))]))

    def here(self):
        return tuple(self.e.read(MAP, 2))

    def holds(self, item):
        """How many of an item are in the bag."""
        return self.e.read(SAVE + 2 + item, 1)[0]

    def in_menu(self):
        return struct.pack('<I', MENU_PART) in self.e.read(WORK_RAM, WORK_RAM_SIZE)

    def open_menu(self):
        """Press START until the menu is open. It stays shut while Goku reads, moves or is hit."""
        for _ in range(60):
            self.e.tap(A if self.reading() else START, 30)
            if self.in_menu():
                return
        raise SystemExit(f'The menu does not open for Goku at {self.e.position()}')

    def close_menu(self, key=START):
        """Press a key until the menu is gone. Any key pressed after that would move Goku."""
        for _ in range(10):
            self.e.tap(key, 30)
            if not self.in_menu():
                return
        raise SystemExit('The menu does not close')

    def use_item(self, item):
        """Use something from the inventory page. Enemies also drop things that go there."""
        above = sum(self.holds(other) > 0 for other in range(item))
        self.open_menu()
        for key in (R, *[DOWN]*above, A, A):
            self.e.tap(key, 60)
        self.close_menu(B)

    def health(self):
        return struct.unpack('<h', self.e.read(HEALTH, 2))[0]

    def most_health(self):
        return struct.unpack('<h', self.e.read(HEALTH + 2, 2))[0]

    def flying(self):
        return self.e.word(self.e.word(self.e.player() + ACTION)) >= NEW_SPACE

    def take_off(self):
        for wait in 8, 20:
            self.e.run(4, R)
            self.e.run(wait)
        return self.flying()

    def land(self):
        self.e.run(4, R)
        self.e.run(20)
        return not self.flying()

    def fly(self, *spots):
        """Take off, fly straight from spot to spot, and land."""
        # A blow can interrupt him.
        if not any(self.take_off() for _ in range(6)):
            return False
        for spot in spots:
            for axis, (back, on) in enumerate(((LEFT, RIGHT), (UP, DOWN))):
                for _ in range(3):  # The game skips a frame now and then.
                    way = spot[axis] - self.e.position()[axis]
                    self.e.run(abs(way)//2, on if way > 0 else back)
        return self.land()

    def song(self):
        return (self.e.word(SONG) - SONGS)//SONG_SIZE

    def looping(self):
        """The sounds now playing that repeat until something stops them."""
        rows = [self.e.word(channel + SOUND) for channel in range(
            CHANNELS, CHANNELS + CHANNEL_COUNT*CHANNEL_SIZE, CHANNEL_SIZE)
                if self.e.word(channel + STATE) & REPEATING == REPEATING]
        return {(row - SOUND_TABLE)//SOUND_SIZE for row in rows}

    def records(self, who):
        """The working record of everyone with this look."""
        look = self.image.word(self.image.follow(SPRITES) + 4*(who.sprite - FIRST_SPRITE))
        memory, wanted = self.e.read(WORK_RAM, WORK_RAM_SIZE), struct.pack('<I', look)
        at, found = memory.find(wanted), []
        while at >= 0:
            if at % 4 == 0 and SPRITE <= at < WORK_RAM_SIZE - ENEMY_HEALTH:
                record = memory[at - SPRITE:at - SPRITE + ENEMY_HEALTH + 4]
                kind = struct.unpack_from('<I', record)[0]
                x, y = position(record)
                # An empty record is at 0, 0. A blow can knock someone right to the edge, but
                # beyond it are only people who have left.
                if kind >> 24 == 8 and kind != REMOVED and (x, y) != (0, 0) and (
                        0 <= x < 2048 and 0 <= y < 2048):
                    found.append(record)
            at = memory.find(wanted, at + 1)
        return found

    def characters(self, who):
        """The position, class and health of everyone with this look."""
        return [(position(record), struct.unpack_from('<I', record)[0],
                 struct.unpack_from('<i', record, ENEMY_HEALTH)[0])
                for record in self.records(who)]

    def drawn(self, who):
        """Whether everyone with this look has the animation the engine asks for."""
        return all(any(record[ANIMATION:ANIMATION + 4]) for record in self.records(who))

    def firing(self, who):
        """Whether anyone with this look is in the middle of firing an energy blast."""
        sprite = self.image.follow(self.image.follow(SPRITES) + 4*(who.sprite - FIRST_SPRITE))
        blast = self.image.data[sprite + HEADER + 4*BLAST:][:4]
        return any(record[ANIMATION:ANIMATION + 4] == blast for record in self.records(who))

    def find(self, who, standing=False):
        """Positions of everyone with this look, or only of enemies that are not beaten."""
        return [spot for spot, kind, health in self.characters(who)
                if not standing or kind == FIGHTER and health > 0]

    def open(self, x, y):
        grid = self.grids.get(self.here())
        if grid is None:
            graphics = self.image.word(self.image.follow(
                find_map(self.image, self.here()) + GRAPHICS))
            grid = map_collision.read_grid(bytes(self.image.data), graphics,
                                           map_collision.WALK).grid
            self.grids[self.here()] = grid
        return 0 <= x < 256 and 0 <= y < 256 and map_collision.walkable(grid, x, y)

    def fits(self, x, y):
        """Whether Goku can stand at a map cell. He is two cells wide and one high, and his
        position is the top left corner of that."""
        return self.open(x, y) and self.open(x + 1, y)

    def cell(self):
        return tuple((n + 4)//8 for n in self.e.position())

    def walls(self, x, y):
        """How many walls Goku touches at a cell, or None if he can't stand there."""
        known = self.crowding.setdefault(self.here(), {})
        if (x, y) not in known:
            known[x, y] = sum(not self.open(x + i, y + j) for i in (-1, 0, 1, 2)
                              for j in (-1, 0, 1)) if self.fits(x, y) else None
        return known[x, y]

    def doors(self):
        """The areas here that lead elsewhere."""
        if self.here() not in self.exits:
            place = Place(self.image, None, self.here())
            records = [record - BASE for _, record in place.regions]
            warps = [at for at in records if self.image.word(at + 4) == ON_ARRIVAL]
            areas = [struct.unpack_from('<4H', self.image.data, at + 8)
                     for at in place.exits() + warps]
            self.exits[self.here()] = [area for area in areas if area[2] - area[0] < 1024]
        return self.exits[self.here()]

    def leaving(self):
        """Whether Goku stands in an exit. The next map only comes up a moment later."""
        x, y = self.e.position()
        areas = [struct.unpack_from('<4H', self.image.data, at + 8)
                 for at in Place(self.image, None, self.here()).exits()]
        return any(left <= x <= right and top <= y <= bottom
                   for left, top, right, bottom in areas)

    def on_pad(self, margin=8):
        """Whether Goku is on a save pad, where the punch button saves, or a step away from it."""
        x, y = self.e.position()
        areas = [struct.unpack_from('<4H', self.image.data, record - BASE + 8)
                 for _, record in Place(self.image, None, self.here()).regions
                 if self.image.word(record - BASE) == SAVE_PAD]
        return any(left - margin <= x <= right + margin and top - margin <= y <= bottom + margin
                   for left, top, right, bottom in areas)

    def route(self, x, y, around=None, tight=()):
        """Shortest route in map cells that keeps away from walls, one person and tight cells.

        Empty if there is no way.
        """
        start, goal = self.cell(), (x//8, y//8)
        if not self.fits(*goal) and self.fits(goal[0] - 1, goal[1]):
            goal = goal[0] - 1, goal[1]
        doors = [area for area in self.doors() if self.avoid_doors
                 and not (area[0] <= x <= area[2] and area[1] <= y <= area[3])]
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
                walls = self.walls(*near)
                if near != goal and walls is None:
                    continue
                step = 1 + 6*(walls or 0)
                if near in tight or around and math.dist(
                        (near[0]*8 + 4, near[1]*8 + 4), around) < 24:
                    step += 100
                if any(area[0] <= near[0]*8 + 12 and near[0]*8 - 4 <= area[2]
                       and area[1] <= near[1]*8 + 12 and near[1]*8 - 4 <= area[3]
                       for area in doors):
                    step += 1000
                if so_far + step < cost.get(near, 1 << 30):
                    cost[near], back[near] = so_far + step, cell
                    heapq.heappush(queue, (cost[near], near))
        return []

    def follow(self, route, frames, stuck):
        """Take a step along a route, and return its key. Goku lines up with the next cell first,
        and more exactly once something stops him."""
        dx, dy = (n*8 - at for n, at in zip(route[1], self.e.position()))
        across, down = RIGHT if dx > 0 else LEFT, DOWN if dy > 0 else UP
        sideways = route[1][1] == route[0][1]
        off = dy if sideways else dx
        line_up = abs(off) > (1 if stuck % 2 else 2)
        key = across if bool(line_up) != sideways else down
        self.e.run(1 if stuck else frames, key)
        return key

    def settle(self):
        """Wait until neither a scene nor a new map is moving Goku, or an enemy strikes him."""
        before, health = None, self.health()
        while before != (before := (self.here(), self.e.position())):
            for _ in range(24):
                self.e.run(5)
                if self.health() < health:  # Blows move him too, and he can hit back.
                    return

    def go(self, x, y, frames=4000, around=None, reach=0):
        """Walk to a point, or until an exit or a warp leads elsewhere.

        Goku fights enemies that come within `reach`, and stops if he falls.
        """
        start, stuck, route, tight = self.here(), 0, [], set()
        patience, last, key = 0, self.e.position(), 0
        while self.here() == start and frames > 0:
            if math.dist(self.e.position(), last) > 60:  # A warp took him elsewhere on this map.
                break
            last = self.e.position()
            if reach and self.health() <= 0:
                return
            patience += 1
            near = [spot for spot in self.standing() if math.dist(spot, self.e.position()) < reach
                    ] if reach and patience > 0 else []
            if near:
                route, frames = [], frames - 4
                if patience > 300:  # He is out of reach behind a wall, so walk on for a while.
                    patience = -300
                if not self.attack(near):
                    continue
            cell = self.cell()
            if route[:1] != [cell]:
                route = self.route(x, y, around, tight)
                if not route and not self.open(*cell):
                    self.e.run(120)  # The map is loading, or a scene is carrying him.
                    break
                if not route:
                    raise SystemExit(f'No way from {self.e.position()} to {x, y} on {start}')
            if len(route) < 2:
                self.e.run(6, key)  # An exit can begin in the middle of a cell.
                break
            before = self.e.position()
            key = self.follow(route, 2, stuck)
            frames -= 2
            stuck = 0 if self.e.position() != before else stuck + 1
            if stuck > 8:  # Someone is in the way, so look for another way.
                tight.add(route[1])
                self.e.run(8, (LEFT, RIGHT, UP, DOWN)[frames//2 % 4])
                if self.e.position() == before:  # A warp is taking him, or a message is open.
                    self.e.run(120)
                    if reach and self.health() <= 0:
                        return
                    if self.e.position() == before:
                        self.free()
                route = []
                frames, stuck = frames - 8, 0
        if frames <= 0:
            raise SystemExit(f'Stuck at {self.e.position()} on {start}')
        self.settle()

    def go_back(self, key):
        """Leave through the exit that leads to a map, fighting on the way."""
        def inside(low, high):  # At the very edge of a wide exit he may walk past it.
            return range(low + 8, high - 8, 8) if high - low > 24 else range(low, high, 8)

        spots = []
        for at in Place(self.image, None, self.here()).exits_to(key):
            left, top, right, bottom = struct.unpack_from('<4H', self.image.data, at + 8)
            # Walls can cover part of an exit.
            way = (DOWN, UP, LEFT, RIGHT)[self.image.data[at + 16]]
            spots += [((x, y), way) for x in inside(left, right) for y in inside(top, bottom)
                      if self.fits(x//8, y//8) and self.route(x, y)]
        here = self.here()
        spot, way = min(spots, key=lambda found: math.dist(found[0], self.e.position()))
        self.go(*spot, frames=9000, reach=110)
        if self.here() == here:  # An exit only opens to someone who walks toward it.
            self.e.run(20, way)
        for _ in range(20):  # The map fades out first.
            if self.here() != here:
                break
            self.e.run(5)

    def step(self, frames, key):
        """Walk a little way in a fight, or wait there if that leads to a door he avoids."""
        def gaps(ahead):
            here = [n + ahead*side for n, side in zip(self.e.position(), SIDES.get(key, (0, 0)))]
            return [math.dist(here, (min(max(here[0], area[0]), area[2]),
                                     min(max(here[1], area[1]), area[3]))) for area in doors]
        doors = self.doors() if self.avoid_doors else []
        near = any(gap < min(16, now) for ahead in range(8, 2*frames + 8, 8)
                   for gap, now in zip(gaps(ahead), gaps(0)))
        self.e.run(frames, 0 if near else key)

    def close_in(self, x, y, reach=20, any_side=True, height=32):
        """Take one step toward a point. True once beside it and facing it.

        `height` is how far above or below it he may stop.
        """
        here = self.e.position()
        dx, dy = x - here[0], y - here[1]
        sideways, along = (RIGHT if dx > 0 else LEFT), (DOWN if dy > 0 else UP)
        if abs(dy) <= reach - 12 and abs(dx) <= reach:
            self.e.run(2, sideways)
            return True
        if any_side and abs(dx) <= 8 and abs(dy) <= height + reach - 20:
            self.e.run(2, along)
            return True
        self.step(3, along if abs(dy) > 8 else sideways)
        if self.e.position() == here:
            if abs(dy) <= 8 and abs(dx) <= reach + 2:  # As close as the other's body allows.
                return True
            # Caught on a corner.
            self.step(3, sideways if abs(dy) > 8 else along)
        return False

    def step_back(self, here):
        """Leave an enemy's spot, where blows miss, toward open ground."""
        x, y = here[0]//8, here[1]//8
        for key, *cell in ((RIGHT, x + 3, y), (LEFT, x - 3, y), (UP, x, y - 3), (DOWN, x, y + 3)):
            if self.open(*cell):
                break
        self.step(12, key)

    def fly_over(self, area, frames=9000):
        """Fly over the Earth into an area. He only notices which way he faces by moving."""
        end, (left, top, right, bottom) = self.e.frame + frames, area
        while self.e.frame < end:
            x, y = self.e.position()
            if left <= x < right and top <= y < bottom:
                return
            self.e.run(8, UP)
            dx, dy = (b - a for a, b in zip((x, y), self.e.position()))
            turn = math.atan2((top + bottom)/2 - y, (left + right)/2 - x) - math.atan2(dy, dx)
            turn = (turn + math.pi) % (2*math.pi) - math.pi  # Clockwise, from above.
            if abs(turn) > 0.1:
                self.e.run(min(round(30*abs(turn)), 40), RIGHT if turn > 0 else LEFT)
        raise SystemExit(f'No flight to {area}, but to {self.e.position()}')

    def nearest(self, who):
        return min(self.find(who), key=lambda spot: math.dist(spot, self.e.position()))

    def reading(self):
        """Whether a text box is open."""
        things = self.e.read(THINGS + 4, 4*self.e.word(THINGS))
        return any(self.e.word(at) == TEXT_BOX for at, in struct.iter_unpack('<I', things))

    def talk(self, who, done):
        """Walk up to someone and press A until the story moves on."""
        for step in range(600):
            if step % 100 == 99:  # Someone else was in the way, and is talking.
                self.free()
            # A press reaches 23 pixels up or down. Someone wide can keep Goku further off.
            if self.close_in(*self.nearest(who), height=22 if step < 60 else 32):
                for _ in range(16):
                    self.e.tap(A, 30)
                    if done():
                        return
        raise SystemExit(f'Talking to {who} changed nothing')

    def pick_herbs(self):
        """Take every herb on the map along. Each has to vanish alone, and for good."""
        while there := self.find(cast.SMALL_HERB):
            held = self.holds(HERBS)
            x, y = self.nearest(cast.SMALL_HERB)
            self.go(x, y + 24)
            self.talk(cast.SMALL_HERB, lambda: self.holds(HERBS) > held)
            self.e.run(100)
            self.free()
            picked = {spot for (key, spot), taken in zip(SPOTS, PICKED_HERBS)
                      if key == self.here() and self.flag(taken)}
            left = self.find(cast.SMALL_HERB)
            check('Goku picks one herb', self.holds(HERBS) == held + 1
                  and len(left) == len(there) - 1 and not picked & set(left), (held, there, left))

    def press_until(self, done, what, presses=200):
        for _ in range(presses):
            if done():
                return
            self.e.tap(A, 30)
        raise SystemExit(f'Never happened: {what}')

    def free(self):
        """Close any open conversation."""
        loaded = self.e.word(LOADED)
        if loaded > LOADED_LIMIT:
            raise SystemExit(f'{loaded} regions and exits on {self.here()}')
        for n in range(40):
            # Something may stand above and below him.
            for key in (DOWN, UP) if n < 20 else (LEFT, RIGHT):
                before = self.e.position()
                self.e.run(12, key)
                self.e.run(2)
                if self.e.position() != before:
                    moment, left = self.e.state(), self.looping() - {AURA}
                    for _ in range(30):  # An enemy's flames roar for a while too.
                        if not left:
                            break
                        self.e.run(10)
                        left &= self.looping()
                    if left:
                        raise SystemExit(f'A scene on {self.here()} never stops sounds {left}')
                    self.e.restore(moment)
                    return
            self.e.tap(A, 30)
        before = self.e.read(WORK_RAM, WORK_RAM_SIZE)
        self.e.run(30)
        frozen = self.e.read(WORK_RAM, WORK_RAM_SIZE) == before
        raise SystemExit('The game froze' if frozen else 'Goku is stuck, or still talking')

    def can_walk(self):
        """Whether Goku can leave the spot he stands on. A blow may hold him for a moment."""
        start, here = self.e.state(), self.e.position()
        for way in (DOWN, UP, LEFT, RIGHT):
            self.e.restore(start)
            self.e.run(60, way)
            if math.dist(here, self.e.position()) > 12:
                break
        moved = math.dist(here, self.e.position()) > 12
        self.e.restore(start)
        return moved

    def attack(self, enemies):
        """Take one step in a fight with the nearest of these enemies.

        Return where it is if there is no way to it.
        """
        here = self.e.position()
        x, y = min(enemies, key=lambda p: abs(p[0]-here[0]) + abs(p[1]-here[1]))
        dx, dy, route = abs(x - here[0]), abs(y - here[1]), []
        if dx < 10 and dy < 14:
            self.step_back(here)
            if self.e.position() == here:  # A corner holds him, and a blow gets him out.
                self.e.tap(DOWN if y > here[1] else UP, 8)
                self.e.tap(A, 14)
        elif dx + dy > 40 and self.open(x//8, y//8):
            route = self.route(x, y, tight=self.tight)
            if not route:
                return x, y
            # At his fastest, three frames would carry him over the line he looks for each time.
            self.follow(route, 3 if self.speed() <= 60 else 2, self.stuck)
        elif self.on_pad():  # The enemy comes after him.
            self.step(12, LEFT if x > here[0] else RIGHT)
        # Blows land best from the side, but there is not always room there. Someone wide can
        # keep Goku a little further off.
        elif self.close_in(x, y, reach=26 if self.waiting > 20 else 20,
                           any_side=self.waiting > 10):
            self.e.tap(A, 14)
            self.stuck = self.waiting = 0
            self.tight.clear()
        else:
            self.waiting += 1
        self.stuck = self.stuck + 1 if self.e.position() == here else 0
        if self.stuck > 8:  # Something is in the way, so come from somewhere else.
            self.tight.update(route[1:2])
            self.step(30, (LEFT, DOWN, RIGHT, UP)[self.e.frame % 4])
            self.stuck = 0

    def fight(self, who, frames=12000):
        """Punch the nearest enemy of this kind until Goku wins. False if he falls or leaves."""
        end, place, before = self.e.frame + frames, self.here(), self.e.word(EXPERIENCE)
        last, since = None, 0
        while self.e.frame < end:
            enemies = self.find(who)
            if self.e.word(EXPERIENCE) > before:  # Only a beaten enemy brings any.
                return True
            if self.health() <= 0 or self.here() != place:
                return False
            if not enemies:
                raise SystemExit(f'{who} is gone, but Goku has not won')
            state = self.health(), [health for _, _, health in self.characters(who)]
            if state != last:
                last, since = state, self.e.frame
            elif self.e.frame - since > QUIET:
                raise SystemExit(f'Nobody lands a blow, with Goku at {self.e.position()} and '
                                 f'{who} at {enemies}')
            self.attack(enemies)
        raise SystemExit(f'No end to the fight with {who}')

    def wait_for_enemy(self, frames=200):
        """Wait while a scene places the enemy, but no longer, because he strikes first."""
        while frames > 0 and not self.standing():
            self.e.run(5)
            frames -= 5

    def lose_once(self, name, spot=None):
        """Fall to someone here, or at a spot, see that the title waits, and go back.

        The original's own story once took over here, or the last save loaded by itself.
        """
        before, last = self.e.state(), len(self.e.maps)
        self.wait_for_enemy()
        self.e.place(*(spot or self.standing()[0]))
        self.e.write(HEALTH, bytes((1, 0)))
        for _ in range(100):
            if self.health() <= 0:
                break
            self.e.run(30)
        self.press_until(lambda: self.song() == TITLE_SONG, 'the title')
        self.e.run(300)
        self.e.capture(name)
        check('the title waits after a lost fight', self.song() == TITLE_SONG
              and not self.in_menu(), self.e.maps[last:])
        self.e.restore(before)

    def look_on(self, name, song):
        """Capture the start of a fight and check its song, without the blows it costs."""
        self.wait_for_enemy()
        moment = self.e.state()
        self.e.run(200)
        self.e.capture(name)
        check('the fight has its own song', self.song() == song, self.song())
        self.e.restore(moment)

    def start_over(self, moment, n):
        """Go back to a saved moment and wander off a little, another way for each n.

        Waiting is not enough. An enemy can stand still until Goku comes near, and the same
        fight would follow. The game's dice are thrown anew too, or every try from one moment
        would share its luck.
        """
        for seed in itertools.count(n, 1000):
            self.e.restore(moment)
            self.stuck = self.waiting = 0
            self.tight.clear()
            place, spot, dice = self.here(), self.e.position(), random.Random(seed)
            self.e.write(DICE, dice.randbytes(8))
            self.wait_for_enemy()
            for _ in range(dice.randint(2, 5)):
                if any(math.dist(enemy, self.e.position()) < 60 for enemy in self.standing()):
                    break  # He is coming, and would strike first.
                self.e.run(dice.randint(10, 45), dice.choice((LEFT, RIGHT, UP, DOWN)))
            else:
                self.e.run(20)
            # A warp pad can take him to another room of the same map.
            if (self.here() == place and self.health() > 0 and self.route(*spot)
                    and not self.leaving()):
                return

    def repeat(self, name, tries, act, what='fights', least=1/2):
        """Do something several times, starting differently, and go on from a success. `least` is
        the share that must succeed."""
        moment, wins, ends = self.e.state(), [], set()
        for n in range(tries):
            self.start_over(moment, n)
            start = self.e.frame
            if act(n):
                wins.append(self.e.state())
            ends.add((self.e.frame - start, self.here(), self.e.position(), self.health()))
        check(name, len(wins) >= max(1, least*tries),
              f'{len(wins)} of {tries} {what}, {len(ends)} of them different')
        self.e.restore(wins[-1])

    def look_for_shots(self, who, frames=12000):
        """Stand still until this enemy hits Goku from afar, and see that he is always drawn.

        Somebody else may be firing too, so only a blow soon after his own shot counts. Blows can
        push Goku into a corner that nobody reaches. After a long quiet time he starts over.
        """
        moment, end, full = self.e.state(), self.e.frame + frames, self.health()
        hits, drawn, fired, struck = 0, True, -FLIGHT, self.e.frame
        while self.e.frame < end and hits < 3:
            self.e.run(2)
            if self.e.frame - struck > QUIET:
                self.e.restore(moment)
                self.e.write(DICE, random.Random(self.e.frame).randbytes(8))
                fired, struck = -FLIGHT, self.e.frame
            enemies, drawn = self.find(who), drawn and self.drawn(who)
            if self.firing(who):
                fired = self.e.frame
            if self.health() < full:
                struck = self.e.frame
                hits += (self.e.frame - fired < FLIGHT and bool(enemies)
                         and math.dist(enemies[0], self.e.position()) > 40)
                self.e.write(HEALTH, full.to_bytes(2, 'little'))
        check('he shoots from afar and stays in sight', hits and drawn, f'{hits} hits')
        self.e.restore(moment)

    def win(self, who, name, tries=TRIES, least=1/2):
        """Fight the same enemy several times, and go on from a fight Goku won."""
        self.repeat(name, tries, lambda n: self.fight(who), least=least)

    def enemies(self):
        """The looks of the enemies this map starts with."""
        at, found = find_map(self.image, self.here()), set()
        for i in range(self.image.data[at + PEOPLE_COUNT]):
            record = self.image.follow(self.image.follow(at + PEOPLE) + 4*i)
            if self.image.word(record) == ENEMY:
                found.add(cast.Look(self.image.word(record + 16), 0))
        return found

    def standing(self):
        """Where the enemies still on their feet are."""
        return [spot for who in self.enemies() for spot in self.find(who, standing=True)]

    def targets(self):
        """Enemies to fight here. Near the edge a blow could push Goku through an exit."""
        return [spot for spot in self.standing() if min(spot) > 48]

    def clear_map(self, frames=3000):
        """Fight whoever can be reached here. False if Goku falls."""
        place, end, unreachable = self.here(), self.e.frame + frames, set()
        quiet = 0  # Frames without anyone to fight. Someone knocked to the edge comes back.
        while (self.e.frame < end and quiet < 150 and self.here() == place
               and self.health() > 0):
            near = [spot for spot in self.targets() if spot not in unreachable]
            if not near:
                self.e.run(5)
                quiet += 5
                continue
            quiet, before = 0, self.e.word(EXPERIENCE)
            unreachable.add(self.attack(near))
            if self.e.word(EXPERIENCE) > before:
                self.e.run(60)
                self.free()
        if self.here() != place:
            self.e.run(150)
        elif self.health() > 0:
            self.free()  # A blow struck on a save pad opens its menu.
            self.settle()  # That can take him into an exit.
        return self.health() > 0

    def spend_points(self):
        """Raise strength as far as the level allows, then endurance, then power."""
        for _ in range(3):  # The menu can miss a key.
            points = self.e.read(POINTS, 1)[0]
            if not points:
                return
            self.open_menu()
            self.e.tap(A, 20)
            for moves in ((), (DOWN, DOWN), (UP,)):
                for key in (*moves, *(RIGHT,)*points):
                    self.e.tap(key, 5)
            self.e.tap(A, 20)
            self.close_menu()
            # Points stay over only once every stat is as high as the level allows.
            if not self.e.read(POINTS, 1)[0] or len(set(self.e.read(STATS, 3))) == 1:
                return
        raise SystemExit(f'{self.e.read(POINTS, 1)[0]} points are left over')

    def goals(self):
        """Open the journal and read the goals it lists, first the open and then the done ones."""
        self.open_menu()
        self.e.tap(L)
        ram = self.e.read(WORK_RAM, WORK_RAM_SIZE)
        at = ram.index(struct.pack('<I', JOURNAL))
        names = [goal for goal, *_ in (*journal.STORY_GOALS, *journal.QUESTS)]
        lists = []
        for goals in GOAL_LISTS:
            count, = struct.unpack_from('<I', ram, at + goals)
            lists.append([names[number - journal.FIRST_NAME] for _, number in
                          struct.iter_unpack('<2H', ram[at+goals+4:at+goals+4+4*count])])
        self.close_menu()
        return lists

    def speed(self):
        return self.e.read(STATS + 3, 1)[0]

    def skills(self):
        return list(self.e.read(SKILLS + 1, self.e.read(SKILLS, 1)[0]))

    def choose(self, skill):
        """Press L until this skill is the one that B uses."""
        skills = self.skills()
        for _ in skills:
            if self.e.read(CHOSEN_SKILL, 1)[0] != skills.index(skill):
                self.e.tap(L, 20)

    def use_pad(self, x, y):
        """Save on a pad, which also restores health. A blow can interrupt him.

        The save goes to local/saves too, for check_saves.py, in a folder for this build and
        with the name of the running script.
        """
        place = self.here()
        for _ in range(TRIES):
            self.go(x, y, reach=60)
            if self.here() != place:  # He followed an enemy through a door.
                self.go_back(place)
                continue
            self.e.tap(A, 30)
            healed = self.health() == self.most_health()
            self.e.run(240)
            self.e.tap(A)
            self.e.run(40, UP)
            if healed:
                folder = root/'local/saves'/sha256(self.image.data).hexdigest()[:8]
                folder.mkdir(parents=True, exist_ok=True)
                name = Path(sys.argv[0]).stem, f'{story_step(self):02}', *map(str, self.here())
                (folder/f'{"-".join(name)}.sav').write_bytes(self.e.battery())
                return
        raise SystemExit(f'No rest on the save pad at {x, y} on {self.here()}')


def story_step(p):
    """How many of the story's goals are done."""
    return sum(p.flag(done) for _, done in journal.STORY_GOALS)
