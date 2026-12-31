"""Write the game's bytecode, conversations and text.

A script is bytes, so scripts join with +. A conversation is a list of steps, each either
speech, a script, or When, which plays its own steps only if a check passes.
"""
from struct import pack
from typing import NamedTuple

from rom import pointers
from tools.webfoot.formats import webfoot_lz
from tools.webfoot.handles import DialogueHandle

TEXTS, TEXT_COUNT = 0x123CC, 7  # The code's pointer to the text table, and its size.
TEXT_SIZE = 65536  # The most that a container can hold.
# Bytecode, and the two kinds of conversation record used here.
PUSH, NATIVE, SET, AND, ADD, DIVIDE, EQUAL, END = 0, 2, 3, 4, 7, 10, 11, 17
SKIP_IF_ZERO, PUSH_MANY = 19, 29
SCRIPT, SPEECH = 0, 5
PLAYER = 0  # The player's character. Anyone else is named by sprite.
DOWN, UP, LEFT, RIGHT = range(4)
DROP = bytes([SKIP_IF_ZERO, 0, 2])  # Forget the last number, by skipping nothing.
NO = bytes([PUSH, 0, END])  # A condition script that always refuses.
# Sounds, numbered as in the game's own table. Songs are in music.py.
HEAVY_BLOW, FANFARE = 51, 42
ROAR, ROAR_END = 32, 33  # Of the Kamehameha. The first repeats until it is stopped.
# Items, numbered as in the game's own table.
HERBS, SENZU_BEAN, DYNA_CAP = 0, 21, 22  # The first is Miso Soup in the original, see herbs.py.
KAMEHAMEHA = 15  # A skill.
SOLAR_FLARE = 4  # A skill. It is the Burning Attack in the original, see flare.py.
KAIOKEN = 22  # A skill. It is Super Saiyan 3 in the original, see kaioken.py.
SPIRIT_BOMB = 2  # A skill. It is Vegeta's Big Bang in the original, see spirit_bomb.py.
COMMANDS = 0x55098  # The table of commands.
# The original's scripts for 153 and 154 are gone, so otherworld.py and second_run.py
# put others there.
GIVE_POINTS, FORGET_STORY, LEARN_SKILL = 153, 154, 164
SHOW_WISH = 191  # It starts a countdown in the original, and nothing here has one. See film.py.


def number(value):
    """Encode one push_many operand, sign in the low bit."""
    value = abs(value) << 1 | (value < 0)
    out = [value & 127]
    while value := value >> 7:
        out.append(128 | value & 127)
    return bytes(reversed(out))


def call(native, *args):
    operands = bytes([PUSH_MANY, len(args)]) + b''.join(map(number, args)) if args else b''
    return operands + bytes([NATIVE, native])


# Checks.
def flag(n):
    return call(27, n)


def unset(n):
    return call(28, n)


def both(first, second, *more):
    checks = first + second + bytes([AND])
    return both(checks, *more) if more else checks


def either(first, second):
    return first + second + bytes([ADD])


def first_choice():
    """True after speech with two choices when the player took the first."""
    return call(24) + bytes([PUSH, 0, EQUAL])


def second_choice():
    return call(24) + bytes([PUSH, 1, EQUAL])


def carries(item):
    """True if the bag holds at least one."""
    return call(127, item)


def lacks(item):
    return carries(item) + bytes([PUSH, 0, EQUAL])


def when_true(check, script):
    """Run a script only if a check passes. For scripts that belong to no conversation."""
    return check + pack('>BH', SKIP_IF_ZERO, len(script) + 2) + script


# Actions. A walk takes a speed, where 100 is normal, and ignores walls.
def raise_flag(n):
    if n > 447:
        raise ValueError(f'Flag {n} is a mark for a visited map')
    return call(29, n)


def lower_flag(n):
    return call(30, n)


def join_party():
    return call(151, PLAYER)


def learn_skill(skill):
    """Nothing changes if Goku has it already. tools/second_run.py sees to that."""
    return call(LEARN_SKILL, PLAYER, skill)


def forget_skill(skill):
    return call(165, PLAYER, skill)


def heal():
    """Fill the player's health and energy."""
    return call(202, PLAYER) + DROP


def show_bars():
    return call(47)


def hide_bars():
    return call(48)


def give_points(points):
    """Add to Goku's unspent stat points."""
    return call(GIVE_POINTS, points)


def give_item(item):
    """Put an item in the bag, where the game says so and the player can use it."""
    return call(128, item)


def give_items(item, count):
    """Put several in the bag without a word."""
    return call(129, item, count)


def take_item(item):
    return call(130, item)


def play_music(song):
    """Change the song until a map loads, which starts that map's own."""
    return call(35, song)


def play_sound(sound):
    return call(31, sound)


def stop_sound(sound):
    return call(33, sound)


def blast(script):
    """Run a script to the roar of a great blast."""
    return play_sound(ROAR) + script + stop_sound(ROAR) + play_sound(ROAR_END)


def roll_credits():
    """Show the original game's credits, with their own song, and wait for their end."""
    return call(209)


def fade_out():
    return call(120, 30)


def show_wish():
    """Show the original's film of Shenron. Fade out before it, and travel after it."""
    return call(SHOW_WISH)


def wait(frames):
    return call(136, frames)


def person(who):
    return who if who == PLAYER else who.sprite


def face(who, way):
    return call(83, person(who), way)


def walk(who, x, y, speed=100):
    return call(97, person(who), x, y, speed)


def vanish(who):
    """Take someone off the map. Loading it again would also bring back beaten enemies.

    Only for a look that nobody else on the map has, because that is how the game finds them.
    """
    return call(77, person(who))


def vanish_from(place):
    """The same for whoever is added to a place next, whose look others there can share."""
    return call(77, -len(place.people) - 1)


def pose(who, animation):
    """Play one of the animations of a sprite without waiting for its end. Only WALK repeats."""
    return call(61, person(who), animation)


def lie_down():
    return call(60, PLAYER, 16)


def stand_up():
    return call(60, PLAYER, 0)


def wear(look):
    """Change the player's character to another of its looks."""
    return call(157, PLAYER, look.sprite)


def travel(place, x, y):
    """Fade to another map, or to this one again so that its people are chosen afresh."""
    return call(118, *place, 0, x, y)


def reload(place):
    """Load this map again with the player where they stand, so its people are chosen afresh."""
    spot = call(161, PLAYER) + call(162, PLAYER)
    return bytes([PUSH_MANY, 3]) + b''.join(map(number, (*place, 0))) + spot + bytes([NATIVE, 118])


class Say(NamedTuple):
    portrait: int
    text: str


def say(who, text):
    return Say(who.portrait, text)


class When:
    def __init__(self, check, *steps):
        self.check, self.steps = check, steps


class Text:
    """Collects all new speech in containers after the original ones."""

    def __init__(self, image):
        self.image, self.bodies, self.known = image, [bytearray()], {}

    def handle(self, text):
        raw = text.encode('utf-16-le')
        if text not in self.known:
            if len(self.bodies[-1]) + len(raw) > TEXT_SIZE:
                self.bodies.append(bytearray())
            self.known[text] = len(self.bodies) - 1, len(self.bodies[-1])
            self.bodies[-1] += raw
        body, start = self.known[text]
        return DialogueHandle(TEXT_COUNT + body, start, len(raw)).encode()

    def save(self):
        containers = []
        for body in self.bodies:
            packed = webfoot_lz.pack(bytes(body))
            webfoot_lz.validate_retail_termination(packed)
            containers.append(self.image.put(packed))
        self.image.extend_table(TEXTS, TEXT_COUNT, containers)


def put_conversation(image, text, steps):
    """Store a conversation. Speech longer than its box pages by itself."""
    plan = []

    def add(steps):
        for step in steps:
            if isinstance(step, When):
                check = [step.check, None]
                plan.append(check)
                add(step.steps)
                check[1] = len(plan)
            else:
                plan.append(step)

    add(steps)
    if len(plan) > 255:
        raise ValueError('Too many steps in one conversation')
    records = []
    for following, step in enumerate(plan, 1):
        if isinstance(step, Say):
            record = pack('<HBBI', following, SPEECH, step.portrait, text.handle(step.text))
        elif isinstance(step, bytes):
            record = pack('<HB', following, SCRIPT) + step + bytes([END])
        else:
            # A script that leaves a number behind continues at that step instead.
            check, otherwise = step
            record = (pack('<HB', following, SCRIPT) + check
                      + bytes([SKIP_IF_ZERO, 0, 3, END, PUSH, otherwise, END]))
        records.append(image.put(record))
    return image.put(pointers(records) + bytes(4))


def put_script(image, script):
    return image.put(script + bytes([END]))
