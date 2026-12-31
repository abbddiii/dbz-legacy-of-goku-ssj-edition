"""Every enemy type of the story, in one list.

A type is a row of numbers in the game: health, strength, experience and what the enemy does. The
chapters set them with tune() in places.py. The build stops if two names share a type.
"""
from registry import by_number

# The original's own enemies in the woods. Other types copy how they fight.
BOMBERS, BANDITS, GUNMEN, MERCENARIES = 8, 15, 44, 75
# Never on a map here. Others fight like them.
CYBORGS, DESTROYERS = 17, 20

# The rest are the original's too, but nothing in this story meets them as they were.
RADITZ_TYPE = 30
STRAY_TYPE, THIEF_TYPE = 81, 74  # Wolves by the river, and the pterodactyl.
ZOMBIE_TYPE, SNAKE_TYPE, ROBBER_TYPE, WOLF_TYPE = 66, 71, 72, 73
SAIBAMAN_TYPE, NAPPA_TYPE, APE_TYPE, VEGETA_TYPE = 47, 48, 62, 70
SOLDIER_TYPES = 92, 93, 94  # Plain, horned and blue.
RECOOME_TYPE, BURTER_TYPE, JEICE_TYPE, GINYU_TYPE = 97, 98, 99, 101
LEADER_TYPE, GENERAL_TYPE, COMMANDER_TYPE = 87, 95, 113  # Frieza's officers.
GUARD_TYPE = 100  # The soldiers and weaker officers beside those three.
FRIEZA_TYPES = 102, 103, 104, 105  # One for each form.
TOURNAMENT_TYPES = 86, 78, 90  # Raditz, Nappa and Piccolo at the World Tournament.
CHAMPION_TYPES = 91, 10, 122  # Ginyu, Vegeta and Frieza there, for a champion.
PTERODACTYL_TYPE, DINOSAUR_TYPE = 82, 83  # On Namek.
# In the woods. The wolves there are BANDITS.
VIPER_TYPE, SQUIRREL_TYPE, CRAB_TYPE = 84, 85, 88
WOODS_PTERODACTYL_TYPE, WOODS_DINOSAUR_TYPE = 89, 96
CLOUD_TYPE = 57  # Angry spirits in HFIL. In Buu's Fury they are ghosts, who hit from far away.

NAMES = by_number(globals())
