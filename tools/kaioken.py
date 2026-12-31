"""The Kaio-ken, which King Kai teaches. It is a transformation like the Super Saiyan, in red.

Goku gathers power while the player holds B, and changes back when it runs out. It takes over the
skill and the look of Super Saiyan 3, which nobody here can reach. The Super Saiyan stays a skill
of its own, see frieza.py.
"""
from struct import pack, pack_into

import speed
from art import FRAME, STAND
from flags import TAUGHT_KAIOKEN, TAUGHT_SPIRIT_BOMB, TRAINED
from frieza import APPEARANCE_SIZE, APPEARANCES, SUPER_SAIYAN
from opening import rest_at_save_pads
from rom import BASE, pointers
from script import KAIOKEN, SPIRIT_BOMB, both, flag, learn_skill, raise_flag, unset, when_true

FORM, SPRITE, NEXT_LOOK, LAST_LOOK, NO_LOOK = 0, 14, 22, 23, 255  # Fields of a look's row.
CONTROLLER = slice(8, 12)
GOKU, SUPER_GOKU, LASTING_SUPER, RED_GOKU = 0, 3, 4, 5  # Rows of looks.
SKILLS, SKILL_SIZE, ROUTINES = 0x71DAFC, 24, slice(12, 20)
POWER_UP, CHANGE_BACK = 10, 11  # Animations.
# Frames of gathering power, 16 ticks each. A full bar takes them all, so fewer are faster.
STRAINING, GATHERING = 1, 5
# The aura has three pictures, which are not packed, and a list with 12 bytes for each.
AURA, AURA_SIZE, AURA_PICTURES = 0x752128, 1024, 3
AURA_LIST, AURA_ENTRY = 0x752D28, 12
# Where the original names Super Saiyan 3, explains it and names the form.
WORDS = {0x6D200: 'Kaio-ken', 0x6D498: 'Kaio-ken',
         0x6D204: 'Hold the B Button to gather power. Your attacks hit harder until it runs out.'}
GOKU_RECORD = 0x3001560  # In the save data in memory.
METER = GOKU_RECORD + 0x1E  # How much power is left.
RESTING = GOKU_RECORD + 4  # Runs down for 15 seconds after a change. Until then he can't again.
SPARE_CODE = 0x1A560  # Super Saiyan 3's own routine, which nothing uses any more.


def redden(color):
    red, green, blue = color
    return min(255, red*3//4 + 80), green*3//5, blue*11//20


def flame(color):
    """Turn the yellow of the aura into a red of the same brightness."""
    red, green, blue = color
    shade = green*7//20 + blue*3//5
    return red, shade, max(0, shade - 15)


def add_red_sprite(image, art, number):
    """Add a red copy of Goku. Return its number."""
    table = art.match(list(map(redden, art.palette)))
    header, goku = art.read_sprite(number)
    red = [at and art.copy_animation(at, table) for at in goku]

    def frame(animation, n):
        at = animation + 4 + FRAME*n
        return image.data[at:at+FRAME]

    # A Super Saiyan has an animation that Goku lacks, for when he changes back.
    red[CHANGE_BACK] = image.put(pack('<I', 4) + (frame(red[STAND], 0) + frame(goku[STAND], 0))*2)
    return art.put_sprite(header, red)


def gather_faster(image, art, number):
    """Let Goku gather a full bar in 80 ticks instead of 176, for either form.

    Bosses here come at him at once. He also turns blond in the original. Here only the aura tells
    the forms apart, and he keeps his hair until he changes.
    """
    at = art.read_sprite(number)[1][POWER_UP]
    strain = image.data[at+4+FRAME*STRAINING:][:FRAME]
    image.data[at:at+4+FRAME*GATHERING] = (
        pack('<I', GATHERING) + image.data[at+4:at+4+FRAME] + strain*(GATHERING - 1))


def add_red_aura(image, art):
    """Return the place of a red copy of the aura's list of pictures."""
    table = art.match(list(map(flame, art.palette)))
    entries = image.data[AURA_LIST:AURA_LIST+AURA_ENTRY*AURA_PICTURES]
    for n in range(AURA_PICTURES):
        at = AURA + AURA_SIZE*n
        picture = image.put(image.data[at:at+AURA_SIZE].translate(table))
        entries[AURA_ENTRY*n+8:AURA_ENTRY*(n+1)] = pointers([picture])
    return image.put(entries)


def tell_apart(image, red_aura):
    """Let the chosen skill decide which look and which aura a transformation brings."""

    # Goku's record is in r4 and his look's row in r7. Take the next look from the row, or a
    # Super Saiyan's if that skill is chosen.
    look = bytes.fromhex('607d 0019 407b 1428 b87d 00d1 0320 2075 7047')
    # Take the yellow aura's list to r7 if Super Saiyan is chosen, otherwise the red one's.
    aura = bytes.fromhex('0197 0449 4a7d 5218 527b 034f 142a 00d0 034f 7047 0000')
    code = look + aura + pack('<3I', GOKU_RECORD, BASE + AURA_LIST, BASE + red_aura)
    image.data[SPARE_CODE:SPARE_CODE+len(code)] = code
    image.call(0x1C35C, 'b87d' '2075', SPARE_CODE)
    image.call(0x1C4C8, '0197' '7b4f', SPARE_CODE + len(look))


def catch_up(image):
    """Teach at any save pad what Goku's own training did not have yet, in an older build."""
    rest_at_save_pads(image, b''.join(
        when_true(both(flag(TRAINED), unset(taught)), learn_skill(skill) + raise_flag(taught))
        for skill, taught in ((KAIOKEN, TAUGHT_KAIOKEN), (SPIRIT_BOMB, TAUGHT_SPIRIT_BOMB)))
        + speed.catch_up())


def add_kaioken(image, art):
    goku, model = (image.data[APPEARANCES + APPEARANCE_SIZE*n:][:APPEARANCE_SIZE]
                   for n in (GOKU, SUPER_GOKU))
    look = goku[:]
    look[FORM], look[CONTROLLER] = model[FORM], model[CONTROLLER]
    pack_into('<H', look, SPRITE, add_red_sprite(image, art, goku[SPRITE]))
    look[NEXT_LOOK], look[LAST_LOOK] = NO_LOOK, GOKU
    at = APPEARANCES + APPEARANCE_SIZE*RED_GOKU
    image.data[at:at+APPEARANCE_SIZE] = look
    # The Kaio-ken does not go with either Super Saiyan. The lasting one is for the last fight.
    for row, following in ((GOKU, RED_GOKU), (SUPER_GOKU, NO_LOOK), (LASTING_SUPER, NO_LOOK)):
        image.data[APPEARANCES + APPEARANCE_SIZE*row + NEXT_LOOK] = following

    skill, super_saiyan = (SKILLS + SKILL_SIZE*n for n in (KAIOKEN, SUPER_SAIYAN))
    routines = image.data[super_saiyan:super_saiyan+SKILL_SIZE][ROUTINES]
    image.data[skill+ROUTINES.start:skill+ROUTINES.stop] = routines
    tell_apart(image, add_red_aura(image, art))
    gather_faster(image, art, goku[SPRITE])
    catch_up(image)
    for at, words in WORDS.items():
        image.point(at, image.put(words.encode('utf-16-le') + bytes(2)))
