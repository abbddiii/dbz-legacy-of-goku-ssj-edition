"""Play as Vegeta for a while: he meets the Ginyu Squad just before Goku reaches the valley.

docs/NAMEK.md has the plan. The game keeps a record of its own for each character, so Goku's level,
stats and skills stay as they are. Only the bag is shared, and Goku's is put away meanwhile. The
valley of that time is a map of its own without exits or a save pad, so Vegeta can't walk into the
rest of the story, and no save is ever made as him.
"""
from struct import pack, pack_into

from atlas import PAST_VALLEY as PAST, VALLEY
from cast import (BLUE_SOLDIER, HORNED_SOLDIER, KRILLIN, NAMEK_VEGETA, PLAYED_VEGETA, RECOOME,
                  SOLDIER, YOUNG_GOHAN)
from enemies import RECOOME_TYPE
from flags import (RECOOME_CAME, SAW_SQUAD, SOLDIERS_CAME, SOLDIERS_DOWN, VEGETA_DONE,
                   VEGETA_FOUGHT, VEGETA_LOST)
from frieza import APPEARANCES, APPEARANCE_SIZE
from ginyu import START as GOKU_START
from kaioken import NEXT_LOOK, NO_LOOK, SKILLS, SKILL_SIZE, SPRITE
from lessons import key
from music import CANYON, DANGER, TOURNAMENT
from namek import SOLDIERS, open_original
from otherworld import COMMANDS
from places import PLACE_NAMES as TEXTS, NAME_FIELD, Place
from rom import BASE
from script import (END, HEAVY_BLOW, LEFT, PLAYER, PUSH, RIGHT, SCRIPT, SKIP_IF_ZERO, Say, When,
                    blast, both, call, face, flag, heal, lie_down, play_music, play_sound,
                    raise_flag, say, travel, unset, wait, walk, when_true)

# Characters are numbered as in Buu's Fury, where each has a row of defaults and a record in the
# save. A row is level, health, energy, four stats, a look, and up to seven skills with their count.
GOKU, VEGETA = 0, 4
DEFAULTS, DEFAULTS_SIZE, SET_DEFAULTS = 0x6FDA4C, 18, 0x1339C
RECORDS, RECORD_SIZE = 0x3001068 + 0x4F8, 0x68
VEGETA_LOOK, PORTRAIT_BYTES = 26, slice(16, 22)
ENERGY_BLAST, GALLICK_GUN = 7, 10  # The second is the Final Flash in Buu's Fury.
LEVEL, HEALTH, ENERGY, STATS = 14, 170, 90, (14, 24, 22, 50)
SKILL_WORDS = {8: 'Gallick Gun', 10: 'Hold the B Button to charge it, and let go to fire.'}

# The Final Flash's smallest beam, a color for each pixel, and what makes it violet.
BEAM, VIOLET = slice(0x75F82C, 0x75FE2C), bytes.maketrans(bytes((5, 29, 30)), bytes((88, 156, 148)))
# The conversation that ends the game when the player falls. Its steps name each other by number.
DEFEAT, DEFEAT_STEPS = 0x77C5A4, 10

# Script commands. The last is the original's for merging two characters, which nobody does here.
PLAY_AS, ADD_MEMBER, REMOVE_MEMBER, PUT_BAG_AWAY = 149, 151, 152, 168
BAG, BAG_SIZE = 0x3001068 + 2, 60  # The last of the original's 83 items never turn up here.
# In the record of someone who is never in this story, behind the health that the game refills.
SPARE = RECORDS + 8*RECORD_SIZE + 0x2C

ARRIVAL, FIGHTING_SPOT = (536, 472), (520, 472)
FRIENDS = {KRILLIN: (584, 496), YOUNG_GOHAN: (600, 464)}
SQUAD = list(zip((SOLDIER, HORNED_SOLDIER, BLUE_SOLDIER), ((424, 432), (440, 504), (392, 472))))
RECOOME_SPOT = 432, 464


def add_bag_command(image):
    """Make a command that puts Goku's bag away and makes Vegeta anew, or gives the bag back.

    Vegeta starts from the defaults each time, because a save from an older build still has those of
    Buu's Fury for him, at level 75.
    """
    code = bytes.fromhex(
        '10b5 0168 0139 0160 8900 4018 4468'  # Pop the operand into r4.
        '0c49 0c4a 3c23 002c 0dd0'  # The bag, its spare place and its size. 0 gives it back.
        '013b 04d4 c85c d054 0020 c854 f8e7'  # Move each count and leave none.
        '0848 0849 094a 10bc 08bc 9e46 1047'  # Go on to the routine that sets the defaults.
        '013b 02d4 d05c c854 fae7 10bd')
    while len(code) % 4:
        code += bytes.fromhex('c046')
    routine = image.put(code + pack(
        '<5I', BAG, SPARE, RECORDS + VEGETA*RECORD_SIZE, BASE + DEFAULTS + VEGETA*DEFAULTS_SIZE,
        BASE + SET_DEFAULTS + 1))
    image.point(COMMANDS + 4*PUT_BAG_AWAY, routine + 1)


def become(who, other):
    """Hand the game over to another character. A map has to load after this."""
    return call(ADD_MEMBER, who) + call(REMOVE_MEMBER, other) + call(PLAY_AS, who)


def set_vegeta(image):
    skills = ENERGY_BLAST, GALLICK_GUN
    pack_into('<BxHH4B2B2B', image.data, DEFAULTS + DEFAULTS_SIZE*VEGETA, LEVEL, HEALTH, ENERGY,
              *STATS, VEGETA_LOOK, len(skills), *skills)
    look = APPEARANCES + APPEARANCE_SIZE*VEGETA_LOOK
    pack_into('<H', image.data, look + SPRITE, PLAYED_VEGETA.sprite)
    image.data[look+NEXT_LOOK] = NO_LOOK
    for at in range(look + PORTRAIT_BYTES.start, look + PORTRAIT_BYTES.stop):
        image.data[at] = PLAYED_VEGETA.portrait
    for field, words in SKILL_WORDS.items():
        number = int.from_bytes(image.data[SKILLS+SKILL_SIZE*GALLICK_GUN+field:][:2], 'little')
        image.point(TEXTS + 4*number, image.put(words.encode('utf-16-le') + bytes(2)))
    image.data[BEAM] = image.data[BEAM].translate(VIOLET)


def go_on_after_defeat(image):
    """Let the story go on when Vegeta falls, because Recoome beats him either way."""
    steps = [image.word(DEFEAT + 4*n) for n in range(DEFEAT_STEPS)]
    first, ours = DEFEAT_STEPS, DEFEAT_STEPS + 1
    playing = both(flag(SOLDIERS_CAME), unset(VEGETA_DONE))
    # A script that leaves a number behind goes on at that step.
    check = (pack('<HB', first, SCRIPT) + playing
             + bytes([SKIP_IF_ZERO, 0, 5, PUSH, ours, END, END]))
    lost = b''.join(map(raise_flag, (*SOLDIERS_DOWN, RECOOME_CAME, VEGETA_LOST, VEGETA_FOUGHT)))
    script = (pack('<HB', ours + 1, SCRIPT) + wait(60) + lost + heal()
              + travel(PAST, *FIGHTING_SPOT) + bytes([END]))
    steps += [steps[0], BASE + image.put(script), 0]
    steps[0] = BASE + image.put(check)
    image.repoint(DEFEAT, image.put(pack(f'<{len(steps)}I', *steps)))


def look_back(valley):
    """Goku's first step into the valley leads to what happened there before."""
    valley.scene([
        wait(30), Say(0, 'A little earlier, in the same valley...'),
        call(PUT_BAG_AWAY, 1) + become(VEGETA, GOKU) + travel(PAST, *ARRIVAL)],
        both(unset(VEGETA_DONE), unset(SAW_SQUAD)))


def meet_soldiers(past):
    past.scene([
        face(PLAYER, LEFT) + face(KRILLIN, LEFT) + face(YOUNG_GOHAN, LEFT) + wait(30),
        say(KRILLIN, "Soldiers! They must have felt our power. Vegeta, what now?"),
        say(NAMEK_VEGETA, 'Three of them? Frieza insults me. Stand back, and try not to die.'),
        say(YOUNG_GOHAN, 'Krillin... is he helping us?'),
        say(NAMEK_VEGETA, 'I am clearing my path, boy. You happen to stand behind it.'),
        Say(0, f'You are Vegeta now! {key("A")} punches and kicks. {key("L")} changes to his '
               f'Gallick Gun, and {key("B")} fires it.'),
        raise_flag(SOLDIERS_CAME) + travel(PAST, *FIGHTING_SPOT)], unset(SOLDIERS_CAME))
    for down, (who, spot) in zip(SOLDIERS_DOWN, SQUAD):
        past.person(who, spot, when=unset(SOLDIERS_CAME))
        others = [flag(other) for other in SOLDIERS_DOWN if other != down]
        past.enemy(SOLDIERS[who], who, spot, both(flag(SOLDIERS_CAME), unset(down)),
                   raise_flag(down) + when_true(
                       both(*others), wait(60) + heal() + travel(PAST, *FIGHTING_SPOT)))


def fight_recoome(past):
    down = both(*map(flag, SOLDIERS_DOWN))
    arriving = both(down, unset(RECOOME_CAME))
    past.person(RECOOME, RECOOME_SPOT, when=arriving)
    past.scene([
        play_music(DANGER) + face(PLAYER, LEFT) + face(KRILLIN, LEFT) + face(YOUNG_GOHAN, LEFT)
        + wait(30),
        say(RECOOME, 'RE-COOOOOME! That looked like fun! Can I play too?'),
        say(NAMEK_VEGETA, 'The Ginyu Squad... So Frieza is afraid after all.'),
        say(KRILLIN, 'The what squad? Vegeta, are your hands shaking?'),
        say(NAMEK_VEGETA, 'Take the boy and get back. NOW!'),
        raise_flag(RECOOME_CAME) + travel(PAST, *FIGHTING_SPOT)], arriving)
    fighting = both(flag(RECOOME_CAME), unset(VEGETA_FOUGHT))
    past.scene([play_music(TOURNAMENT)], fighting)
    past.enemy(RECOOME_TYPE, RECOOME, RECOOME_SPOT, fighting,
               raise_flag(VEGETA_FOUGHT) + wait(60) + travel(PAST, *FIGHTING_SPOT))


def fall(past):
    """Recoome was only playing, and the story goes back to Goku."""
    over = both(flag(VEGETA_FOUGHT), unset(VEGETA_DONE))
    past.person(RECOOME, RECOOME_SPOT, when=over)
    past.scene([
        play_music(DANGER) + face(PLAYER, LEFT) + face(RECOOME, RIGHT) + wait(40),
        When(unset(VEGETA_LOST),
             say(NAMEK_VEGETA, 'Hah... hah... So much for the best that Frieza has.'),
             say(RECOOME, 'Phew! That tickled! You even tore my suit. Now it is my turn!'),
             say(NAMEK_VEGETA, 'Impossible! That was everything I had!')),
        When(flag(VEGETA_LOST),
             say(RECOOME, 'RE-COOOOOME! Is that all? I was only warming up!'),
             say(NAMEK_VEGETA, 'I am... the prince... of all Saiyans...')),
        walk(RECOOME, FIGHTING_SPOT[0] - 24, FIGHTING_SPOT[1], 300),
        play_sound(HEAVY_BLOW) + lie_down() + wait(40),
        say(YOUNG_GOHAN, 'VEGETA! Krillin, we have to do something!'),
        say(KRILLIN, "We hold out, that's what. I feel somebody coming. Somebody really strong!"),
        say(YOUNG_GOHAN, "It's Dad!"),
        blast(wait(40)),
        raise_flag(VEGETA_DONE) + become(GOKU, VEGETA) + call(PUT_BAG_AWAY, 0)
        + travel(VALLEY, *GOKU_START)], over)


def add_vegeta(image, text, alge):
    add_bag_command(image)
    set_vegeta(image)
    go_on_after_defeat(image)
    past = open_original(image, text, alge, PAST, [], song=CANYON)
    past.copy(NAME_FIELD, VALLEY)
    for friend, spot in FRIENDS.items():
        past.person(friend, spot)
    meet_soldiers(past)
    fight_recoome(past)
    fall(past)
    past.save()
    valley = Place(image, text, VALLEY)
    look_back(valley)
    valley.save()
