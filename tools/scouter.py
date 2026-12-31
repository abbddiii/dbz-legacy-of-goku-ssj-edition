"""Who the Scouter knows. It lists everyone the player has scanned, with a line about them."""
from struct import pack

import cast
import enemies
import namek
import ship
from art import Look
from places import PLACE_NAMES as TEXTS
from scanned import ROW_COUNT, keep_scans

ROWS, ROW_SIZE = 0x74D380, 16
FIRST_TEXT, LAST_TEXT = 0x3DA, 0x4A1  # The original's names and descriptions of enemies.
# Where the Scouter gets a person's numbers. A person who never fights shows question marks.
UNKNOWN, GOKU = -1, -2
YEMMAS_HELPERS = Look(304, 161), Look(305, 162)
# What lies around is no person, and can't be scanned.
THINGS = (cast.BEAM, cast.MAGAZINE, cast.HERB, *cast.ARTIFACTS, cast.CAPSULE, cast.FLOWERS,
          cast.BOAT, cast.STEPPING_STONE, cast.EGG, cast.NEST, *cast.SAPLINGS,
          cast.NAMEK_TREE, *cast.CLASH, cast.SMALL_HERB,
          cast.BARRIER, cast.BIG_FISH, cast.SENZU_BAG)


def looks(*people):
    return [(look, UNKNOWN) for look in people]


# A name, a description, and each look with the enemy type that has its numbers. Everyone is listed
# in the order Goku meets them. A new look also needs a line at the end of SAVED in scanned.py.
ENTRIES = [
    ('Goku', 'Goku trained under Master Roshi and lives in the mountains with his wife Chi-Chi '
             'and their son Gohan. He never turns down a good fight or a good meal.',
     [(look, GOKU) for look in (cast.GOKU, cast.DEAD_GOKU, cast.SUPER_GOKU)]),
    ('Master Roshi', 'Also known as the Turtle Hermit. He trained Goku and Krillin, and he '
                     'invented the Kamehameha.', looks(cast.ROSHI)),
    ('Turtle', "Master Roshi's oldest friend. He once lost his way for a year, until Goku carried "
               'him back to the sea.', looks(cast.TURTLE)),
    ('Krillin', "Goku's best friend. They trained together under Master Roshi.",
     looks(cast.KRILLIN, cast.ARMORED_KRILLIN)),
    ('Bulma', "A brilliant inventor. She built the Dragon Radar and was Goku's first friend.",
     looks(cast.BULMA)),
    ('Gohan', "Goku and Chi-Chi's son. He would rather read than fight, but there is a great "
              'power hidden in him.',
     looks(cast.GOHAN, cast.YOUNG_GOHAN, cast.ARMORED_GOHAN, cast.PLAYED_GOHAN)),
    ('Chi-Chi', "Goku's wife and Gohan's mother. She is the daughter of the Ox-King.",
     looks(cast.CHICHI)),
    ('Raditz', "A Saiyan warrior, and Goku's older brother.",
     [(cast.RADITZ, enemies.RADITZ_TYPE), (cast.RADITZ, enemies.TOURNAMENT_TYPES[0]),
      (cast.FALLEN_RADITZ, UNKNOWN)]),
    ('Tien', 'He was once a rival of Goku and is now a loyal friend. He has a third eye.',
     looks(cast.TIEN)),
    ('Chiaotzu', 'A small fighter with psychic powers. He is always near Tien.',
     looks(cast.CHIAOTZU)),
    ('Yamcha', 'Once a desert bandit, and now a friend of Goku. He invented the Wolf Fang Fist.',
     looks(cast.YAMCHA)),
    ('Puar', "A cat who can change shape. Puar is Yamcha's best friend.", looks(cast.PUAR)),
    ('Old Man', 'An old man who lives out in the woods.', looks(cast.WISE_MAN)),
    ('Neko', "The old man's cat. Neko likes to wander off.", looks(cast.NEKO)),
    ('Sue', 'A girl from the forest village. She likes to climb the cliffs.', looks(cast.SUE)),
    ('Cory', 'A boy from the forest village. He is fond of Sue.', looks(cast.CORY)),
    ("Sue's Father", 'He lives in the forest village and worries about his daughter.',
     looks(cast.SUES_FATHER)),
    ('Villager', 'She lives in the forest village.', looks(cast.APRON_MOTHER)),
    ('Wolf', 'A wild wolf. It hunts in a pack.',
     [(cast.WOLF, enemies.WOLF_TYPE), (cast.WOLF, enemies.BANDITS),
      (cast.WOLF, enemies.STRAY_TYPE)]),
    ('Snake', 'It hides in the grass of the woods.', [(cast.VIPER, enemies.VIPER_TYPE)]),
    ('Squirrel', 'It gets angry when somebody comes near its nuts.',
     [(cast.SQUIRREL, enemies.SQUIRREL_TYPE)]),
    ('Giant Crab', "It lives by the lake near Goku's house. Gohan likes to feed it.",
     [(cast.CRAB, enemies.CRAB_TYPE)]),
    ('Pterodactyl', 'A flying dinosaur that nests high up on the cliffs.',
     [(cast.PTERODACTYL, enemies.THIEF_TYPE),
      (cast.PTERODACTYL, enemies.WOODS_PTERODACTYL_TYPE)]),
    ('Piccolo', 'Once an enemy of Goku. He joined him to fight Raditz, and he trained Gohan.',
     [(cast.PICCOLO, UNKNOWN), (cast.PICCOLO, enemies.TOURNAMENT_TYPES[2])]),
    ('King Yemma', 'A giant ogre who judges everyone who enters the Other World.',
     looks(cast.YEMMA)),
    ('Ogre', 'One of the ogres who keep the Other World in order for King Yemma.',
     looks(*YEMMAS_HELPERS)),
    ('Kami', 'The guardian of Earth. He lives on the Lookout and made the Dragon Balls.',
     looks(cast.KAMI)),
    ('Princess Snake', 'She lives in a castle on Snake Way, and she likes to eat her guests.',
     [(cast.PRINCESS_SNAKE, enemies.SNAKE_TYPE)]),
    ('Attendant', 'Keeps the files in HFIL, and is always behind.', looks(cast.ATTENDANT)),
    ('Mez', 'An ogre who guards HFIL with Goz.', looks(cast.MEZ)),
    ('Goz', 'An ogre who guards HFIL with Mez. He is proud of how fast he runs.',
     looks(cast.GOZ)),
    ('Living Dead', 'When there is no more room in HFIL, the dead will walk.',
     [(cast.ZOMBIE, enemies.ZOMBIE_TYPE)]),
    ('Angry Spirit', 'A soul who has waited in line for too long.',
     [(cast.CLOUD, enemies.CLOUD_TYPE)]),
    ('Spirit', 'A soul who lives in the Other World.', looks(cast.SPIRIT)),
    ('King Kai', 'The guardian of the North Galaxy. He is a great teacher of martial arts, and '
                 'his jokes are terrible.', looks(cast.KING_KAI)),
    ('Bubbles', 'An ape who lives with King Kai. He is hard to catch.', looks(cast.BUBBLES)),
    ('Gregory', 'A talking cricket who lives with King Kai. He is faster than Bubbles.',
     looks(cast.GREGORY)),
    ('Mr. Popo', 'He has served the guardian of Earth for longer than anyone can remember.',
     looks(cast.POPO)),
    ('Korin', 'A wise cat who lives at the top of Korin Tower. He grows Senzu Beans.',
     looks(cast.KORIN)),
    ('Inventor', 'A man of science who lives in Pepper Town.', looks(cast.INVENTOR)),
    ('Townsperson', 'One of the people of Pepper Town.', looks(*cast.TOWNSPEOPLE)),
    ('Robber', 'He came to Pepper Town to rob the bank.', [(cast.ROBBER, enemies.ROBBER_TYPE)]),
    ('Police Officer', 'He keeps Pepper Town safe, as well as he can.', looks(cast.POLICE)),
    ('Boy', 'He likes to play outside, and sometimes that gets him into trouble.',
     looks(cast.LOST_BOY)),
    ('Mother', 'She worries when her son stays out too long.', looks(cast.MOTHER)),
    ('Saibaman', 'A green creature that the Saiyans grow from seeds.',
     [(cast.SAIBAMAN, enemies.SAIBAMAN_TYPE)]),
    ('Yajirobe', 'He carries a sword and is always hungry. He would rather not fight.',
     looks(cast.YAJIROBE)),
    ('Nappa', 'A Saiyan warrior who came to Earth with Vegeta. He is huge, strong and cruel.',
     [(cast.NAPPA, enemies.NAPPA_TYPE), (cast.NAPPA, enemies.TOURNAMENT_TYPES[1]),
      (cast.FALLEN_NAPPA, UNKNOWN)]),
    ('Vegeta', 'The prince of the Saiyans. He wants the Dragon Balls so that he can live '
               'forever.',
     [(cast.VEGETA, enemies.VEGETA_TYPE), (cast.VEGETA, enemies.CHAMPION_TYPES[1]),
      (cast.FALLEN_VEGETA, UNKNOWN), (cast.NAMEK_VEGETA, UNKNOWN),
      (cast.PLAYED_VEGETA, UNKNOWN), (cast.FALLEN_NAMEK_VEGETA, UNKNOWN)]),
    ('Great Ape', 'A Saiyan with a tail turns into this under a full moon. It makes him ten times '
                  'as strong.', [(cast.GREAT_APE, enemies.APE_TYPE), (cast.GOHAN_APE, UNKNOWN)]),
    ('Dr. Brief', "Bulma's father, and the president of Capsule Corporation.",
     looks(cast.BRIEF)),
    ('Namekian', 'The people of Namek live in peace. They drink only water.',
     looks(cast.NAMEKIAN, cast.GARDENER, cast.OLD_NAMEKIAN, cast.ELDER, cast.YOUNG_NAMEKIAN)),
    ("Frieza's Soldier", 'He came to Namek with Frieza to find the Dragon Balls.',
     [*namek.SOLDIERS.items(), (cast.HORNED_SOLDIER, enemies.GUARD_TYPE)]),
    ('Recoome', 'The strongest arm of the Ginyu Squad. He likes to pose before he fights.',
     [(cast.RECOOME, enemies.RECOOME_TYPE), (cast.FALLEN_RECOOME, UNKNOWN)]),
    ('Burter', 'He says that he is the fastest fighter in the universe.',
     [(cast.BURTER, enemies.BURTER_TYPE), (cast.FALLEN_BURTER, UNKNOWN)]),
    ('Jeice', 'The red member of the Ginyu Squad. He fights side by side with Burter.',
     [(cast.JEICE, enemies.JEICE_TYPE), (cast.FALLEN_JEICE, UNKNOWN)]),
    ('Captain Ginyu', "The leader of the Ginyu Squad, and Frieza's most trusted fighter.",
     [(cast.GINYU, enemies.GINYU_TYPE), (cast.GINYU, enemies.CHAMPION_TYPES[0]),
      (cast.FALLEN_GINYU, UNKNOWN)]),
    ('Frieza', 'He rules much of the universe and sells the planets he conquers. He can change '
               'his shape to become stronger.',
     [*zip(cast.FRIEZA, enemies.FRIEZA_TYPES), (cast.FRIEZA[3], enemies.CHAMPION_TYPES[2]),
      (cast.FALLEN_FRIEZA, UNKNOWN)]),
    ('Soldier', 'One of the few left of the Northern army.', looks(*cast.ARMY)),
    ('Nurse', 'She looks after the people of Pepper Town, and after anyone who passes by.',
     looks(cast.NURSE)),
    ("Frieza's Officer", "He leads Frieza's soldiers and guards his ship.",
     [*((officer.who, officer.kind) for officer in ship.OFFICERS),
      (cast.SQUAD_LEADER, enemies.GUARD_TYPE), (cast.GENERAL, enemies.GUARD_TYPE),
      *((officer.fallen, UNKNOWN) for officer in ship.OFFICERS)]),
    ('Announcer', 'He has announced the World Tournament since Goku was a kid.',
     looks(cast.ANNOUNCER)),
    ('Namek Pterodactyl', 'It nests on the cliffs of Namek, and chases whoever comes close.',
     [(cast.NAMEK_PTERODACTYL, enemies.PTERODACTYL_TYPE)]),
    ('Dinosaur', 'It eats plants, but hates to be woken up.',
     [(cast.DINOSAUR, enemies.WOODS_DINOSAUR_TYPE), (cast.DINOSAUR, enemies.DINOSAUR_TYPE),
      (cast.SMALL_DINOSAUR, enemies.DINOSAUR_TYPE)]),
]


def add_scouter(image):
    """Replace the original's list, which has room for ROW_COUNT looks.

    A row is the text numbers of a name and a description, a sprite, a portrait and an enemy type.
    """
    rows, text = [], FIRST_TEXT
    for name, about, people in ENTRIES:
        for words in name, about:
            image.point(TEXTS + 4*text, image.put(f'{words}\0'.encode('utf-16le')))
            text += 1
        rows += [pack('<2H3i', text - 2, text - 1, look.sprite, look.portrait, kind)
                 for look, kind in people]
    if len(rows) > ROW_COUNT or text > LAST_TEXT + 1:
        raise ValueError('Too many people for the Scouter')
    keep_scans(image, [(look.sprite, kind) for _, _, people in ENTRIES for look, kind in people])
    # The game reads every row, and finds the first of two that are the same.
    rows += rows[-1:]*(ROW_COUNT - len(rows))
    image.data[ROWS:ROWS + ROW_COUNT*ROW_SIZE] = b''.join(rows)
