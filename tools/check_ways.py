"""Check every map of build/start.gba that Goku can reach.

Every way in must set him down where he can stand, nobody may block his way for good, and the
Scouter must know everyone there. No map may ask for furniture it doesn't have, or hold more people
and animals than the game has room for. This reads the build and needs no emulator. The scripted
player only walks forward through the story, so a bad way back would go unseen without this.
"""
import re
import struct

from art import FIRST_SPRITE, FRAME_BYTES, SPRITES
from atlas import OFFICE
from earth import LANDINGS
from emulator import check, read_build
from maps import BARRIER_LIST, BARRIERS, FURNITURE, STEP
from places import (ALWAYS, DOOR, ENEMY, GRAPHICS, MAP_COUNT, MAP_SIZE, MAPS, PERSON, Place,
                    find_map)
from rom import BASE, SIZE, Image
from scouter import ENTRIES, THINGS
from script import NATIVE, PUSH_MANY
from story import ISLAND
from tools.webfoot.formats import map_collision

TRAVEL = 118  # The script command.
ROOM = 22*1024  # With 25 KB of those who are always there, some text boxes never open.
GUARD = OFFICE, (112, 240)  # An ogre keeps Goku from King Yemma's door on purpose.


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


def floor(image, key):
    """The cells where Goku can stand. He takes up two, and this names the left one."""
    record = image.word(image.follow(find_map(image, key) + GRAPHICS))
    grid = map_collision.read_grid(bytes(image.data), record, map_collision.WALK).grid
    return {(x, y) for x in range(255) for y in range(256)
            if map_collision.walkable(grid, x, y) and map_collision.walkable(grid, x + 1, y)}


def shallow_exits(image, key, ground):
    """Exits that begin at the last pixel Goku can reach, with how far he gets into them. He can
    walk two pixels at a time, so he may stop right in front of such an exit."""
    for at in Place(image, None, key).exits():
        left, top, right, bottom = struct.unpack_from('<4H', image.data, at + 8)
        dx, dy = (n//16 for n in STEP[image.data[at+16] & 3])
        depths = []
        for x, y in ground:
            if (x + dx, y + dy) not in ground:  # A wall stops him here.
                deep = {(1, 0): 8*x - left, (-1, 0): right - 1 - 8*x,
                        (0, 1): 8*y - top, (0, -1): bottom - 1 - 8*y}[dx, dy]
                beside = top <= 8*y < bottom if dx else left <= 8*x < right
                if beside and 0 <= deep < (right - left if dx else bottom - top):
                    depths.append(deep)
        if depths and max(depths) < 2:
            yield key, tuple(image.data[at+17:at+19]), max(depths)


def cells(spot):
    """A spot between cells counts for either."""
    return {(x, y) for x in {spot[0]//8, round(spot[0]/8)} for y in {spot[1]//8, round(spot[1]/8)}}


def reach(ground, start):
    """The part of the ground that Goku can walk to."""
    found = start & ground
    todo = list(found)
    while todo:
        x, y = todo.pop()
        for cell in (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1):
            if cell in ground and cell not in found:
                found.add(cell)
                todo.append(cell)
    return found


def blockers(image, key, spot, ground):
    """People who are always there and keep Goku from an exit, a region or someone else."""
    place, data = Place(image, None, key), image.data
    areas = [struct.unpack_from('<4H', data, at + 8)
             for at in (*place.exits(), *(record - BASE for _, record in place.regions))]
    people = [(image.word(at + 4), struct.unpack_from('<2H', data, at + 8))
              for at in (address - BASE for address in place.people) if image.word(at) == PERSON]
    areas += [(x - 16, y - 24, x + 17, y + 25) for _, (x, y) in people]
    everywhere = reach(ground, cells(spot))
    goals = [goal for left, top, right, bottom in areas if (goal := {
        (x, y) for x, y in everywhere if left < 8*x + 8 and 8*x < right
        and top < 8*y + 8 and 8*y < bottom})]
    for when, (x, y) in people:
        if when == ALWAYS and (key, (x, y)) != GUARD:
            taken = {(a, b) for a, b in ground if abs(8*a - x) < 14 and abs(8*b - y) < 10}
            around = {(a, b) for a, b in everywhere if abs(8*a - x) <= 16 and abs(8*b - y) <= 24}
            left = reach(ground - taken, cells(spot))
            if any(goal != around and not goal & left for goal in goals):
                yield key, spot, (x, y)


def strangers(image, key):
    """The people and enemies on a map that the Scouter does not know, by sprite and enemy type."""
    known = {(look.sprite, kind) for _, _, people in ENTRIES for look, kind in people}
    faces = {sprite for sprite, _ in known} | {look.sprite for look in THINGS}
    for at in (address - BASE for address in Place(image, None, key).people):
        if image.word(at) == PERSON and image.word(at + 16) not in faces:
            yield key, image.word(at + 16)
        if image.word(at) == ENEMY and (image.word(at + 16), image.word(at + 8)) not in known:
            yield key, image.word(at + 16), image.word(at + 8)


def crowd(image, key):
    """The space set aside for a frame of everyone who is always on a map."""
    sprites = image.follow(SPRITES)
    return sum(struct.unpack_from('<H', image.data, FRAME_BYTES + image.follow(
        sprites + 4*(image.word(at + 16) - FIRST_SPRITE)))[0]
               for at in (address - BASE for address in Place(image, None, key).people)
               if image.word(at) in (PERSON, ENEMY) and image.word(at + 4) == ALWAYS)


def lost_barriers(image, at):
    """Barriers of the map in one row that belong to furniture it does not have."""
    furniture = image.word(image.follow(image.follow(at + GRAPHICS)) + FURNITURE)
    for n in range(image.data[at + BARRIERS]):
        if image.data[image.follow(at + BARRIER_LIST) + 8*n + 4] >= furniture:
            yield tuple(image.data[at:at+2])


def main():
    _, raw = read_build()
    image = Image(raw)
    maps = image.follow(MAPS)
    known = {tuple(raw[at:at+2]) for at in range(maps, maps + MAP_COUNT*MAP_SIZE, MAP_SIZE)}
    ways = {(key, spot, 'a script') for key, spot in travels(raw) if key in known}
    ways |= {(key, landing.spot, 'the air') for key, landing in LANDINGS.items()}
    todo, seen = [ISLAND, *(key for key, _, _ in ways)], set()
    while todo:
        if (key := todo.pop()) not in seen:
            seen.add(key)
            for place, spot in doors(image, key):
                todo.append(place)
                if spot:
                    ways.add((place, spot, key))
    floors = {key: floor(image, key) for key, _, _ in ways}
    bad = [way for way in sorted(ways, key=str) if not cells(way[1]) & floors[way[0]]]
    print(f'{len(seen)} maps and {len(ways)} ways in')
    check('Goku can stand wherever he arrives', not bad, bad)
    blocked = [who for key, spot, _ in sorted(ways, key=str)
               for who in blockers(image, key, spot, floors[key])]
    check('nobody stands in his way', not blocked, blocked)
    shallow = [way for key in sorted(seen) for way in shallow_exits(image, key, floor(image, key))]
    check('no exit begins at the last pixel', not shallow, shallow)
    unknown = [who for key in sorted(seen) for who in strangers(image, key)]
    check('the Scouter knows everyone', not unknown, unknown)
    full = {key: size for key in seen if (size := crowd(image, key)) > ROOM}
    check('no map is too crowded', not full, full)
    lost = [key for at in range(maps, maps + MAP_COUNT*MAP_SIZE, MAP_SIZE)
            for key in lost_barriers(image, at)]
    check('every barrier has its furniture', not lost, lost)


if __name__ == '__main__':
    main()
