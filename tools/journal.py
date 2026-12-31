"""The journal's goals: the next step of the story, and the side quests Goku has heard of."""
from struct import pack_into, unpack_from

import frieza
import ginyu
import heights
import namek
import otherworld
import river
import saiyans
import saplings
import ship
import sidequests
import story
import village
from script import EQUAL, NO, PUSH, both, flag, put_script, unset

ROWS, ROW_COUNT, ROW_SIZE = 0x720564, 40, 16
NAMES, FIRST_NAME = 0x6BCE8, 0x266  # The menus' text pointers, and the first goal among them.
STORY, OPTIONAL = 0, 2  # The mark beside a goal.

# Each goal and the flag that completes it. The next one shows up then.
STORY_GOALS = [
    ('Say hello to Bulma, Krillin and Gohan at Kame House', story.RADITZ_LANDED),
    ('Follow Raditz through the woods near home', story.FOUND_RADITZ),
    ('Defeat Raditz and save Gohan', story.RADITZ_DEAD),
    ('Talk to King Yemma', story.MET_YEMMA),
    ("Follow Snake Way to King Kai's planet", otherworld.FELL),
    ('Help the assistant in HFIL, then race Goz the ogre', otherworld.CAUGHT_GOZ),
    ("Trade King Yemma's fruit for the way to King Kai", otherworld.LEFT_HFIL),
    ('Train with King Kai: catch Bubbles, then Gregory', otherworld.TRAINED),
    ('Ask Kami the way, and go through Pepper Town to the wastelands', saiyans.LANDED),
    ('Go north through the wastelands to Gohan and Krillin', saiyans.FOUND_SAIYANS),
    ('Defeat Nappa', saiyans.NAPPA_DEAD),
    ('Talk to Vegeta and defeat him', saiyans.ENDED),
    ('Ask Dr. Brief for his ship and fly to Namek', namek.LANDED),
    ('Find the temple north of the ruined village', namek.SAW_TEMPLE),
    ('Put the three artifacts back in the temple', namek.TEMPLE_DONE),
    ("Leave through the temple's north hall and find Gohan", ginyu.ARRIVED),
    ('Defeat the Ginyu Squad', ginyu.SQUAD_DONE),
    ("Find Frieza's ship, east of the islands, and get in", ship.REGROUPED),
    ("Rest in the rejuvenation chamber on Frieza's ship", ship.RESTED),
    ("Leave Frieza's ship and find Frieza", frieza.FACED),
    ('Defeat Frieza', story.HOME_AGAIN),
]


def same(first, second):
    """True while both flags are down or both are up."""
    return flag(first) + flag(second) + bytes([EQUAL])


# Goku can't go back for a quest while these are false.
ON_ISLAND = same(story.TRUCE, story.HOME_AGAIN)
IN_WOODS = same(story.RADITZ_DEAD, story.HOME_AGAIN)
NEAR_TOWN = same(saiyans.LANDED, story.HOME_AGAIN)
IN_HFIL = unset(otherworld.LEFT_HFIL)
ON_NAMEK = unset(frieza.FACED)
# Each quest, the flags that begin and complete it, and when it can be done.
QUESTS = [
    ("Find Master Roshi's three magazines", sidequests.ASKED_FOR_MAGAZINES,
     sidequests.RETURNED_MAGAZINES, ON_ISLAND),
    ("Find the old man's cat Neko", sidequests.ASKED_FOR_NEKO, sidequests.RETURNED_NEKO,
     IN_WOODS),
    ('Bring Chi-Chi the big fish from the lake', story.CAUGHT_FISH, story.ATE_FISH, IN_WOODS),
    ('Look for Sue on the cliffs north of the village', village.ASKED_FOR_SUE,
     village.SUE_HOME, IN_WOODS),
    ('Bring Cory flowers for Sue', village.ASKED_FOR_FLOWERS, village.GAVE_FLOWERS, IN_WOODS),
    ("Get the boy's boat out of the pond", village.ASKED_FOR_BOAT, village.RETURNED_BOAT,
     IN_WOODS),
    ('Find three flat stones for the old man by the river', river.ASKED_FOR_STONES,
     river.CROSSED, IN_WOODS),
    ("Bring back the pterodactyl's stolen egg", river.ASKED_FOR_EGG, river.EGG_HOME, IN_WOODS),
    ('Find the three lost spirits in HFIL', sidequests.ASKED_FOR_SPIRITS,
     sidequests.RETURNED_SPIRITS, IN_HFIL),
    ('Beat Raditz once more in HFIL', otherworld.FOUND_BROTHER, otherworld.REMATCH_OVER, IN_HFIL),
    ('Stop the robbers in Pepper Town', sidequests.HEARD_OF_ROBBERS, sidequests.SAVED_BANK,
     NEAR_TOWN),
    ('Find the boy in the North woods', sidequests.ASKED_FOR_BOY, sidequests.BOY_HOME, NEAR_TOWN),
    ('Plant the four saplings on Namek', saplings.ASKED_FOR_TREES, saplings.SAVED_TREES,
     ON_NAMEK),
    ('Find who fled from the empty house on Namek', heights.MISSED_BOY, heights.BOY_HOME,
     ON_NAMEK),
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
