"""The last fight on Namek and the end of the story, following The Legacy of Goku.

docs/NAMEK.md has the plan. Goku fights all four of Frieza's forms on the original's battlefield,
which loads again whenever someone changes. The last fight is on its other map, where Namek is
breaking apart.
"""
from struct import unpack_from

from art import FIRST_SPRITE, SPRITES
from cast import (ARMORED_GOHAN, ARMORED_KRILLIN, BULMA, FALLEN_FRIEZA, FRIEZA, GOKU, KING_KAI,
                  KRILLIN, PICCOLO, ROSHI, SUPER_GOKU, YOUNG_GOHAN)
from namek import ORIGINALS, open_original
from otherworld import goku
from places import Place, once, tune, until
from saiyans import DUEL
from script import (BIG_BLAST, DANGER, DOWN, FANFARE, HEAVY_BLOW, LEFT, PLAYER, RIGHT, UP, Say,
                    When, both, face, first_choice, flag, heal, learn_skill, play_music, play_sound,
                    raise_flag, say, travel, unset, wait, walk, wear)
from ship import CRATER, SHIP_DONE
from story import BEACH, CYBORGS, HOME, HOME_AGAIN, ISLAND

PLAINS, DYING_PLAINS = (21, 23), (21, 25)
ORIGINALS.update({PLAINS: 40, DYING_PLAINS: 41})
# Story flags. The ship ends at 444, and HOME_AGAIN is 267.
FACED, *BEATEN, KRILLIN_LOST, FRIEZA_BEATEN = range(261, 267)  # Three forms are beaten in turn.
ENDED = 268

# Enemy types that nothing else in the story uses.
FORMS = 102, 103, 104, 105
SUPER_SAIYAN = 20  # The skill to transform.
# Rows of 24 bytes, one for each way a player's character can look.
APPEARANCES, APPEARANCE_SIZE = 0x6B82EC, 24
# Where everyone stands, on open ground.
START, RIVAL = (264, 480), (344, 464)
FRIENDS = {ARMORED_KRILLIN: (176, 448), ARMORED_GOHAN: (168, 496)}


def set_enemies(image):
    for kind, level, hp, experience, strength, power, endurance in (
            (FORMS[0], 12, 280, 400, 15, 13, 11),
            (FORMS[1], 13, 310, 500, 16, 13, 11),
            (FORMS[2], 14, 340, 600, 16, 14, 12),
            (FORMS[3], 17, 800, 2000, 18, 17, 13)):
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
    crater = Place(image, text, CRATER)
    crater.scene([
        goku('There he is, out on the plains. What a terrible power!'),
        goku('Gohan and Krillin are right behind me. I should rest first, then fly from the '
             'front of the ship.')],
        both(flag(SHIP_DONE), unset(FACED)), area=(150, 220, 232, 320))
    crater.desk([
        When(flag(SHIP_DONE),
             goku('Frieza is waiting for me out there.\n'
                  '- Fly to them.\n- Not yet.'),
             When(first_choice(), travel(PLAINS, *START)))], (392, 304, 456, 360))
    crater.save()


def face_frieza(plains):
    arriving = unset(FACED)
    plains.person(FRIEZA[0], RIVAL, when=until(FACED))
    plains.scene([
        face(PLAYER, RIGHT) + face(FRIEZA[0], LEFT) + face(ARMORED_GOHAN, RIGHT)
        + face(ARMORED_KRILLIN, RIGHT) + wait(30),
        say(FRIEZA[0], 'So you are the monkey who beat my Ginyu Squad. I expected somebody '
                       'taller.'),
        goku('You killed Vegeta. You killed the people of this planet. Why?'),
        say(FRIEZA[0], 'They were in my way. I will live forever, and you will not live through '
                       'the afternoon.'),
        goku("Gohan, Krillin, stay back. He's mine."),
        raise_flag(FACED) + travel(PLAINS, *START)], arriving)


def change_form(plains, n, words):
    """Fight one of Frieza's first three forms, then watch him change into the next."""
    fighting = both(flag((FACED, *BEATEN)[n]), unset(BEATEN[n]))
    plains.scene([play_music(DUEL), *words], fighting)
    plains.enemy(FORMS[n], FRIEZA[n], RIVAL, fighting,
                 defeated=raise_flag(BEATEN[n]) + heal() + wait(60) + travel(PLAINS, *START))


def lose_krillin(plains):
    final = both(flag(BEATEN[2]), unset(KRILLIN_LOST))
    plains.person(FRIEZA[3], RIVAL, when=final)
    plains.scene([
        play_music(DANGER) + face(PLAYER, RIGHT) + face(FRIEZA[3], LEFT),
        say(FRIEZA[3], 'You are the first to see my true form. Look closely. It is also the last '
                       'thing you will see.'),
        say(ARMORED_KRILLIN, "Don't listen to him, Goku! You can beat him!"),
        say(FRIEZA[3], 'That little bald one talks too much.'),
        face(FRIEZA[3], DOWN) + play_sound(HEAVY_BLOW) + walk(ARMORED_KRILLIN, 176, 400, 150),
        say(ARMORED_KRILLIN, 'Goku... I can\'t move! HELP ME! GOKUUU!'),
        play_sound(BIG_BLAST) + wait(60),
        raise_flag(KRILLIN_LOST) + travel(DYING_PLAINS, *START)], final)


def turn_super(plains):
    """Goku transforms, sends Gohan away and fights on while the planet breaks up."""
    angry = both(flag(KRILLIN_LOST), unset(FRIEZA_BEATEN))
    plains.person(ARMORED_GOHAN, FRIENDS[ARMORED_GOHAN], when=angry)
    plains.scene([
        play_music(DANGER) + face(PLAYER, RIGHT) + wait(40),
        goku('Krillin... He never hurt anybody. He was my best friend.'),
        say(FRIEZA[3], 'Was he? Then the boy is next.'),
        play_sound(BIG_BLAST) + wait(20) + wear(SUPER_GOKU) + heal() + wait(60),
        say(FRIEZA[3], 'What is this? Your hair... Your eyes! What ARE you?!'),
        say(SUPER_GOKU, 'Gohan. Take my ship, find Bulma and leave this planet. Now.'),
        say(ARMORED_GOHAN, 'But Dad...'),
        say(SUPER_GOKU, 'GO! While I can still think straight!'),
        walk(ARMORED_GOHAN, 40, 400, 200),
        say(SUPER_GOKU, 'I am the Saiyan you were always afraid of, Frieza. I am a Super Saiyan!'),
        say(FRIEZA[3], 'Super or not, this planet has minutes left, and so do you. DIE!'),
        play_music(DUEL)], angry)
    plains.enemy(FORMS[3], FRIEZA[3], RIVAL, angry,
                 defeated=raise_flag(FRIEZA_BEATEN) + wait(60) + travel(DYING_PLAINS, *START))


def escape(plains):
    over = both(flag(FRIEZA_BEATEN), unset(HOME_AGAIN))
    plains.person(FALLEN_FRIEZA, RIVAL, when=over)
    plains.scene([
        face(PLAYER, RIGHT) + wait(40),
        say(FRIEZA[3], 'Beaten... by a monkey... But this planet will take you with it.'),
        say(SUPER_GOKU, 'Maybe. But you will never hurt anybody again.'),
        play_sound(BIG_BLAST) + wait(60) + wear(GOKU),
        say(KING_KAI, "Goku! Earth's Dragon Balls are ready, and everyone Frieza killed is coming "
                      'back! The Namekians are safe on Earth, and so is Gohan!'),
        goku('Then everybody made it?'),
        say(KING_KAI, 'Everybody but YOU! Get off that planet!'),
        goku("The Ginyu Squad's pods! They have to be around here somewhere..."),
        walk(PLAYER, 40, 400, 200) + play_sound(BIG_BLAST) + wait(90),
        raise_flag(HOME_AGAIN) + heal() + travel(ISLAND, *BEACH)], over)


def come_home(image, text):
    """The end. The game goes on, with the island, home and the woods to walk through."""
    island = Place(image, text, ISLAND)
    island.person(YOUNG_GOHAN, (424, 416), when=once(HOME_AGAIN), steps=[
        say(YOUNG_GOHAN, 'Mom says dinner is almost ready!\n- Fly home.\n- In a minute.'),
        When(first_choice(), travel(HOME, 248, 424))])
    island.scene([
        Say(0, 'The wish brought back everyone Frieza had killed. The Namekians came to Earth '
               'without a world of their own, and wondered what the future would hold.'),
        Say(0, 'Of Goku there was no sign. Until one quiet morning, a year later...'),
        walk(YOUNG_GOHAN, 396, 408, 200) + face(YOUNG_GOHAN, UP) + face(PLAYER, DOWN),
        say(YOUNG_GOHAN, 'DADDY! You came back!'),
        goku("Hey, Gohan! Look how big you've gotten!"),
        face(KRILLIN, UP) + face(BULMA, RIGHT) + face(ROSHI, RIGHT) + face(PICCOLO, UP),
        say(KRILLIN, 'Being dead is overrated, pal. Thanks for getting even.'),
        say(BULMA, 'A YEAR, Goku! Do you know what a phone is?'),
        say(PICCOLO, 'Hmph. I knew one planet could not finish you.'),
        goku("It's a long story. Uh... Is there anything to eat?"),
        play_sound(FANFARE) + learn_skill(SUPER_SAIYAN) + raise_flag(ENDED),
        Say(0, 'THE END'),
        Say(0, 'Goku can now turn into a Super Saiyan whenever he likes. Thank you for playing!')],
        both(flag(HOME_AGAIN), unset(ENDED)))
    island.save()


def add_frieza(image, text, alge):
    set_enemies(image)
    keep_super_saiyan(image)
    leave_ship(image, text)
    # Only the dying plains keep fighters from walking out of sight behind the two hills.
    plains = open_original(image, text, alge, PLAINS, [], walls=DYING_PLAINS)
    for friend, spot in FRIENDS.items():
        plains.person(friend, spot, when=until(KRILLIN_LOST), steps=[
            say(friend, 'Be careful! He keeps getting stronger!')])
    face_frieza(plains)
    change_form(plains, 0, [])
    change_form(plains, 1, [
        say(FRIEZA[1], 'Congratulations. Not many have made me change. My power is over a million '
                       'now!')])
    change_form(plains, 2, [
        say(FRIEZA[2], 'Still smiling, monkey? Let us see if my third form can fix that.'),
        say(ARMORED_KRILLIN, 'Goku, catch! I kept one last Senzu Bean!')])
    lose_krillin(plains)
    plains.save()
    dying = open_original(image, text, alge, DYING_PLAINS, [])
    turn_super(dying)
    escape(dying)
    dying.save()
    come_home(image, text)
