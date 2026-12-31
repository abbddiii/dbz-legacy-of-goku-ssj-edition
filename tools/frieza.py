"""The last fight on Namek, following The Legacy of Goku.

docs/NAMEK.md has the plan. Goku fights all four of Frieza's forms on the original's battlefield,
which loads again whenever someone changes. The last fight is on its other map, where Namek is
breaking apart. The story ends in homecoming.py.
"""
from struct import unpack_from

from art import FIRST_SPRITE, SPRITES
from atlas import DYING_PLAINS, NAMEK_LANDING, PLAINS, SHIP_CRATER
from cast import ARMORED_GOHAN, ARMORED_KRILLIN, FALLEN_FRIEZA, FRIEZA, GOKU, KING_KAI, SUPER_GOKU
from enemies import CYBORGS, FRIEZA_TYPES
from flags import (FACED_FRIEZA, FORMS_BEATEN, FORMS_TALKED, FRIEZA_BEATEN, HOME_AGAIN,
                   KRILLIN_LOST, SHIP_DONE)
from maps import wall_off
from music import DANGER, DOOM, LAST_FIGHT, TYRANT
from namek import open_original
from places import NAME_FIELD, Place, tune, until
from script import (DOWN, HEAVY_BLOW, LEFT, PLAYER, RIGHT, When, blast, both, face, first_choice,
                    flag, heal, play_music, play_sound, raise_flag, say, travel, unset, wait, walk,
                    wear)
from speed import faster
from steps import goku
from story import BEACH, ISLAND

SUPER_SAIYAN = 20  # The skill to transform.
# Rows of 24 bytes, one for each way a player's character can look.
APPEARANCES, APPEARANCE_SIZE = 0x6B82EC, 24
# Two columns of lava are drawn in front of the fighters: left, top, right and bottom.
LAVA = (192, 72, 304, 128), (600, 88, 712, 384)
# Where everyone stands, on open ground.
START, RIVAL = (264, 480), (344, 464)
FRIENDS = {ARMORED_KRILLIN: (176, 448), ARMORED_GOHAN: (168, 496)}

# Where Goku stops outside the ship, because he sees Frieza.
FRIEZA_IN_SIGHT = 150, 220, 232, 320


def set_enemies(image):
    for kind, level, hp, experience, strength, power, endurance in (
            (FRIEZA_TYPES[0], 12, 300, 400, 15, 13, 11),
            (FRIEZA_TYPES[1], 13, 360, 500, 17, 14, 12),
            (FRIEZA_TYPES[2], 14, 460, 600, 18, 16, 13),
            (FRIEZA_TYPES[3], 17, 800, 2000, 18, 17, 13)):
        tune(image, kind, like=CYBORGS, level=level, hp=hp, experience=experience,
             strength=strength, power=power, endurance=endurance)


def keep_super_saiyan(image):
    """Give Goku a Super Saiyan look that lasts until the story changes it.

    The engine undoes the usual one after a scene, or when its energy runs out. This one takes the
    place of the look with a halo, which the story never shows.
    """
    plain, living, halo = (APPEARANCES + APPEARANCE_SIZE*row for row in (0, 3, 4))
    data, sprites = image.data, image.follow(SPRITES)
    sprite, lasting = (unpack_from('<H', data, row + 14)[0] for row in (living, halo))
    data[halo:halo+APPEARANCE_SIZE] = data[living:living+APPEARANCE_SIZE]
    # The flags, the rules it follows, its own sprite number, and no other look to go back to.
    data[halo] = data[plain]
    data[halo+8:halo+12] = data[plain+8:plain+12]
    data[halo+14:halo+16] = lasting.to_bytes(2, 'little')
    data[halo+23] = data[plain+23]
    source, target = (sprites + 4*(number - FIRST_SPRITE) for number in (sprite, lasting))
    data[target:target+4] = data[source:source+4]


def leave_ship(image, text):
    """The way to Frieza opens beside his ship, close to a save pad."""
    crater = Place(image, text, SHIP_CRATER)
    crater.scene([
        goku('There he is, out on the plains. What a terrible power!'),
        goku('Gohan and Krillin are right behind me. I should rest first, then fly from the '
             'front of the ship.')],
        both(flag(SHIP_DONE), unset(FACED_FRIEZA)), area=FRIEZA_IN_SIGHT)
    crater.desk([
        When(flag(SHIP_DONE),
             goku('Frieza is waiting for me out there.\n'
                  '- Fly to them.\n- Not yet.'),
             When(first_choice(), travel(PLAINS, *START)))], (392, 304, 456, 360))
    crater.save()


def face_frieza(plains):
    arriving = unset(FACED_FRIEZA)
    plains.person(FRIEZA[0], RIVAL, when=until(FACED_FRIEZA))
    plains.scene([
        face(PLAYER, RIGHT) + face(FRIEZA[0], LEFT) + face(ARMORED_GOHAN, RIGHT)
        + face(ARMORED_KRILLIN, RIGHT) + wait(30),
        say(FRIEZA[0], 'So you are the monkey who beat my Ginyu Squad. I expected somebody '
                       'taller.'),
        goku('You killed Vegeta. You killed the people of this planet. Why?'),
        say(FRIEZA[0], 'They were in my way. I will live forever, and you will not live through '
                       'the afternoon.'),
        goku("Gohan, Krillin, stay back. He's mine."),
        raise_flag(FACED_FRIEZA) + travel(PLAINS, *START)], arriving)


def first_form(plains):
    fighting = both(flag(FACED_FRIEZA), unset(FORMS_BEATEN[0]))
    plains.scene([play_music(TYRANT)], fighting)
    plains.enemy(FRIEZA_TYPES[0], FRIEZA[0], RIVAL, fighting, change(0))


def change(n):
    """What happens once one of Frieza's first three forms is beaten."""
    return raise_flag(FORMS_BEATEN[n]) + heal() + wait(60) + travel(PLAINS, *START)


def next_form(plains, n, words):
    """Frieza has changed. He talks about it and fights on."""
    here = both(flag(FORMS_BEATEN[n-1]), unset(FORMS_BEATEN[n]))
    plains.talk_first(FRIEZA_TYPES[n], FRIEZA[n], RIVAL, here, FORMS_TALKED[n-1],
                      [play_music(TYRANT), *words], (PLAINS, *START), TYRANT, change(n))


def lose_krillin(plains):
    final = both(flag(FORMS_BEATEN[2]), unset(KRILLIN_LOST))
    plains.person(FRIEZA[3], RIVAL, when=final)
    plains.scene([
        play_music(DANGER) + face(PLAYER, RIGHT) + face(FRIEZA[3], LEFT),
        say(FRIEZA[3], 'You are the first to see my true form. Look closely. It is also the last '
                       'thing you will see.'),
        say(ARMORED_KRILLIN, "Don't let him scare you, Goku! He's just showing off!"),
        say(FRIEZA[3], 'That little bald one talks too much.'),
        face(FRIEZA[3], DOWN) + play_sound(HEAVY_BLOW) + walk(ARMORED_KRILLIN, 176, 400, 150),
        say(ARMORED_KRILLIN, 'Goku... I can\'t move! HELP ME! GOKUUU!'),
        blast(wait(60)),
        raise_flag(KRILLIN_LOST) + travel(DYING_PLAINS, *START)], final)


def turn_super(plains):
    """Goku transforms, sends Gohan away and fights on while the planet breaks up."""
    angry = both(flag(KRILLIN_LOST), unset(FRIEZA_BEATEN))
    plains.person(ARMORED_GOHAN, FRIENDS[ARMORED_GOHAN], when=both(angry, unset(FORMS_TALKED[2])))
    plains.talk_first(FRIEZA_TYPES[3], FRIEZA[3], RIVAL, angry, FORMS_TALKED[2], [
        play_music(DANGER) + face(PLAYER, RIGHT) + wait(40),
        goku('Krillin... He never hurt anybody. He was my best friend.'),
        say(FRIEZA[3], 'Was he? Then the boy is next.'),
        blast(wait(20) + wear(SUPER_GOKU) + heal() + wait(60)),
        say(FRIEZA[3], 'What is this? Your hair... Your eyes! What ARE you?!'),
        say(SUPER_GOKU, 'Gohan. Take my ship, find Bulma and leave this planet. Now.'),
        say(ARMORED_GOHAN, 'But Dad...'),
        say(SUPER_GOKU, 'GO! While I can still think straight!'),
        walk(ARMORED_GOHAN, 40, 400, 200),
        say(SUPER_GOKU, 'I am the Saiyan you were always afraid of, Frieza. I am a Super Saiyan!'),
        say(FRIEZA[3], 'Super or not, this planet has minutes left, and so do you. DIE!')],
        (DYING_PLAINS, *START), LAST_FIGHT,
        defeated=raise_flag(FRIEZA_BEATEN) + wait(60) + travel(DYING_PLAINS, *START))


def escape(plains):
    over = both(flag(FRIEZA_BEATEN), unset(HOME_AGAIN))
    plains.person(FALLEN_FRIEZA, RIVAL, when=over)
    plains.scene([
        face(PLAYER, RIGHT) + wait(40),
        say(FRIEZA[3], 'Beaten... by a monkey... But this planet will take you with it.'),
        say(SUPER_GOKU, 'Maybe. But you will never hurt anybody again.'),
        blast(wait(60)) + wear(GOKU),
        say(KING_KAI, "Goku! Earth's Dragon Balls are ready, and everyone Frieza killed is coming "
                      'back! The Namekians are safe on Earth, and so is Gohan!'),
        goku('Then everybody made it?'),
        say(KING_KAI, 'Everybody but YOU! Get off that planet!'),
        goku("The Ginyu Squad's pods! They have to be around here somewhere..."),
        walk(PLAYER, 40, 400, 200) + blast(wait(90)), *faster(),
        raise_flag(HOME_AGAIN) + heal() + travel(ISLAND, *BEACH)], over)


def add_frieza(image, text, alge):
    set_enemies(image)
    keep_super_saiyan(image)
    leave_ship(image, text)
    # Only the dying plains keep fighters from walking out of sight behind the two hills.
    plains = open_original(image, text, alge, PLAINS, [], walls=DYING_PLAINS, song=DOOM)
    for friend, hint in ((ARMORED_KRILLIN, 'Be careful! He keeps getting stronger!'),
                         (ARMORED_GOHAN, 'You can do it, Dad! Watch his tail!')):
        plains.person(friend, FRIENDS[friend], when=until(KRILLIN_LOST), steps=[say(friend, hint)])
    plains.copy(NAME_FIELD, NAMEK_LANDING)
    face_frieza(plains)
    first_form(plains)
    next_form(plains, 1, [
        say(FRIEZA[1], 'Congratulations. Not many have made me change. My power is over a million '
                       'now!')])
    next_form(plains, 2, [
        say(FRIEZA[2], 'Still smiling, monkey? Let us see if my third form can fix that.'),
        say(ARMORED_KRILLIN, 'Goku, catch! I kept one last Senzu Bean!')])
    lose_krillin(plains)
    plains.save()
    dying = open_original(image, text, alge, DYING_PLAINS, [], song=DOOM)
    dying.copy(NAME_FIELD, NAMEK_LANDING)
    turn_super(dying)
    escape(dying)
    dying.save()
    wall_off(image, dying, lambda x, y: any(
        left <= 8*x < right and top <= 8*y < bottom for left, top, right, bottom in LAVA))
