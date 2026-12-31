"""Every map of the story, by group and number, in one list.

Buu's Fury has a table of maps, and each group of them is one region. `python tools/atlas.py` shows
which ones are taken. The build stops if two names share a map.
"""
from registry import by_number

# The whole Earth, seen from the air.
EARTH = (0, 50)

# The sky full of stars in which the story begins. Buu's Fury shows its own first lines there.
STARS = (0, 3)

# Kame House.
ISLAND, DOWNSTAIRS, UPSTAIRS = (5, 1), (5, 2), (5, 3)

# Goku's home and the way to Raditz.
HOME = (2, 8)
HOUSE = KITCHEN, LIVING_ROOM, HALL, GOHANS_ROOM, BEDROOM = tuple((2, n) for n in range(1, 6))
WOODS = [(2, n) for n in range(9, 15)]
STUMP, WISE_MANS_HOUSE = (2, 16), (2, 47)  # Between the last two clearings.
RADITZ_CRATER = (6, 16)

# The forest village and the river.
VILLAGE, HUT = (15, 1), (15, 33)
FOREST, FORK, CLIFFS, POND = (15, 2), (15, 3), (15, 4), (15, 7)
STONE_CLEARINGS = [(15, 5), (15, 6), (15, 8)]  # On the way from the cliffs to the river.
RIVER, NESTING_BANK, LAIR = (15, 9), (15, 10), (15, 11)
HOLLOW = (1, 13)  # Where the flowers grow. A clearing on Grand Kai's planet in Buu's Fury.

# The Other World.
OFFICE, BACK_ROOM, OUTSIDE_OFFICE = (1, 3), (1, 4), (1, 5)  # King Yemma's.
SNAKES_HEAD, SNAKE_WAY = (1, 2), (1, 1)
HFIL_LANDING, BEND, LEDGE, LAKE, SHORE = (18, 1), (18, 2), (18, 3), (18, 5), (18, 6)
ORCHARD, GROVE = (18, 9), (18, 11)
SIDE_PATHS = [(18, 12), (18, 13), (18, 14)]
KAIS_PLANET, KAIS_HOUSE = (1, 14), (1, 15)  # In place of two more clearings.
LOOKOUT = (6, 1)

# Pepper Town, two streets of Hercule City, and the woods north of it, where a school was.
TOWN, STREET, NORTH_WOODS = (3, 1), (3, 2), (3, 10)
CAFE, BANK, WORKSHOP, MOTHERS_HOME, ANNOUNCERS_HOME = (3, 20), (3, 5), (3, 6), (3, 21), (3, 22)

# The wastelands.
WASTES = (20, 1)
SKIPPED_WASTES = (20, 2), (20, 5)  # First and last of Buu's Fury's wastelands that Goku passes by.
CAMP, BATTLEFIELD, ARMY_BASE = (20, 6), (20, 7), (20, 10)

# Capsule Corporation, and the ship to Namek in its gravity chamber.
LAB, GOKUS_SHIP = (4, 31), (4, 25)

# Namek takes the maps inside a monster. Only ones without moving parts are used.
NAMEK_LANDING, OLD_HOUSE, ROOFLESS, BROKEN = (21, 2), (21, 3), (21, 5), (21, 7)
TEMPLE_GATE, TEMPLE, VALLEY = (21, 8), (21, 9), (21, 10)
PAST_VALLEY = (21, 11)  # Before Goku came, while the player is Vegeta. It has no exits.
WATCH = (21, 14)  # The ship's crater while Goku heals and the player is Gohan. No exits either.
ISLANDS, SHIP_CRATER = (21, 12), (21, 13)  # Frieza's ship stands in the crater.
CORRIDOR, CHAMBER, THRONE, ARMORY = (21, 15), (21, 16), (21, 17), (21, 18)
OUTPOST, BARRACKS, EMPTY_HOUSE = (21, 19), (21, 21), (20, 8)
PLAINS, DYING_PLAINS = (21, 23), (21, 25)

# The World Tournament after the ending, where Buu's Fury has its own.
TOURNAMENT_LANDING, GROUNDS, COURTYARD = (7, 1), (7, 2), (7, 3)
INFIRMARY, WAITING_ROOM, ARENA = (7, 4), (7, 5), (7, 6)

# Out of reach, because the ways there are closed or lead elsewhere. A new place can have one.
CITY, CAVE, DEEP_WOODS = (2, 33), (2, 90), (2, 15)
FAR_BANKS, DEEPER = [(15, 18), (15, 17)], (15, 12)
HFIL_LEDGES, HFIL_BRIDGE, HFIL_FALLS = (18, 4), (18, 7), (18, 8)  # Goku can't cross these.
MAZE = (18, 10)  # Nor the spikes here.
PALACE, CLEARING = (6, 2), (1, 12)
CITY_NORTH, CITY_EAST, CITY_WEST = (3, 3), (3, 4), (3, 14)
SHOP, AIRSHIP = (0, 91), (0, 55)

# The maps of The Legacy of Goku that some of these get.
ORIGINALS = {STUMP: 5, WISE_MANS_HOUSE: 6, KAIS_PLANET: 13, KAIS_HOUSE: 14, NORTH_WOODS: 16,
             MOTHERS_HOME: 18, ANNOUNCERS_HOME: 19, WORKSHOP: 20, BANK: 21, ARMY_BASE: 22, BATTLEFIELD: 23,
             NAMEK_LANDING: 24, OLD_HOUSE: 25, ROOFLESS: 26, BROKEN: 27, TEMPLE_GATE: 28,
             TEMPLE: 29, VALLEY: 30, PAST_VALLEY: 30, ISLANDS: 31, BARRACKS: 32, OUTPOST: 33,
             SHIP_CRATER: 34, WATCH: 34, EMPTY_HOUSE: 35, CORRIDOR: 36, CHAMBER: 37, THRONE: 38,
             ARMORY: 39, PLAINS: 40, DYING_PLAINS: 41}

NAMES = by_number(globals(), 'HOUSE', 'ORIGINALS', single=tuple)

if __name__ == '__main__':
    for (group, number), name in sorted(NAMES.items()):
        print(f'{group:2}, {number:2}  {name}')
