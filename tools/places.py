"""Edit the people, enemies, scenes and exits of a map."""
from struct import pack, pack_into, unpack_from

from rom import BASE, pointers
from script import (both, flag, hide_bars, play_music, put_conversation, put_script, raise_flag,
                    show_bars, travel, unset)

MAPS, MAP_COUNT, MAP_SIZE = 0x8A58, 452, 56
REGION_COUNT, PEOPLE_COUNT, REGIONS, PEOPLE, GRAPHICS, SCRIPTS = 3, 4, 0x10, 0x14, 0x2C, 0x30
PROP_COUNT, PROPS = 7, 0x20  # Things that stand on a few maps, drawn like their furniture.
EXIT_COUNT, EXITS = 0x40, 0x44  # In the map's graphics record.
LOADED_LIMIT = 47  # Regions and exits on a map at once. One more freezes the game when Goku leaves.
# Classes and behaviors of map objects and regions.
PERSON, ENEMY, STILL, WANDER = 0x08017DA3, 0x0800FD55, 0x080716EC, 0x0800A7A1
NAME_FIELD, PLACE_NAMES = 12, 0x6BCE8
MUSIC = 0x24  # The number of a map's song in its record.
NO_EVENT, ON_DEFEAT = 0x080555A0, 0x0800421F
TALK, SAVE_PAD = 0x0800742D, 0x08007499
DATABASE = 0x08007543  # A computer that lists everyone the Scouter has seen.
STEPPED_ON = 0x0800770D
ON_ARRIVAL, FACING_UP = 0x080077DF, 0x0800774F
DOOR = 0x08007675  # The class of an exit that leads to one spot.
ENEMY_TYPES, ENEMY_SIZE = 0x711274, 28
# Strength is for blows and power for energy attacks.
ENEMY_NUMBERS = {'experience': ('<I', 0), 'hp': ('<I', 4), 'level': ('B', 12),
                 'strength': ('B', 13), 'power': ('B', 14), 'endurance': ('B', 15)}
ALWAYS = 0


def once(n):
    """Present after the flag is raised."""
    return 1 << 16 | n


def until(n):
    """Present until the flag is raised."""
    return 2 << 16 | n


def find_map(image, key):
    maps = image.follow(MAPS)
    for at in range(maps, maps + MAP_COUNT*MAP_SIZE, MAP_SIZE):
        if tuple(image.data[at:at+2]) == key:
            return at
    raise ValueError(f'No map {key}')


def name_place(image, key, name):
    """Rename a place, and all other maps that share its name."""
    image.point(PLACE_NAMES + 4*image.word(find_map(image, key) + NAME_FIELD),
                image.put(name.encode('utf-16-le') + bytes(2)))


class Place:
    """One original map. Changes take effect when saved."""

    def __init__(self, image, text, key):
        self.image, self.text, self.at = image, text, find_map(image, key)
        count, people = image.data[self.at + REGION_COUNT], image.data[self.at + PEOPLE_COUNT]
        self.regions = [unpack_from('<2I', image.data, image.follow(self.at + REGIONS) + 8*i)
                        for i in range(count)]
        self.people = [image.word(image.follow(self.at + PEOPLE) + 4*i) for i in range(people)]

    def clear(self):
        """Remove the retail story, keeping save pads and exits."""
        self.people = []
        self.regions = [(ALWAYS, record) for _, record in self.regions
                        if self.image.word(record - BASE) == SAVE_PAD]
        self.image.data[self.at + SCRIPTS:self.at + SCRIPTS + 8] = bytes(8)

    def rule(self, when):
        """Accept a flag rule, or a check written as a script."""
        return BASE + put_script(self.image, when) if isinstance(when, bytes) else when

    def talk(self, steps):
        return BASE + put_conversation(self.image, self.text, steps) if steps else 0

    def add(self, record):
        self.people.append(BASE + self.image.put(record))

    def always(self, address, talk=None):
        """Copy an original person or prop, present whatever its story said.

        `talk` is the place of an original conversation to give them.
        """
        record = bytearray(self.image.data[address-BASE:address-BASE+28])
        pack_into('<I', record, 4, ALWAYS)
        if talk:
            pack_into('<I', record, 12, BASE + talk)
        return BASE + self.image.put(record)

    def person(self, who, spot, steps=(), when=ALWAYS, wander=None, behavior=STILL):
        """Place someone, wandering inside left, top, right, bottom if given.

        For someone who follows Goku, take the behavior from follow.py.
        """
        if wander:
            behavior = BASE + self.image.put(pack('<2I4H', WANDER, 0x40, *wander))
        self.add(pack('<2I2H4I', PERSON, self.rule(when), *spot, self.talk(steps), who.sprite, 1,
                      behavior))

    def follower(self, who, behavior, when):
        """Someone who already follows Goku when this map loads, and starts where he does."""
        self.person(who, (0, 0), when=when, behavior=behavior)

    def enemy(self, kind, who, spot, when=ALWAYS, defeated=b''):
        """Place an enemy, with a script to run when it is beaten."""
        event = NO_EVENT
        if defeated:
            event = BASE + self.image.put(pack(
                '<4I', ON_DEFEAT, BASE + put_script(self.image, defeated), 0, 0))
        self.add(pack('<3I2H4I', ENEMY, self.rule(when), kind, *spot, who.sprite, event, 1,
                      STILL))

    def scene(self, steps, when, start=ON_ARRIVAL, area=(0, 0, 2048, 2048)):
        """Play steps without the bars, as soon as the map appears."""
        self.region([hide_bars(), *steps, show_bars()], when, start, area)

    def talk_first(self, kind, who, spot, when, talked, words, start, song, defeated):
        """Let an enemy speak before he fights, and only then come after Goku.

        Enemies come after Goku between two texts, and would already stand beside him. So someone
        harmless stands there until the flag `talked` is up. `start` is Goku's map and spot.
        """
        talking, fighting = both(when, unset(talked)), both(when, flag(talked))
        self.person(who, spot, when=talking)
        self.scene([*words, raise_flag(talked) + travel(*start)], talking)
        self.scene([play_music(song)], fighting)
        self.enemy(kind, who, spot, fighting, defeated)

    def move_enemy(self, old, new):
        """Put an enemy of the original somewhere else on its map."""
        for address in self.people:
            at = address - BASE
            if (self.image.word(at) == ENEMY
                    and unpack_from('<2H', self.image.data, at + 12) == old):
                pack_into('<2H', self.image.data, at + 12, *new)
                return
        raise ValueError(f'No enemy at {old}')

    def desk(self, steps, area, when=ALWAYS):
        """Talk when Goku faces up inside an area and the player presses A."""
        self.region(steps, when, FACING_UP, area)

    def warp(self, area, place, spot):
        """Take Goku elsewhere as soon as he steps into an area, whichever way he faces."""
        self.region([travel(place, *spot)], ALWAYS, ON_ARRIVAL, area)

    def save_pad(self, spot):
        x, y = spot
        self.regions.append((ALWAYS, BASE + self.image.put(pack(
            '<2I4HI', SAVE_PAD, STEPPED_ON, x - 26, y - 25, x + 9, y + 18, 0))))

    def database(self, area):
        """A computer to use while facing up inside an area."""
        self.regions.append((ALWAYS, BASE + self.image.put(
            pack('<2I4HI', DATABASE, FACING_UP, *area, 0))))

    def region(self, steps, when, start, area):
        self.regions.append((self.rule(when), BASE + self.image.put(
            pack('<2I4HI', TALK, start, *area, self.talk(steps)))))

    def exits(self):
        graphics = self.image.follow(self.image.follow(self.at + GRAPHICS))
        return [self.image.follow(self.image.follow(graphics + EXITS) + 4*i)
                for i in range(self.image.word(graphics + EXIT_COUNT))]

    def exits_to(self, key):
        found = [at for at in self.exits() if tuple(self.image.data[at+17:at+19]) == key]
        if not found:
            raise ValueError(f'No exit to {key}')
        return found

    def reroute(self, old, new, spot):
        """Point the exits that lead to one map at another."""
        x, y = spot
        for at in self.exits_to(old):
            self.image.data[at+17:at+19] = bytes(new)
            # Exits between joined maps add Goku's own position to the spot. A door does not.
            pack_into('<I', self.image.data, at, DOOR)
            pack_into('<BH2B', self.image.data, at + 19, 0, x, y & 255, y >> 8)

    def close_exits(self):
        pack_into('<I', self.image.data,
                  self.image.follow(self.image.follow(self.at + GRAPHICS)) + EXIT_COUNT, 0)

    def play(self, song):
        """Set the map's song, one of those in music.py."""
        pack_into('<I', self.image.data, self.at + MUSIC, song)

    def copy(self, field, key):
        """Take one field from another map."""
        source = find_map(self.image, key) + field
        self.image.data[self.at+field:self.at+field+4] = self.image.data[source:source+4]

    def close_exits_to(self, key):
        """Take out the exits that lead to one map."""
        closed = self.exits_to(key)
        self.list_exits([at for at in self.exits() if at not in closed])

    def add_exit(self, record):
        self.list_exits([*self.exits(), self.image.put(record)])

    def list_exits(self, exits):
        graphics = self.image.follow(self.image.follow(self.at + GRAPHICS))
        pack_into('<I', self.image.data, graphics + EXIT_COUNT, len(exits))
        self.image.point(graphics + EXITS, self.image.put(pointers(exits)))

    def save(self):
        image = self.image
        loaded = len(self.exits()) + sum(when == ALWAYS for when, _ in self.regions)
        if loaded > LOADED_LIMIT:
            raise ValueError(f'{loaded} regions and exits on one map')
        image.data[self.at + REGION_COUNT] = len(self.regions)
        image.data[self.at + PEOPLE_COUNT] = len(self.people)
        image.point(self.at + REGIONS, image.put(b''.join(pack('<2I', *r) for r in self.regions)))
        image.point(self.at + PEOPLE, image.put(pointers(at - BASE for at in self.people)))


def open_place(image, text, key):
    """A map with its retail story taken out."""
    place = Place(image, text, key)
    place.clear()
    return place


def tune(image, kind, like=None, **numbers):
    """Set an enemy type's numbers, optionally copying another type first."""
    at = ENEMY_TYPES + ENEMY_SIZE*kind
    if like is not None:
        model = ENEMY_TYPES + ENEMY_SIZE*like
        image.data[at:at+ENEMY_SIZE] = image.data[model:model+ENEMY_SIZE]
    for name, value in numbers.items():
        layout, field = ENEMY_NUMBERS[name]
        pack_into(layout, image.data, at + field, value)
