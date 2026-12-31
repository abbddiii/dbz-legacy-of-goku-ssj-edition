"""Play as Vegeta for a while: he meets the Ginyu Squad just before Goku reaches the valley.

docs/NAMEK.md has the plan, and party.py the switch between characters.
"""
from atlas import PAST_VALLEY as PAST, VALLEY
from cast import (BLUE_SOLDIER, HORNED_SOLDIER, KRILLIN, NAMEK_VEGETA, PLAYED_VEGETA, RECOOME,
                  SOLDIER, YOUNG_GOHAN)
from enemies import RECOOME_TYPE
from flags import (RECOOME_CAME, SAW_SQUAD, SOLDIERS_CAME, SOLDIERS_DOWN, VEGETA_DONE,
                   VEGETA_FOUGHT, VEGETA_LOST)
from ginyu import START as GOKU_START
from lessons import key
from music import CANYON, DANGER, TOURNAMENT
from namek import SOLDIERS, open_original
from party import VEGETA, Fall, Member, describe_skill, leave_goku, return_to_goku, set_member
from places import NAME_FIELD, Place
from script import (HEAVY_BLOW, LEFT, PLAYER, RIGHT, Say, When, blast, both, face, flag, heal,
                    lie_down, play_music, play_sound, raise_flag, say, travel, unset, wait, walk,
                    when_true)

ENERGY_BLAST, GALLICK_GUN = 7, 10  # The second is the Final Flash in Buu's Fury.
PLAYED = Member(VEGETA, row=26, look=PLAYED_VEGETA, level=14, health=170, energy=90,
                stats=(14, 24, 22, 50), skills=(ENERGY_BLAST, GALLICK_GUN))
# The Final Flash's smallest beam, a color for each pixel, and what makes it violet.
BEAM = slice(0x75F82C, 0x75FE2C)
VIOLET = bytes.maketrans(bytes((5, 29, 30)), bytes((88, 156, 148)))

ARRIVAL, FIGHTING_SPOT = (536, 472), (520, 472)
FRIENDS = {KRILLIN: (584, 496), YOUNG_GOHAN: (600, 464)}
SQUAD = list(zip((SOLDIER, HORNED_SOLDIER, BLUE_SOLDIER), ((424, 432), (440, 504), (392, 472))))
RECOOME_SPOT = 432, 464

FALL = Fall(
    both(flag(SOLDIERS_CAME), unset(VEGETA_DONE)),
    b''.join(map(raise_flag, (*SOLDIERS_DOWN, RECOOME_CAME, VEGETA_LOST, VEGETA_FOUGHT)))
    + heal() + travel(PAST, *FIGHTING_SPOT))


def look_back(valley):
    """Goku's first step into the valley leads to what happened there before."""
    valley.scene([
        wait(30), Say(0, 'A little earlier, in the same valley...'),
        leave_goku(PLAYED) + travel(PAST, *ARRIVAL)],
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
        raise_flag(VEGETA_DONE) + return_to_goku(PLAYED)
        + travel(VALLEY, *GOKU_START)], over)


def add_vegeta(image, text, alge):
    set_member(image, PLAYED)
    describe_skill(image, GALLICK_GUN, 'Gallick Gun',
                   'Hold the B Button to charge it, and let go to fire.')
    image.data[BEAM] = image.data[BEAM].translate(VIOLET)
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
