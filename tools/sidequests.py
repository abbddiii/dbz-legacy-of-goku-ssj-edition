"""Side quests and old friends from The Legacy of Goku. docs/SIDEQUESTS.md lists them.

They are optional, so nothing in the story waits for them. Each chapter calls the functions here
for its own places.
"""
from cast import CHIAOTZU, GOKU, MAGAZINE, NEKO, PUAR, ROSHI, TIEN, WISE_MAN, YAMCHA
from opening import ISLAND
from places import Place, once, until
from script import (FANFARE, Say, When, both, flag, give_points, play_sound, raise_flag, reload,
                    say, unset)

# Save flags 320 to 399 are for side quests.
MAGAZINES = range(320, 323)
RETURNED_MAGAZINES, MET_TIEN, MET_YAMCHA, FOUND_NEKO, RETURNED_NEKO = range(323, 328)
UPSTAIRS = (5, 3)
MAGAZINE_AT = (ISLAND, (600, 330)), (ISLAND, (250, 200)), (UPSTAIRS, (60, 190))


def reward(points):
    """Give stat points, and say so."""
    return [give_points(points) + play_sound(FANFARE),
            Say(0, f'You gained {points} stat point{"s" if points > 1 else ""}!')]


# What Roshi says first when Goku talks to him. Later steps come first, so that none runs right
# after the one that unlocks it.
MAGAZINE_TALK = [
    When(both(*map(flag, MAGAZINES), unset(RETURNED_MAGAZINES)),
         say(ROSHI, 'My magazines! All three of them! I was sure Oolong had run off with them.'),
         say(GOKU, "I don't get it. There isn't a single fighting move in here."),
         say(ROSHI, "Er... You'll understand when you're older. Here, let me teach you a trick."),
         raise_flag(RETURNED_MAGAZINES), *reward(2)),
    When(unset(RETURNED_MAGAZINES),
         say(ROSHI, 'Goku, I have lost three of my magazines. If you see one lying around, '
                    'pick it up for me. And no peeking!'))]


def add_magazines(image, text):
    for found, (key, spot) in zip(MAGAZINES, MAGAZINE_AT):
        place = Place(image, text, key)
        place.person(MAGAZINE, spot, when=until(found), steps=[
            play_sound(FANFARE), say(GOKU, "One of Master Roshi's magazines!"),
            raise_flag(found), reload(key)])
        place.save()


def add_friends(image, text, woods):
    """People in the clearings on the way to Raditz."""
    first = Place(image, text, woods[0])
    first.person(CHIAOTZU, (96, 152), [say(CHIAOTZU, 'We believe in you, Goku!')])
    first.person(TIEN, (128, 152), [
        When(unset(MET_TIEN),
             say(TIEN, 'Goku! What brings you all the way out here?'),
             say(GOKU, 'Somebody took Gohan. I have to get him back.'),
             say(TIEN, 'What?! Then let us help you!'),
             say(GOKU, 'Thanks, but Piccolo is already coming along.'),
             say(TIEN, 'Piccolo?! ...I will not ask. At least warm up with me first.'),
             raise_flag(MET_TIEN), *reward(1)),
        say(TIEN, 'Keep your guard up. Those bandits hit harder in a group.')])
    first.save()

    ledges = Place(image, text, woods[2])
    ledges.person(NEKO, (216, 344), when=until(FOUND_NEKO), steps=[
        say(NEKO, 'Meow...'),
        say(GOKU, "Hey, little guy. The tag says 'Neko'. Are you lost? Come on, I'll take you "
                  'home.'),
        raise_flag(FOUND_NEKO), reload(woods[2])])
    ledges.save()

    glade = Place(image, text, woods[4])
    glade.person(WISE_MAN, (56, 104), [
        When(both(flag(FOUND_NEKO), unset(RETURNED_NEKO)),
             say(WISE_MAN, 'Neko! There you are, you little rascal!'),
             say(NEKO, 'Purrr...'),
             say(WISE_MAN, 'You stopped to help a cat while your own heart is heavy. Let me '
                           'ease it, and show you how to use your strength.'),
             raise_flag(RETURNED_NEKO), *reward(2)),
        When(unset(FOUND_NEKO),
             say(WISE_MAN, 'Have you seen a small black cat? Neko wandered off to the ledges '
                           'by the river, north of here. My legs are too old to follow.')),
        When(flag(RETURNED_NEKO),
             say(WISE_MAN, 'Neko likes you, and he is a fine judge of people. You will find '
                           'your son.'))])
    glade.person(NEKO, (84, 112), when=once(RETURNED_NEKO), steps=[say(NEKO, 'Meow!')])
    glade.save()

    camp = Place(image, text, woods[5])
    camp.person(PUAR, (200, 104), [say(PUAR, 'Yamcha has a baseball game tonight. He never '
                                             'stops training!')])
    camp.person(YAMCHA, (176, 104), [
        When(unset(MET_YAMCHA),
             say(YAMCHA, 'Whoa, Goku! Something huge came down past those trees. Is that '
                         'where you are headed?'),
             say(GOKU, 'Yeah. He has Gohan.'),
             say(YAMCHA, "Then hit him low and don't stop. Look, like this!"),
             raise_flag(MET_YAMCHA), *reward(1)),
        say(YAMCHA, 'Rest on that pad before you go in. You will need it.')])
    camp.save()
