"""Everyone and everything that can stand on a map, by sprite and portrait number.

A portrait of 0 means none. tools/casting.py makes the new ones, and docs/CHARACTERS.md records
where each look comes from and how it differs.
"""
from art import Look

# Original art.
GOKU, DEAD_GOKU, SUPER_GOKU = Look(115, 57), Look(117, 57), Look(119, 60)
ROSHI, PICCOLO, YEMMA = Look(186, 97), Look(222, 112), Look(163, 88)
YAJIROBE = Look(299, 157)
TOWNSPEOPLE = Look(36, 14), Look(37, 15), Look(69, 21), Look(101, 33)
INVENTOR, ANNOUNCER = Look(19, 120), Look(18, 10)
TIEN, CHIAOTZU, YAMCHA, PUAR = Look(264, 135), Look(65, 19), Look(302, 159), Look(233, 118)
ZOMBIE = Look(170, 0)
KORIN, POPO, SPIRIT = Look(165, 89), Look(193, 99), Look(249, 124)
KING_KAI, BUBBLES, GREGORY = Look(161, 87), Look(40, 0), Look(135, 0)
BRIEF = Look(80, 26)
# New art, numbered in the order casting.py makes it.
KRILLIN, BULMA, GOHAN = Look(307, 163), Look(308, 164), Look(309, 165)
RADITZ, CHICHI, FALLEN_RADITZ = Look(310, 166), Look(311, 167), Look(312, 166)
BEAM = Look(313, 0)  # Piccolo's Special Beam Cannon moves like a character.
MEZ, GOZ, KAMI = Look(314, 168), Look(315, 169), Look(316, 170)
NAPPA, FALLEN_NAPPA = Look(317, 171), Look(318, 171)
VEGETA, FALLEN_VEGETA = Look(319, 172), Look(320, 172)
GREAT_APE, SAIBAMAN, YOUNG_GOHAN = Look(321, 173), Look(322, 0), Look(323, 174)
MAGAZINE, NEKO, WISE_MAN = Look(324, 0), Look(325, 175), Look(326, 176)
PRINCESS_SNAKE, ATTENDANT, HERB = Look(327, 177), Look(328, 178), Look(329, 0)
ROBBER, POLICE = Look(330, 179), Look(331, 180)
# On Namek.
NAMEKIAN, GARDENER = Look(332, 181), Look(333, 200)
OLD_NAMEKIAN, ELDER, YOUNG_NAMEKIAN = Look(334, 101), Look(335, 101), Look(336, 200)
SOLDIER, HORNED_SOLDIER, BLUE_SOLDIER = Look(337, 199), Look(338, 0), Look(339, 0)
ARTIFACTS = Look(340, 0), Look(341, 0), Look(342, 0)  # Red, green and blue.
# In Pepper Town and the North woods.
LOST_BOY, MOTHER, WOLF = Look(343, 182), Look(344, 183), Look(345, 0)
NAMEK_VEGETA = Look(346, 184)
ARMORED_KRILLIN, ARMORED_GOHAN = Look(347, 204), Look(348, 198)
RECOOME, BURTER, JEICE, GINYU = (Look(349 + n, 185 + n) for n in range(4))
FALLEN_RECOOME, FALLEN_BURTER, FALLEN_JEICE, FALLEN_GINYU = (
    Look(353 + n, 185 + n) for n in range(4))
FRIEZA = tuple(Look(357 + n, 189 + n) for n in range(4))  # His four forms.
FALLEN_FRIEZA = Look(361, 192)
# Lost by Capsule Corporation.
CAPSULE = Look(362, 0)
# In the forest village.
SUE, CORY, SUES_FATHER, APRON_MOTHER = (Look(363 + n, 193 + n) for n in range(4))
FLOWERS, BOAT, STEPPING_STONE = Look(367, 0), Look(368, 0), Look(369, 0)
PTERODACTYL, EGG, NEST = Look(370, 197), Look(371, 0), Look(372, 0)
# Baby trees on Namek. The two saplings look the same, and can be shown planted.
SAPLINGS, NAMEK_TREE = (Look(373, 0), Look(374, 0)), Look(375, 0)
GOHAN_APE = Look(376, 173)
# The left and right half of the Kamehameha against the Gallick Gun. See drawings.py for the poses.
CLASH = Look(377, 0), Look(378, 0)
# At the army base. The original has no portraits of them.
ARMY = tuple(Look(379 + n, 0) for n in range(3))
SMALL_HERB = Look(382, 0)
NURSE = Look(383, 201)
# Officers of Frieza's army, around his ship.
SQUAD_LEADER, GENERAL, COMMANDER = Look(384, 199), Look(385, 202), Look(386, 203)
FALLEN_LEADER, FALLEN_GENERAL, FALLEN_COMMANDER = Look(387, 199), Look(388, 202), Look(389, 203)
BARRIER, BIG_FISH, SENZU_BAG = Look(390, 0), Look(391, 0), Look(392, 0)
PLAYED_VEGETA = Look(393, NAMEK_VEGETA.portrait)  # The one the player controls on Namek.
PLAYED_GOHAN = Look(394, ARMORED_GOHAN.portrait)
FALLEN_NAMEK_VEGETA = Look(395, NAMEK_VEGETA.portrait)
DINOSAUR, TURTLE = Look(396, 0), Look(397, 0)
VIPER, SQUIRREL, CRAB = (Look(398 + n, 0) for n in range(3))
CLOUD = Look(401, 0)  # An angry spirit in HFIL.
# On Namek, where many live on one map and the big ones would not all fit.
NAMEK_PTERODACTYL, SMALL_DINOSAUR = Look(402, 0), Look(403, 0)
