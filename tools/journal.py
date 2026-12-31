"""The journal's goals: the next step of the story, and the side quests Goku has heard of."""
from struct import pack_into, unpack_from

import flags
from script import EQUAL, NO, PUSH, both, flag, put_script, unset

ROWS, ROW_COUNT, ROW_SIZE = 0x720564, 40, 16
NAMES, FIRST_NAME = 0x6BCE8, 0x266  # The menus' text pointers, and the first goal among them.
STORY, OPTIONAL = 0, 2  # The mark beside a goal.

# Each goal and the flag that completes it. The next one shows up then.
STORY_GOALS = [
    ('Say hello to Bulma, Krillin and Gohan at Kame House', flags.RADITZ_LANDED),
    ('Follow Raditz through the woods near home', flags.FOUND_RADITZ),
    ('Defeat Raditz and save Gohan', flags.RADITZ_DEAD),
    ('Talk to King Yemma', flags.MET_YEMMA),
    ("Follow Snake Way to King Kai's planet", flags.FELL),
    ('Help the assistant in HFIL, then race Goz the ogre', flags.CAUGHT_GOZ),
    ("Trade King Yemma's fruit for the way to King Kai", flags.LEFT_HFIL),
    ('Train with King Kai: catch Bubbles, then Gregory', flags.TRAINED),
    ('Ask Kami the way, and go through Pepper Town to the wastelands', flags.PICCOLO_DEAD),
    ('Go north through the wastelands to Gohan and Krillin', flags.FOUND_SAIYANS),
    ('Defeat Nappa', flags.NAPPA_DEAD),
    ('Talk to Vegeta and defeat him', flags.VEGETA_GONE),
    ('Ask Dr. Brief for his ship and fly to Namek', flags.LANDED_ON_NAMEK),
    ('Find the temple north of the ruined village', flags.SAW_TEMPLE),
    ('Put the three artifacts back in the temple. Two are on the cliffs outside', flags.TEMPLE_DONE),
    ("Leave through the temple's north hall and find Gohan", flags.SAW_SQUAD),
    ('Defeat the Ginyu Squad', flags.SQUAD_DONE),
    ("Find Frieza's ship, east of the islands, and get in", flags.REGROUPED),
    ("Rest in the rejuvenation chamber on Frieza's ship", flags.RESTED),
    ("Leave Frieza's ship and find Frieza", flags.FACED_FRIEZA),
    ('Defeat Frieza', flags.HOME_AGAIN),
]


def same(first, second):
    """True while both flags are down or both are up."""
    return flag(first) + flag(second) + bytes([EQUAL])


# Goku can't go back for a quest while these are false.
ON_ISLAND = same(flags.TRUCE, flags.HOME_AGAIN)
IN_WOODS = same(flags.RADITZ_DEAD, flags.HOME_AGAIN)
NEAR_TOWN = same(flags.PICCOLO_DEAD, flags.HOME_AGAIN)
IN_HFIL = unset(flags.LEFT_HFIL)
ON_NAMEK = unset(flags.FACED_FRIEZA)
# Each quest, the flags that begin and complete it, and when it can be done.
QUESTS = [
    ('Quiet the forest, so that the Old Wise Man shows the way', flags.MET_WISE_MAN,
     flags.FOREST_QUIET, IN_WOODS),
    ("Find Master Roshi's three magazines", flags.ASKED_FOR_MAGAZINES,
     flags.RETURNED_MAGAZINES, ON_ISLAND),
    ("Find the old man's cat Neko", flags.ASKED_FOR_NEKO, flags.RETURNED_NEKO,
     IN_WOODS),
    ('Bring Chi-Chi the big fish from the lake', flags.CAUGHT_FISH, flags.ATE_FISH, IN_WOODS),
    ('Look for Sue on the cliffs north of the village', flags.ASKED_FOR_SUE,
     flags.SUE_HOME, IN_WOODS),
    ('Bring Cory flowers for Sue', flags.ASKED_FOR_FLOWERS, flags.GAVE_FLOWERS, IN_WOODS),
    ("Get the boy's boat out of the pond", flags.ASKED_FOR_BOAT, flags.RETURNED_BOAT,
     IN_WOODS),
    ('Find three flat stones for the old man by the river', flags.ASKED_FOR_STONES,
     flags.CROSSED, IN_WOODS),
    ("Bring back the pterodactyl's stolen egg", flags.ASKED_FOR_EGG, flags.EGG_HOME, IN_WOODS),
    ('Find the three lost spirits in HFIL', flags.ASKED_FOR_SPIRITS,
     flags.RETURNED_SPIRITS, IN_HFIL),
    ('Beat Raditz once more in HFIL', flags.FOUND_BROTHER, flags.REMATCH_OVER, IN_HFIL),
    ('Stop the robbers in Pepper Town', flags.HEARD_OF_ROBBERS, flags.SAVED_BANK,
     NEAR_TOWN),
    ('Find the boy in the North woods', flags.ASKED_FOR_BOY, flags.BOY_HOME, NEAR_TOWN),
    ('Plant the four saplings on Namek', flags.ASKED_FOR_TREES, flags.SAVED_TREES,
     ON_NAMEK),
    ('Find who fled from the empty house on Namek', flags.MISSED_NAMEK_BOY, flags.NAMEK_BOY_HOME,
     ON_NAMEK),
    ('Win the World Tournament. The announcer in Pepper Town knows more',
     flags.HEARD_OF_TOURNAMENT, flags.WON_TOURNAMENT, flag(flags.STORY_OVER)),
]


def add_journal(image):
    """Replace the original's goals. They sit in a table with room for ROW_COUNT.

    A row is its mark, a text number and three scripts, which say whether to hide the goal, whether
    it is complete and whether to show it.
    """
    rows, begun = [], bytes([PUSH, 1])
    for goal, done in STORY_GOALS:
        rows.append((STORY, goal, flag(done), begun))
        begun = flag(done)
    for goal, asked, done, possible in QUESTS:
        rows.append((OPTIONAL, goal, flag(done), both(flag(asked), possible)))
    if len(rows) > ROW_COUNT:
        raise ValueError('Too many goals for the journal')
    never = image.put(NO)
    for n in range(ROW_COUNT):
        at = ROWS + n*ROW_SIZE
        if unpack_from('<H', image.data, at + 2)[0] != FIRST_NAME + n:
            raise ValueError('Unexpected journal row')
        scripts = never, never, never
        if n < len(rows):
            mark, goal, done, shown = rows[n]
            pack_into('<H', image.data, at, mark)
            image.point(NAMES + 4*(FIRST_NAME + n), image.put(f'{goal}\0'.encode('utf-16le')))
            scripts = never, put_script(image, done), put_script(image, shown)
        for i, script in enumerate(scripts):
            image.point(at + 4 + 4*i, script)
