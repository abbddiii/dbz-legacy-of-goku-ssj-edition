"""Play as Gohan for a while: he keeps Frieza busy while Goku heals in the ship.

docs/NAMEK.md has the plan, party.py the switch between characters, and ship.py how it begins.
"""
from atlas import CHAMBER, SHIP_CRATER, WATCH
from cast import (ARMORED_GOHAN, ARMORED_KRILLIN, BLUE_SOLDIER, FALLEN_NAMEK_VEGETA, FRIEZA,
                  HORNED_SOLDIER, PLAYED_GOHAN)
from enemies import FRIEZA_TYPES
from flags import (FRIEZA_CAME, GOHAN_DONE, GOHAN_FOUGHT, GOHAN_LOST, GUARDS_CAME, GUARDS_DOWN)
from lessons import key
from music import DANGER, DOOM, TYRANT
from namek import SOLDIERS, open_original
from party import GOHAN, Fall, Member, describe_skill, return_to_goku, set_member
from places import NAME_FIELD
from script import (HEAVY_BLOW, LEFT, PLAYER, RIGHT, Say, When, blast, both, face, flag, heal,
                    lie_down, play_music, play_sound, raise_flag, say, travel, unset, wait, walk,
                    when_true)

ENERGY_BLAST, MASENKO = 7, 17  # The second is the Masenkoha in Buu's Fury.
PLAYED = Member(GOHAN, row=10, look=PLAYED_GOHAN, level=14, health=140, energy=110,
                stats=(14, 24, 21, 50), skills=(ENERGY_BLAST, MASENKO))

START, RIVAL = (208, 232), (288, 240)
KRILLINS_SPOT, VEGETAS_SPOT, WAY_WEST = (184, 208), (240, 168), (72, 264)
GUARDS = list(zip((HORNED_SOLDIER, BLUE_SOLDIER), ((280, 200), (272, 288))))
BESIDE_CHAMBER = 116, 124

FALL = Fall(
    both(flag(GUARDS_CAME), unset(GOHAN_DONE)),
    b''.join(map(raise_flag, (*GUARDS_DOWN, FRIEZA_CAME, GOHAN_LOST, GOHAN_FOUGHT)))
    + heal() + travel(WATCH, *START))


def meet_guards(watch):
    arriving = unset(GUARDS_CAME)
    watch.person(ARMORED_KRILLIN, KRILLINS_SPOT, when=arriving)
    watch.scene([
        play_music(DANGER) + face(PLAYER, RIGHT) + face(ARMORED_KRILLIN, RIGHT)
        + face(FRIEZA[0], LEFT) + wait(30),
        say(ARMORED_KRILLIN, "Vegeta is down! It was over in a minute... Gohan, what do we do?"),
        say(ARMORED_GOHAN, "Dad needs more time. And nobody's watching the Dragon Balls!"),
        say(ARMORED_GOHAN, "Go make the wish, Krillin. I'll keep him busy."),
        say(ARMORED_KRILLIN, 'Are you CRAZY? That is FRIEZA!'),
        say(ARMORED_GOHAN, 'I know. Hurry!'),
        walk(ARMORED_KRILLIN, *WAY_WEST, 250),
        say(FRIEZA[0], 'They leave me a child? How insulting. Men, get rid of him.'),
        Say(0, f'You are Gohan now! {key("A")} punches and kicks. {key("L")} changes to his '
               f'Masenko, and {key("B")} aims and throws it.'),
        raise_flag(GUARDS_CAME) + travel(WATCH, *START)], arriving)
    for down, (who, spot) in zip(GUARDS_DOWN, GUARDS):
        watch.person(who, spot, when=arriving)
        others = [flag(other) for other in GUARDS_DOWN if other != down]
        watch.enemy(SOLDIERS[who], who, spot, both(flag(GUARDS_CAME), unset(down)),
                    raise_flag(down) + when_true(
                        others[0], wait(60) + heal() + travel(WATCH, *START)))


def fight_frieza(watch):
    down = both(*map(flag, GUARDS_DOWN))
    arriving = both(down, unset(FRIEZA_CAME))
    watch.scene([
        play_music(DANGER) + face(PLAYER, RIGHT) + face(FRIEZA[0], LEFT) + wait(30),
        say(FRIEZA[0], 'Good help is so hard to find. Run along, boy. I have a wish to make.'),
        say(ARMORED_GOHAN, "You hurt the Namekians. You hurt Vegeta. You hurt EVERYBODY!"),
        say(ARMORED_GOHAN, "I'm not running anymore!"),
        raise_flag(FRIEZA_CAME) + travel(WATCH, *START)], arriving)
    fighting = both(flag(FRIEZA_CAME), unset(GOHAN_FOUGHT))
    watch.scene([play_music(TYRANT)], fighting)
    watch.enemy(FRIEZA_TYPES[0], FRIEZA[0], RIVAL, fighting,
                raise_flag(GOHAN_FOUGHT) + wait(60) + travel(WATCH, *START))
    # Before that he watches.
    watch.person(FRIEZA[0], RIVAL, when=unset(FRIEZA_CAME))


def end_watch(watch):
    """The wish draws Frieza away, and the story goes back to Goku."""
    over = both(flag(GOHAN_FOUGHT), unset(GOHAN_DONE))
    watch.person(FRIEZA[0], RIVAL, when=over)
    watch.scene([
        play_music(DANGER) + face(PLAYER, RIGHT) + face(FRIEZA[0], LEFT) + wait(40),
        When(unset(GOHAN_LOST),
             say(FRIEZA[0], 'My lip... A CHILD made me bleed! Playtime is over.')),
        When(flag(GOHAN_LOST),
             say(FRIEZA[0], 'Is that all the rage you have? What a pity.')),
        walk(FRIEZA[0], START[0] + 24, START[1], 300),
        play_sound(HEAVY_BLOW) + lie_down() + wait(40),
        say(ARMORED_GOHAN, "Dad... I can't... get up..."),
        say(FRIEZA[0], 'Any last words? Hm? Why is the sky so dark?'),
        blast(wait(40)),
        say(FRIEZA[0], 'The dragon! That bald one is stealing MY WISH! NOOO!'),
        walk(FRIEZA[0], *WAY_WEST, 300),
        say(ARMORED_GOHAN, 'You did it, Krillin... Hurry up, Dad.'),
        raise_flag(GOHAN_DONE) + heal() + return_to_goku(PLAYED)
        + travel(CHAMBER, *BESIDE_CHAMBER)], over)


def add_gohan(image, text, alge):
    set_member(image, PLAYED)
    describe_skill(image, MASENKO, 'Masenko',
                   'Hold the B Button to aim, and let go to throw it there.')
    watch = open_original(image, text, alge, WATCH, [], song=DOOM)
    watch.copy(NAME_FIELD, SHIP_CRATER)
    watch.person(FALLEN_NAMEK_VEGETA, VEGETAS_SPOT)
    meet_guards(watch)
    fight_frieza(watch)
    end_watch(watch)
    watch.save()
