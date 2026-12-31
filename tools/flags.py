"""Every save flag of the story and the side quests, in one list.

A save keeps one bit for each. `python tools/flags.py` shows which numbers are free. The build
stops if two names share a number, or if a number belongs to the engine.
"""
from registry import by_number

FIRST, LAST = 158, 447  # From 448 on, the engine marks each map that Goku has visited.
RETAIL = 223, *range(187, 216)  # Scripts of Buu's Fury use these.
# These belonged to its story. Nothing asks for them on the maps of ours.
REUSED = (28, *range(40, 43), *range(44, 47), 48, 49, *range(51, 54), *range(55, 73), 74,
          *range(77, 95), *range(96, 107), 108, 110, 111, 120, 122, 123, 126, 127, 129,
          *range(133, 137), 138, 139, *range(141, 147), *range(150, 158))

# Older saves may have these up, from things that are gone. Don't use them again.
RETIRED = 270, *range(286, 289), 343, 344, *range(380, 385), 397

# The story, up to King Yemma.
MET_BULMA, MET_KRILLIN, MET_GOHAN = 158, 159, 160
RADITZ_LANDED, GOHAN_TAKEN, TRUCE, LEFT_HOME = range(161, 165)
FOUND_RADITZ, RADITZ_BEATEN, RADITZ_DEAD, MET_YEMMA = range(165, 169)
PROLOGUE = 269  # Raised by the first lines of a new game.

# Snake Way, HFIL and King Kai.
LONG_WALK, FELL, LANDED_IN_HFIL, MET_MEZ = range(169, 173)
GOZ_LEFT_BEND, GOZ_LEFT_LEDGE, CAUGHT_GOZ, PICKED_FRUIT, LEFT_HFIL, MET_KAI = range(173, 179)
BUBBLES_RAN = range(179, 182)  # The last one means caught.
GREGORY_STARTED = 182
GREGORY_RAN = range(183, 186)
TRAINED, BACK_ON_EARTH = 216, 217

# The Saiyans.
PICCOLO_DEAD = 218  # Raised as Goku lands in the wastelands. Kami is gone until the wish.
FOUND_SAIYANS, NAPPA_BEATEN, NAPPA_DEAD, CHALLENGED = range(219, 223)
VEGETA_BEATEN, APE_BEATEN, TAIL_CUT, SPARED, VEGETA_GONE = range(224, 229)
GOHAN_CHANGED, GOHAN_BACK = 229, 304  # Between the tail and Vegeta's escape.
BEAMS_MET, APE_TALKED = 305, 307  # Before Vegeta changes, and before he attacks.
KAI_CALLED = 420  # Just before the battlefield.
SAW_CRAB = 421  # The big one by Goku's house.
MET_WISE_MAN, FOREST_QUIET = 422, 423  # He opens the way to Raditz.

# Namek, up to the temple.
MET_BRIEF, HEARD_KAI, LANDED_ON_NAMEK, MET_ELDER, SAW_TEMPLE = range(400, 405)
FOUND_ARTIFACTS, PLACED_ARTIFACTS, TEMPLE_DONE = range(405, 408), range(408, 411), 419
LOOTERS_BEATEN = range(230, 251)  # One for each soldier in the temple. Its pads reload the map.

# The Ginyu Squad.
SAW_SQUAD, CALLED_RECOOME, RECOOME_BEATEN, CALLED_PAIR = range(251, 255)
SOLDIERS_CAME, SOLDIERS_DOWN = 293, range(294, 297)  # While the player is Vegeta.
RECOOME_CAME, VEGETA_FOUGHT, VEGETA_DONE = range(297, 300)
VEGETA_LOST = 411  # He fell before Recoome did.
GUARDS_CAME, GUARDS_DOWN = 412, range(413, 415)  # While the player is Gohan.
FRIEZA_CAME, GOHAN_FOUGHT, GOHAN_DONE, GOHAN_LOST = range(415, 419)
BURTER_BEATEN, JEICE_BEATEN, CALLED_GINYU, GINYU_BEATEN, SQUAD_DONE = 255, 256, 257, 258, 260

# Frieza's ship, and the three officers around it.
SAW_ISLANDS, SAW_SHIP, REGROUPED, TOOK_ARMOR, RESTED = range(430, 435)
SHIP_DONE = 444
LEADER_BEATEN, GENERAL_BEATEN, COMMANDER_BEATEN = range(279, 282)
LEADER_HEARD, GENERAL_HEARD, COMMANDER_HEARD = range(282, 285)  # After his last words.
MORE_BEATEN = range(435, 439)  # The others, who say nothing.

# Frieza, the way home and the ending.
FACED_FRIEZA, KRILLIN_LOST, FRIEZA_BEATEN = 261, 265, 266
FORMS_BEATEN = range(262, 265)  # The first three.
FORMS_TALKED = range(273, 276)  # Each later form has had his say.
HOME_AGAIN = 267  # The wish. Kami and Piccolo are back.
STORY_OVER, MET_FRIENDS, FREE = 268, 271, 272
# The story from the start, with stronger enemies. That lowers every flag but the first of these.
SECOND_RUN, HEARD_OF_HOMEWORK = 388, 389

# What the lessons have explained.
LEARNED_TO_FIGHT, LEARNED_TO_FLY = 371, 396

# Side quests near home. ASKED_FOR puts a quest in the journal.
FOUND_MAGAZINES, RETURNED_MAGAZINES, ASKED_FOR_MAGAZINES = range(320, 323), 323, 362
FOUND_NEKO, RETURNED_NEKO, ASKED_FOR_NEKO = 326, 327, 363
ATE_WOODS_HERB = 336
CAUGHT_FISH, ATE_FISH = 398, 399

# The forest village and the river.
WOLVES_BEATEN = range(346, 349)
FOUND_SUE, SUE_HOME, ASKED_FOR_SUE = 349, 350, 366
PICKED_FLOWERS, GAVE_FLOWERS, ASKED_FOR_FLOWERS = 351, 352, 367
RETURNED_BOAT, ASKED_FOR_BOAT = 353, 368
FOUND_STONES, STONES_LAID, CROSSED, ASKED_FOR_STONES = range(354, 357), 357, 358, 369
THIEF_BEATEN, FOUND_EGG, EGG_HOME, ASKED_FOR_EGG = 359, 360, 361, 370
TAUGHT_FLARE = 378

# Around the Other World.
DANCED, BEAT_SNAKE, SNAKE_OVER = 328, 329, 330
SPIRITS_LED = range(276, 279)  # Goku has asked each one to come along.
SPIRITS_BACK = range(332, 335)  # Each one is with the attendant again.
ASKED_FOR_SPIRITS, RETURNED_SPIRITS = 331, 335
FOUND_BROTHER, BEAT_BROTHER, REMATCH_OVER = 300, 301, 302
TAUGHT_KAIOKEN, TAUGHT_SPIRIT_BOMB = 303, 306
MET_TIEN, MET_YAMCHA = 324, 325

# On the way to the Saiyans.
ON_ROAD, IN_TOWN = 385, 386
ROBBERS_BEATEN, SAVED_BANK, HEARD_OF_ROBBERS = range(337, 340), 340, 364
FOUND_BOY, BOY_HOME, ASKED_FOR_BOY = 341, 342, 365
FOUND_CAPSULE = 345  # In the North woods.
PASSED_QUIZ = 387

# On Namek.
PLANTED, SAVED_TREES, ASKED_FOR_TREES = range(372, 376), 376, 377
FOUND_BEANS, PICKED_NAMEK_HERB = (290, 291), 292

# The World Tournament after the story. The first two rows are lowered when it ends.
ROUNDS_TALKED = range(308, 311)
ROUNDS_WON = range(311, 314)
HEARD_OF_TOURNAMENT, WON_TOURNAMENT = 314, 315
STRONG_RIVALS, BEAT_CHAMPIONS = 316, 317  # The first is up while they are the ones to fight.

# In the places that herbs.py lists.
PICKED_HERBS = (*range(390, 396), *range(77, 95), *range(96, 104), *range(55, 64),
                *range(150, 158), *range(141, 147), 138, 139, *range(133, 137), 129, 127, 126,
                123, 122, 120, 111, 110, 289, 108, 74, 72, 71, 70, *range(51, 54), *range(40, 43))
PICKED_BEANS = 104, 105, 48, 49

NAMES = by_number(globals(), 'FIRST', 'LAST', 'RETAIL', 'REUSED', 'RETIRED')
for number, name in NAMES.items():
    if number in RETIRED:
        raise ValueError(f'Save flag {number} of {name} is up in older saves')
    if number in RETAIL or not (FIRST <= number <= LAST or number in REUSED):
        raise ValueError(f'Save flag {number} of {name} belongs to the engine')

if __name__ == '__main__':
    taken = {*NAMES, *RETAIL, *RETIRED}
    print('Free:', *(n for n in (*REUSED, *range(FIRST, LAST + 1)) if n not in taken))
