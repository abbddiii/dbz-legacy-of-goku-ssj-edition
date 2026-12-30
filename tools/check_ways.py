"""Check every map of build/start.gba that Goku can reach.

Every way in must set him down where he can stand, and the Scouter must know everyone there. This
reads the build and needs no emulator. The scripted player only walks forward through the story, so
a bad way back would go unseen without this.
"""
import re
import struct

from check_story import map_collision
from emulator import check, read_build
from maps import STEP
from places import (DOOR, ENEMY, GRAPHICS, MAP_COUNT, MAP_SIZE, MAPS, PERSON, Place,
                    find_map)
from rom import BASE, SIZE, Image
from scouter import ENTRIES, THINGS
from script import NATIVE, PUSH_MANY
from story import ISLAND

TRAVEL = 118  # The script command.


def numbers(data, at, count):
    """Read push_many operands. Return them and the place behind them."""
    found = []
    for _ in range(count):
        value = data[at] & 127
        while data[at] & 128:
            at += 1
            value = value << 7 | data[at] & 127
        at += 1
        found.append(-(value >> 1) if value & 1 else value >> 1)
    return found, at


def travels(data):
    """Every (map, spot) that the scripts added after the original game send Goku to."""
    found = set()
    for start in re.finditer(re.escape(bytes([PUSH_MANY, 5])), data[SIZE:-64]):
        (group, number, _, x, y), end = numbers(data, SIZE + start.end(), 5)
        if data[end:end+2] == bytes([NATIVE, TRAVEL]):
            found.add(((group, number), (x, y)))
    return found


def doors(image, key):
    """Where the exits of a map lead. The spot is None where they join two maps' edges."""
    data = image.data
    for at in Place(image, None, key).exits():
        x, y = struct.unpack_from('<2h', data, at + 20)
        dx, dy = STEP[data[at+16] & 3]
        yield tuple(data[at+17:at+19]), (x + dx, y + dy) if image.word(at) == DOOR else None


def can_stand(image, key, spot):
    record = image.word(image.follow(find_map(image, key) + GRAPHICS))
    grid = map_collision.read_grid(bytes(image.data), record, map_collision.WALK).grid
    # He takes up two cells, and a spot between cells counts for either.
    return any(map_collision.walkable(grid, x, y) and map_collision.walkable(grid, x + 1, y)
               for x in {spot[0]//8, round(spot[0]/8)} for y in {spot[1]//8, round(spot[1]/8)})


def strangers(image, key):
    """The people and enemies on a map that the Scouter does not know, by sprite and enemy type."""
    known = {(look.sprite, kind) for _, _, people in ENTRIES for look, kind in people}
    faces = {sprite for sprite, _ in known} | {look.sprite for look in THINGS}
    for at in (address - BASE for address in Place(image, None, key).people):
        if image.word(at) == PERSON and image.word(at + 16) not in faces:
            yield key, image.word(at + 16)
        if image.word(at) == ENEMY and (image.word(at + 16), image.word(at + 8)) not in known:
            yield key, image.word(at + 16), image.word(at + 8)


def main():
    _, raw = read_build()
    image = Image(raw)
    maps = image.follow(MAPS)
    known = {tuple(raw[at:at+2]) for at in range(maps, maps + MAP_COUNT*MAP_SIZE, MAP_SIZE)}
    ways = {(key, spot, 'a script') for key, spot in travels(raw) if key in known}
    todo, seen = [ISLAND, *(key for key, _, _ in ways)], set()
    while todo:
        if (key := todo.pop()) not in seen:
            seen.add(key)
            for place, spot in doors(image, key):
                todo.append(place)
                if spot:
                    ways.add((place, spot, key))
    bad = [way for way in sorted(ways, key=str) if not can_stand(image, *way[:2])]
    print(f'{len(seen)} maps and {len(ways)} ways in')
    check('Goku can stand wherever he arrives', not bad, bad)
    unknown = [who for key in sorted(seen) for who in strangers(image, key)]
    check('the Scouter knows everyone', not unknown, unknown)


if __name__ == '__main__':
    main()
