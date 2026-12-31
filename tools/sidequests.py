"""Side quests and old friends from The Legacy of Goku. docs/SIDEQUESTS.md lists them.

They are optional, so nothing in the story waits for them. Each chapter calls the functions here
for its own places.
"""
from cast import (CAPSULE, CHIAOTZU, GOKU, HERB, KORIN, MAGAZINE, NEKO, POPO, PRINCESS_SNAKE, PUAR,
                  ROSHI, TIEN, WISE_MAN, YAMCHA)
from enemies import SNAKE_TYPE
from flags import (ASKED_FOR_MAGAZINES, ASKED_FOR_NEKO, ATE_WOODS_HERB, BEAT_SNAKE, DANCED,
                   FOUND_CAPSULES, FOUND_MAGAZINES, FOUND_NEKO, HEARD_OF_ROBBERS, HOME_AGAIN,
                   MET_TIEN, MET_YAMCHA, PICCOLO_DEAD, RETURNED_MAGAZINES, RETURNED_NEKO,
                   SAVED_BANK, SNAKE_OVER)
from lessons import BAG
from music import DANCE
from opening import ISLAND
from places import Place, once, until
from script import (DYNA_CAP, FANFARE, HERBS, SENZU_BEAN, Say, When, both, carries, first_choice,
                    flag, give_item, heal, lacks, play_music, play_sound, raise_flag, reload, say,
                    travel, unset, vanish, wait)
from steps import reward, until_home

UPSTAIRS = (5, 3)
TOWN = (3, 1)  # One street of Hercule City, with the bank.
NORTH_WOODS = (3, 10)  # A map of a school in Buu's Fury. See north_road.py.
MAGAZINE_AT = (ISLAND, (600, 330)), (ISLAND, (250, 200)), (UPSTAIRS, (60, 190))


# What Roshi says first when Goku talks to him. Later steps come first, so that none runs right
# after the one that unlocks it.
MAGAZINE_TALK = [
    When(both(*map(flag, FOUND_MAGAZINES), unset(RETURNED_MAGAZINES)),
         say(ROSHI, 'My magazines! All three of them! I was sure Oolong had run off with them.'),
         say(GOKU, "I don't get it. There isn't a single fighting move in here."),
         say(ROSHI, "Er... You'll understand when you're older. Here, let me teach you a trick."),
         raise_flag(RETURNED_MAGAZINES), *reward(2),
         say(ROSHI, 'And take this herb along. It heals you when you eat it.'),
         give_item(HERBS), Say(0, BAG)),
    When(unset(RETURNED_MAGAZINES),
         say(ROSHI, "Goku, I've lost three of my magazines. If you see one lying around, pick it "
                    'up for me. And no peeking!'),
         raise_flag(ASKED_FOR_MAGAZINES))]


def add_magazines(image, text):
    for found, (key, spot) in zip(FOUND_MAGAZINES, MAGAZINE_AT):
        place = Place(image, text, key)
        place.person(MAGAZINE, spot, when=until(found), steps=[
            play_sound(FANFARE), say(GOKU, "One of Master Roshi's magazines!"),
            raise_flag(found), reload(key)])
        place.save()


def add_capsule(image, text, n, key, spot):
    """Something Capsule Corporation lost. The inventor in Pepper Town trades for it."""
    place = Place(image, text, key)
    place.person(CAPSULE, spot, when=until(FOUND_CAPSULES[n]), steps=[
        raise_flag(FOUND_CAPSULES[n]) + give_item(DYNA_CAP) + vanish(CAPSULE)])
    place.save()


def add_friends(image, text, woods):
    """People in the clearings on the way to Raditz."""
    meet_tien(Place(image, text, woods[0]))
    lose_neko(Place(image, text, woods[2]))
    add_capsule(image, text, 0, woods[0], (344, 56))
    meet_wise_man(Place(image, text, woods[4]))
    meet_yamcha(Place(image, text, woods[5]))


def meet_tien(first):
    first.person(CHIAOTZU, (96, 152), until_home(
        [say(CHIAOTZU, 'We believe in you, Goku!')],
        [say(CHIAOTZU, 'You did it, Goku! We knew you would!')]))
    first.person(TIEN, (128, 152), [
        When(unset(MET_TIEN),
             *until_home(
                 [say(TIEN, 'Goku! What brings you all the way out here?'),
                  say(GOKU, 'Somebody took Gohan. I have to get him back.'),
                  say(TIEN, 'What?! Then let us help you!'),
                  say(GOKU, 'Thanks, but Piccolo is already coming along.'),
                  say(TIEN, "Piccolo?! ...I won't ask. At least warm up with me first.")],
                 [say(TIEN, "Goku! You're back! Come on, show me what you learned on Namek.")]),
             raise_flag(MET_TIEN), *reward(1)),
        *until_home(
            [say(TIEN, 'Keep your guard up. Those bandits hit harder in a group.')],
            [say(TIEN, "So you beat Frieza. Give me a year, and I'll ask you for a match.")])])
    first.save()


def lose_neko(ledges):
    ledges.person(NEKO, (216, 344), when=until(FOUND_NEKO), steps=[
        say(NEKO, 'Meow...'),
        say(GOKU, "Hey, little guy. The tag says 'Neko'. Are you lost? Come on, I'll take you "
                  'home.'),
        raise_flag(FOUND_NEKO) + vanish(NEKO)])
    ledges.save()


def meet_wise_man(glade):
    glade.person(WISE_MAN, (56, 104), [
        When(flag(RETURNED_NEKO),
             *until_home(
                 [say(WISE_MAN, 'Neko likes you, and he is a fine judge of people. You will find '
                                'your son.')],
                 [say(WISE_MAN, 'You found your son, I hear. Neko never doubted it.')])),
        When(both(flag(FOUND_NEKO), unset(RETURNED_NEKO)),
             say(WISE_MAN, 'Neko! There you are, you little rascal!'),
             say(NEKO, 'Purrr...'),
             *until_home(
                 [say(WISE_MAN, 'You stopped to help a cat while your own heart is heavy. Let me '
                                'ease it, and show you how to use your strength.')],
                 [say(WISE_MAN, 'A strong man who stops to help a cat! Let me show you how to use '
                                'that strength.')]),
             raise_flag(RETURNED_NEKO), *reward(2),
             *until_home(
                 [say(WISE_MAN, 'Take these herbs too. The road gets rough from here.')],
                 [say(WISE_MAN, 'Take these herbs too. You never know when you need them.')]),
             give_item(HERBS) + wait(60) + give_item(HERBS)),
        When(unset(FOUND_NEKO),
             say(WISE_MAN, 'Have you seen a small black cat? Neko wandered off to the ledges '
                           'by the river, north of here. My legs are too old to follow.'),
             raise_flag(ASKED_FOR_NEKO))])
    glade.person(NEKO, (84, 112), when=once(RETURNED_NEKO), steps=[say(NEKO, 'Meow!')])
    # Two clearings of fights come before this one, and the save pad only after the next.
    glade.person(HERB, (192, 104), when=until(ATE_WOODS_HERB), steps=[
        play_sound(FANFARE), say(GOKU, 'A healing herb! *munch munch* I feel great again!'),
        heal(), raise_flag(ATE_WOODS_HERB) + vanish(HERB)])
    glade.save()


def meet_yamcha(camp):
    camp.person(PUAR, (200, 104), [say(PUAR, 'Yamcha has a baseball game tonight. He never '
                                             'stops training!')])
    camp.person(YAMCHA, (176, 104), [
        When(unset(MET_YAMCHA),
             *until_home(
                 [say(YAMCHA, 'Whoa, Goku! Something huge came down past those trees. Is that '
                              "where you're headed?"),
                  say(GOKU, 'Yeah. He has Gohan.'),
                  say(YAMCHA, "Then hit him low and don't stop. Look, like this!")],
                 [say(YAMCHA, 'Goku! A whole year, man! I have a new move. Look, like this!')]),
             raise_flag(MET_YAMCHA), *reward(1)),
        *until_home(
            [say(YAMCHA, "Rest on that pad before you go in. You'll need it.")],
            [say(YAMCHA, 'Just a big hole in the ground now, past those trees. Funny how it all '
                         'began there.')])])
    camp.save()


def add_princess_snake(image, text, road):
    """She waits on Snake Way, and Goku can walk right past her."""
    spot = 560, 144
    place = Place(image, text, road)
    place.person(PRINCESS_SNAKE, spot, when=until(DANCED), steps=[
        say(PRINCESS_SNAKE, 'A visitor! Nobody handsome has come down this road in a century. '
                            'Will you dance with me?\n'
                            "- Sure, why not?\n- Sorry, I'm in a hurry."),
        When(first_choice(),
             say(GOKU, 'Okay! Is there food at this dance?'),
             say(PRINCESS_SNAKE, 'Oh, yes. You are the food!'),
             raise_flag(DANCED), reload(road))])
    dancing = both(flag(DANCED), unset(BEAT_SNAKE))
    place.scene([play_music(DANCE)], dancing)
    place.enemy(SNAKE_TYPE, PRINCESS_SNAKE, spot, dancing,
                defeated=raise_flag(BEAT_SNAKE) + wait(60) + reload(road))
    place.person(PRINCESS_SNAKE, spot, when=once(BEAT_SNAKE), steps=[
        say(PRINCESS_SNAKE, 'Hmph! Go and find your King Kai. See if he dances.')])
    place.scene([
        say(PRINCESS_SNAKE, 'Ow, ow, ow! You could have just said no!'),
        say(GOKU, 'Sorry! You move really well, though. I learned something.'),
        raise_flag(SNAKE_OVER), *reward(1)], both(flag(BEAT_SNAKE), unset(SNAKE_OVER)))
    place.save()


def add_lookout_friends(image, text, lookout):
    place = Place(image, text, lookout)
    place.person(KORIN, (220, 300), [
        say(KORIN, 'It has been a while, Goku. You look worn out. Eat this Senzu Bean.'), heal(),
        say(GOKU, 'Thanks, Korin! I feel great!'),
        *until_home(
            [say(KORIN, 'The rest went to your friends. They will need every one.')],
            [say(KORIN, 'A new crop is coming in. Even heroes should not eat them like candy!')]),
        When(carries(SENZU_BEAN), say(KORIN, 'You still carry a bean. Eat it when you must.')),
        When(lacks(SENZU_BEAN),
             say(KORIN, 'I kept one back for you. Put it in your bag, and do not waste it!'),
             give_item(SENZU_BEAN), Say(0, BAG))])
    thanks = say(GOKU, 'Thanks, Mr. Popo! They look nice.')
    popo = 430, 300
    place.person(POPO, popo, when=until(PICCOLO_DEAD), steps=[
        say(POPO, 'Mr. Popo watered the flowers while you were dead. Welcome back.'), thanks,
        When(unset(SAVED_BANK),
             raise_flag(HEARD_OF_ROBBERS),
             say(POPO, 'There is trouble in Pepper Town, too. Robbers are in the bank. Goku will '
                       'pass by there, on the way to the wastelands.'))])
    # Kami is no longer there to send Goku back.
    place.person(POPO, popo, when=both(flag(PICCOLO_DEAD), unset(HOME_AGAIN)), steps=[
        say(POPO, 'Kami is gone, Goku. When Piccolo died, so did he. Mr. Popo watches the Lookout '
                  'alone now.\n'
                  '- To the North Woods!\n- Take care, Mr. Popo.'),
        When(first_choice(), say(GOKU, 'Flying Nimbus!'), travel(NORTH_WOODS, 576, 88))])
    place.person(POPO, popo, when=once(HOME_AGAIN), steps=[
        say(POPO, 'Mr. Popo grew new flowers while you were in space. Welcome back.'), thanks,
        say(POPO, 'Do you want to visit Pepper Town?\n- Yes, please.\n- Not now.'),
        When(first_choice(), travel(TOWN, 520, 48))])
    place.save()
