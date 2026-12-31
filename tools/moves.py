"""Give a boss moves of his own.

An enemy type starts at one step of a plan, and steps lead to others by number. A step has two
pointers: what the enemy does, and what can interrupt it. Both are trees of records that begin
with a class. The original cyborg's plan has 11 steps: he waits for Goku, closes in, throws three
punches, keeps away and now and then fires a thin laser.
"""
from struct import pack, pack_into, unpack_from
from typing import NamedTuple

from places import ENEMY_SIZE, ENEMY_TYPES
from rom import BASE, pointers

PLANS, STEP_COUNT, STEP_SIZE = 0x70F514, 940, 8
PLANS_POINTER = 0xAB50  # One of the code's two pointers to the list of steps.
FIRST_STEP = 8  # The field of an enemy type that names its first step.
MOST_STEPS = 144  # Room for new ones.


class Fighter(NamedTuple):
    """A plan to copy: its first step, how many it has, the one to put shots in and the next."""
    start: int
    count: int
    fire: int
    after: int


CYBORG = Fighter(0x63, 11, 7, 6)  # Shoots now and then while he keeps away.
DESTROYER = Fighter(0x82, 8, 4, 2)  # Breathes fire and strikes, but only once Goku is near.
GUNMAN = Fighter(0xED, 9, 5, 1)  # Only punches. The step is the one that closes in from nearby.

# Classes that hold a list of others, done in turn, at once, or the first that applies.
IN_TURN, AT_ONCE, FIRST = 0x08018F91, 0x0801920F, 0x080191C7
# Classes that go to a step, always or when a blow lands.
GO, STRUCK = 0x0801890B, 0x08019285
CHANCE = 0x080188A9  # Out of 0x10000 in each frame.
# Classes with one number and one record: on seeing Goku, by chance, near, far, on going back to
# what he was doing, after a time, and after a blow.
NESTED = {0x08029D15, CHANCE, 0x08029661, 0x08029C65, 0x08029E7D, 0x0802AA3D, 0x08039855, 0}
NUMBER = 12  # Where such a record has it.
FACE = 0x08029FE7  # Turns to Goku, then runs a record.
WAIT = 0x08018C09
LINE_UP = 0x0801CFDB  # Walks until Goku is straight ahead, at a speed out of 0x100.
# What the original has in the second and third word of some classes.
GO_PARTS, CHANCE_PARTS = (0x08018921, 0x08018937), (0x080188CB, 0)
LIST_PARTS, TURN_PARTS = (0x08018FDB, 0x08019043), (0x0801900B, 0x08019043)
ENERGY_BALL = 0x752ED4  # One shot straight ahead. The sprite needs the animation BLAST.


def new_plans(image):
    """Move the list of steps to where it can grow. Returns its place."""
    if image.follow(PLANS_POINTER) == PLANS:
        steps = bytes(image.data[PLANS:PLANS + STEP_SIZE*STEP_COUNT])
        image.repoint(PLANS, image.put(steps + bytes(STEP_SIZE*MOST_STEPS)))
    return image.follow(PLANS_POINTER)


class Plan:
    """A copy of a plan for one enemy type."""

    def __init__(self, image, kind, like=CYBORG):
        self.image, self.steps, self.like = image, new_plans(image), like
        self.first = STEP_COUNT
        while any(image.data[self.at(self.first):self.at(self.first + 1)]):
            self.first += 1
        if self.first + like.count > STEP_COUNT + MOST_STEPS:
            raise ValueError('No room for another plan')
        for n in range(like.count):
            for field in (0, 4):
                old = image.follow(self.at(like.start + n) + field)
                image.point(self.at(self.first + n) + field, self.copy(old))
        pack_into('<I', image.data, ENEMY_TYPES + ENEMY_SIZE*kind + FIRST_STEP, self.first)

    def at(self, step):
        return self.steps + STEP_SIZE*step

    def copy(self, at):
        """Copy a record with everything in it that leads to a step of the plan."""
        kind, *head = unpack_from('<4I', self.image.data, at)
        if kind in (IN_TURN, AT_ONCE, FIRST):
            inside = [self.copy(self.image.follow(at + 16 + 4*n)) for n in range(head[2])]
            return self.image.put(pack('<4I', kind, *head) + pointers(inside))
        if kind in (GO, STRUCK) and 0 <= head[2] - self.like.start < self.like.count:
            step = head[2] - self.like.start + self.first
            return self.image.put(pack('<4I', kind, *head[:2], step))
        if kind in NESTED:
            inside = self.copy(self.image.follow(at + 16))
            return self.image.put(pack('<5I', kind, *head, BASE + inside))
        if kind == FACE:
            return self.image.put(pack('<4I', kind, *head[:2], BASE + self.copy(head[2] - BASE)))
        return at

    def fire(self, shots, charge, pause, follow=False):
        """Line up with Goku, stand still for a moment, then shoot. Times are in frames.

        Someone who follows lines up and waits again before every shot.
        """
        self.image.point(self.at(self.first + self.like.fire),
                         self.volley(shots, charge, pause, follow))

    def notice(self, distance):
        """Stand still until Goku is this near, or strikes. The cyborg's own distance is 100."""
        near = self.image.follow(self.image.follow(self.at(self.first)) + 16)
        pack_into('<I', self.image.data, near + NUMBER, distance**2)

    def hunt(self):
        """Come after Goku from the start.

        The destroyer stands still until Goku is near, and again after every blow he takes, so
        a player could shoot him from afar for nothing.
        """
        waiting = self.at(self.first)
        near = self.image.follow(self.image.follow(waiting) + 16)
        self.image.point(waiting, self.at_once(near, self.go(self.first + self.like.after)))

    def volley(self, shots, charge, pause, follow=False):
        go = self.go(self.first + self.like.after)
        # Someone who can't line up gives up after two seconds or so.
        line_up = self.at_once(self.image.put(pack('<4I', LINE_UP, 0, 0, 0xB3)),
                               self.nest(CHANCE, CHANCE_PARTS, 0x20C, go))
        aim, shoot = [line_up, self.wait(charge)], [ENERGY_BALL, self.wait(pause)]
        steps = (aim + shoot)*shots if follow else aim + shoot*shots
        return self.image.put(
            pack('<4I', IN_TURN, *TURN_PARTS, len(steps) + 1) + pointers([*steps, go]))

    def at_once(self, *records):
        return self.image.put(pack('<4I', AT_ONCE, *LIST_PARTS, len(records)) + pointers(records))

    def nest(self, kind, parts, number, record):
        return self.image.put(pack('<5I', kind, *parts, number, BASE + record))

    def go(self, step):
        return self.image.put(pack('<4I', GO, *GO_PARTS, step))

    def wait(self, frames):
        return self.image.put(pack('<4I', WAIT, 0, 0, frames))
