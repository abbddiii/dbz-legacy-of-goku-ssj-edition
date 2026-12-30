"""Side quests and old friends from The Legacy of Goku. docs/SIDEQUESTS.md lists them.

They are optional, so nothing in the story waits for them. Each chapter calls the functions here
for its own places.
"""
from cast import (ATTENDANT, CAPSULE, CHIAOTZU, GOKU, HERB, INVENTOR, KORIN, LOST_BOY, MAGAZINE,
                  MOTHER, NEKO, POLICE, POPO, PRINCESS_SNAKE, PUAR, ROBBER, ROSHI, SPIRIT, TIEN,
                  TOWNSPEOPLE, WISE_MAN, WOLF, YAMCHA)
from follow import follow
from lessons import BAG
from opening import ISLAND
from places import Place, once, open_place, until
from script import (ADD, DUEL, DYNA_CAP, EQUAL, FANFARE, HERBS, PUSH, SENZU_BEAN, Say, When, both,
                    carries, first_choice, flag, give_item, give_points, heal, lacks, play_music,
                    play_sound, raise_flag, reload, say, take_item, travel, unset, vanish, wait,
                    walk)

HOME_AGAIN = 267  # Raised after Namek, at the end of the story.
# Save flags 320 to 399 are for side quests.
MAGAZINES = range(320, 323)
RETURNED_MAGAZINES, MET_TIEN, MET_YAMCHA, FOUND_NEKO, RETURNED_NEKO = range(323, 328)
DANCED, BEAT_SNAKE, SNAKE_OVER, ASKED_FOR_SPIRITS = range(328, 332)
SPIRITS, RETURNED_SPIRITS = range(332, 335), 335  # Each one is back with the attendant.
LED = range(276, 279)  # Goku has asked each one to come along.
IN_LINE = (120, 88), (104, 104), (120, 120)
ATE_HERB = 336
ROBBERS_BEATEN, SAVED_BANK = range(337, 340), 340
FOUND_BOY, BOY_HOME = 341, 342
CAPSULES = range(343, 346)
# These put a quest in the journal.
ASKED_FOR_MAGAZINES, ASKED_FOR_NEKO, HEARD_OF_ROBBERS, ASKED_FOR_BOY = range(362, 366)
UPSTAIRS = (5, 3)
TOWN = (3, 1)  # One street of Hercule City, with the bank.
NORTH_WOODS = (2, 15)  # Cut off from the woods on the way to Raditz.
MAGAZINE_AT = (ISLAND, (600, 330)), (ISLAND, (250, 200)), (UPSTAIRS, (60, 190))


def reward(points):
    """Give stat points, and say so."""
    return [give_points(points) + play_sound(FANFARE),
            Say(0, f'You gained {points} stat point{"s" if points > 1 else ""}!')]


def until_home(before, after):
    """Steps for the time before Goku comes home from Namek, and others for afterwards."""
    return [When(unset(HOME_AGAIN), *before), When(flag(HOME_AGAIN), *after)]


# What Roshi says first when Goku talks to him. Later steps come first, so that none runs right
# after the one that unlocks it.
MAGAZINE_TALK = [
    When(both(*map(flag, MAGAZINES), unset(RETURNED_MAGAZINES)),
         say(ROSHI, 'My magazines! All three of them! I was sure Oolong had run off with them.'),
         say(GOKU, "I don't get it. There isn't a single fighting move in here."),
         say(ROSHI, "Er... You'll understand when you're older. Here, let me teach you a trick."),
         raise_flag(RETURNED_MAGAZINES), *reward(2),
         say(ROSHI, 'And take this herb along. It heals you when you eat it.'),
         give_item(HERBS), Say(0, BAG)),
    When(unset(RETURNED_MAGAZINES),
         say(ROSHI, 'Goku, I have lost three of my magazines. If you see one lying around, '
                    'pick it up for me. And no peeking!'),
         raise_flag(ASKED_FOR_MAGAZINES))]


def add_magazines(image, text):
    for found, (key, spot) in zip(MAGAZINES, MAGAZINE_AT):
        place = Place(image, text, key)
        place.person(MAGAZINE, spot, when=until(found), steps=[
            play_sound(FANFARE), say(GOKU, "One of Master Roshi's magazines!"),
            raise_flag(found), reload(key)])
        place.save()


def add_capsule(image, text, n, key, spot):
    """Something Capsule Corporation lost. The inventor in Pepper Town trades for it."""
    place = Place(image, text, key)
    place.person(CAPSULE, spot, when=until(CAPSULES[n]), steps=[
        raise_flag(CAPSULES[n]) + give_item(DYNA_CAP) + vanish(CAPSULE)])
    place.save()


def add_friends(image, text, woods):
    """People in the clearings on the way to Raditz."""
    first = Place(image, text, woods[0])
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
                  say(TIEN, 'Piccolo?! ...I will not ask. At least warm up with me first.')],
                 [say(TIEN, 'Goku! You are back! Come on, show me what you learned on Namek.')]),
             raise_flag(MET_TIEN), *reward(1)),
        *until_home(
            [say(TIEN, 'Keep your guard up. Those bandits hit harder in a group.')],
            [say(TIEN, 'So you beat Frieza. Give me a year, and I will ask you for a match.')])])
    first.save()

    ledges = Place(image, text, woods[2])
    ledges.person(NEKO, (216, 344), when=until(FOUND_NEKO), steps=[
        say(NEKO, 'Meow...'),
        say(GOKU, "Hey, little guy. The tag says 'Neko'. Are you lost? Come on, I'll take you "
                  'home.'),
        raise_flag(FOUND_NEKO) + vanish(NEKO)])
    ledges.save()

    add_capsule(image, text, 0, woods[0], (344, 56))

    glade = Place(image, text, woods[4])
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
    glade.person(HERB, (192, 104), when=until(ATE_HERB), steps=[
        play_sound(FANFARE), say(GOKU, 'A healing herb! *munch munch* I feel great again!'),
        heal(), raise_flag(ATE_HERB) + vanish(HERB)])
    glade.save()

    camp = Place(image, text, woods[5])
    camp.person(PUAR, (200, 104), [say(PUAR, 'Yamcha has a baseball game tonight. He never '
                                             'stops training!')])
    camp.person(YAMCHA, (176, 104), [
        When(unset(MET_YAMCHA),
             *until_home(
                 [say(YAMCHA, 'Whoa, Goku! Something huge came down past those trees. Is that '
                              'where you are headed?'),
                  say(GOKU, 'Yeah. He has Gohan.'),
                  say(YAMCHA, "Then hit him low and don't stop. Look, like this!")],
                 [say(YAMCHA, 'Goku! A whole year, man! I have a new move. Look, like this!')]),
             raise_flag(MET_YAMCHA), *reward(1)),
        *until_home(
            [say(YAMCHA, 'Rest on that pad before you go in. You will need it.')],
            [say(YAMCHA, 'Just a big hole in the ground now, past those trees. Funny how it all '
                         'began there.')])])
    camp.save()


def add_princess_snake(image, text, road, kind):
    """She waits on Snake Way, and Goku can walk right past her."""
    spot = 560, 144
    place = Place(image, text, road)
    place.person(PRINCESS_SNAKE, spot, when=until(DANCED), steps=[
        say(PRINCESS_SNAKE, 'A visitor! Nobody handsome has come down this road in a century. '
                            'Will you dance with me?\n'
                            '- Sure, why not?\n- Sorry, I am in a hurry.'),
        When(first_choice(),
             say(GOKU, 'Okay! Is there food at this dance?'),
             say(PRINCESS_SNAKE, 'Oh, yes. You are the food!'),
             raise_flag(DANCED), reload(road))])
    dancing = both(flag(DANCED), unset(BEAT_SNAKE))
    place.scene([play_music(DUEL)], dancing)
    place.enemy(kind, PRINCESS_SNAKE, spot, dancing,
                defeated=raise_flag(BEAT_SNAKE) + wait(60) + reload(road))
    place.person(PRINCESS_SNAKE, spot, when=once(BEAT_SNAKE), steps=[
        say(PRINCESS_SNAKE, 'Hmph! Go and find your King Kai. See if he dances.')])
    place.scene([
        say(PRINCESS_SNAKE, 'Ow, ow, ow! You could have just said no!'),
        say(GOKU, 'Sorry! You move really well, though. I learned something.'),
        raise_flag(SNAKE_OVER), *reward(1)], both(flag(BEAT_SNAKE), unset(SNAKE_OVER)))
    place.save()


def following(n):
    """Whether Goku is leading this spirit back."""
    return both(flag(LED[n]), unset(SPIRITS[n]))


def leading(spirits=range(3)):
    """How many of these spirits Goku is leading, which is never more than one."""
    first, *more = map(following, spirits)
    return first + b''.join(check + bytes([ADD]) for check in more)


def leads_no_one(spirits=range(3)):
    return leading(spirits) + bytes([PUSH, 0, EQUAL])


def add_spirits(image, text, landing, side_paths):
    """Three spirits hide on the side paths. Goku leads them back one at a time, as in the original.

    Their attendant waits where Goku lands.
    """
    behind = follow(image, *LED)
    place = Place(image, text, landing)
    thanks = [
        say(ATTENDANT, 'That is all of them! King Yemma never has to hear about this.'),
        say(GOKU, 'They just wanted a walk, I think.'),
        say(ATTENDANT, 'Then the walk did you good, too. Take this for your trouble.'),
        raise_flag(RETURNED_SPIRITS) + raise_flag(ASKED_FOR_SPIRITS), *reward(2)]
    back = both(*map(flag, SPIRITS))
    place.person(ATTENDANT, (160, 88), [
        When(flag(RETURNED_SPIRITS),
             say(ATTENDANT, 'All spirits present. I am never taking my eyes off them again.')),
        When(both(back, unset(RETURNED_SPIRITS)), *thanks),  # In saves from before they followed.
        When(both(flag(ASKED_FOR_SPIRITS), unset(RETURNED_SPIRITS), leads_no_one()),
             say(ATTENDANT, 'Still missing some. Three spirits, up the path behind me.')),
        When(both(unset(ASKED_FOR_SPIRITS), leads_no_one()),
             say(ATTENDANT, 'Three spirits slipped away while I did my filing. I am so fired!'),
             say(GOKU, 'Where did they go?'),
             say(ATTENDANT, 'Up the path behind me, where the zombies are. Lead them back to me, '
                            'one at a time. They do not get along. Please!'),
             raise_flag(ASKED_FOR_SPIRITS)),
        When(leading(),
             say(ATTENDANT, 'You found one! Back in line, you, and no more walks.'),
             *(When(following(n), raise_flag(found)) for n, found in enumerate(SPIRITS)),
             When(back, *thanks),
             raise_flag(ASKED_FOR_SPIRITS) + reload(landing))])
    for spot, found in zip(IN_LINE, SPIRITS):
        place.person(SPIRIT, spot, when=once(found))
    for n, behavior in enumerate(behind):
        place.follower(SPIRIT, behavior, following(n))
    place.save()
    spots = (200, 104), (128, 112), (160, 128)
    lines = (('Is it filing time already? Fine. You go ahead, I am right behind you.',
              'With him along? I would only get lost again. Come back when you are alone.'),
             ('I was here first! ...Oh, you mean back there. All right, lead the way.',
              'I do not walk with other spirits. Take that one home first.'),
             ('They called me evil! I only bite sometimes. I will come if you ask nicely.',
              'Two of us at once? I might bite. Come back alone.'))
    for here, (key, spot, (yes, no)) in enumerate(zip(side_paths, spots, lines)):
        path = Place(image, text, key)
        others = [n for n in range(3) if n != here]
        path.person(SPIRIT, spot, when=until(SPIRITS[here]), behavior=behind[here], steps=[
            When(leading(others), say(SPIRIT, no)),
            When(leads_no_one(others), say(SPIRIT, yes), raise_flag(LED[here]))])
        for n in others:
            path.follower(SPIRIT, behind[n], following(n))
        path.save()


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
    place.person(POPO, (430, 300), [
        *until_home(
            [say(POPO, 'Mr. Popo watered the flowers while you were dead. Welcome back.')],
            [say(POPO, 'Mr. Popo grew new flowers while you were in space. Welcome back.')]),
        say(GOKU, 'Thanks, Mr. Popo! They look nice.'),
        When(flag(SAVED_BANK),
             say(POPO, 'Pepper Town is quiet now. Do you want to go back there?\n- Yes, please.\n'
                       '- Not now.'),
             When(first_choice(), travel(TOWN, 520, 48))),
        When(unset(SAVED_BANK),
             raise_flag(HEARD_OF_ROBBERS),
             say(POPO, 'There is trouble in Pepper Town, on the way to the wastelands. Robbers. '
                       'Will you look?\n- I can spare a minute.\n- Not now.'),
             When(first_choice(), travel(TOWN, 520, 48)))])
    place.save()


def add_town(image, text, kind, lookout):
    """Three robbers have the police pinned down outside the bank."""
    street = open_place(image, text, TOWN)
    street.reroute((3, 2), lookout, (300, 420))
    street.reroute((0, 91), TOWN, (140, 96))  # The shop stays shut.
    for beaten, spot in zip(ROBBERS_BEATEN, ((344, 104), (384, 184), (304, 152))):
        street.enemy(kind, ROBBER, spot, until(beaten), defeated=raise_flag(beaten))
    safe = both(*map(flag, ROBBERS_BEATEN))
    street.person(POLICE, (464, 104), [
        When(flag(SAVED_BANK), say(POLICE, 'All quiet, sir! Thanks to you.')),
        When(both(safe, unset(SAVED_BANK)),
             say(POLICE, 'You beat all three with your bare hands? Citizen, that was amazing!'),
             say(GOKU, 'No problem! They were pretty slow.'),
             say(POLICE, 'The bank would like to thank you. And if you ever need a job, call us!'),
             raise_flag(SAVED_BANK), *reward(2)),
        When(unset(SAVED_BANK),
             say(POLICE, 'Get back, sir! Three armed men came out of that bank, and they will '
                         'not let us near it!'))])
    street.person(POLICE, (464, 184), [
        When(flag(SAVED_BANK), say(POLICE, 'Between us, I was hiding. Please tell nobody.')),
        When(unset(SAVED_BANK), say(POLICE, 'My shots do nothing! Stay down, sir!'))])
    lines = [('Is it over? I only came to buy bread!', 'What a day! I am going home.'),
             ('Aliens on the news, robbers in the street. I want to live in South City!',
              'Did you see that? One man, no gun, three robbers!'),
             ('I only guard the shop. That bank is not my problem.',
              'I would have done it myself, you know. My knee hurts today.'),
             ('Shh! Keep your head down!', 'You were so cool, mister! Do it again!')]
    spots = (80, 112), (56, 184), (184, 104), (528, 136)
    for who, spot, (before, after) in zip(TOWNSPEOPLE, spots, lines):
        street.person(who, spot, [When(flag(SAVED_BANK), say(who, after)),
                                  When(unset(SAVED_BANK), say(who, before))])
    street.person(LOST_BOY, (256, 104), when=once(FOUND_BOY), steps=[
        say(LOST_BOY, 'I am never going into the woods again. Well, not this week.')])
    street.person(MOTHER, (232, 104), [
        When(flag(BOY_HOME), say(MOTHER, 'He is grounded until he is thirty.')),
        When(both(flag(FOUND_BOY), unset(BOY_HOME)),
             say(MOTHER, 'You found him! Oh, thank you! What were you thinking, young man?'),
             say(LOST_BOY, 'Mom, he beat up the wolves and we flew on a cloud!'),
             say(GOKU, 'Take care of him. I know how it feels to lose your son.'),
             raise_flag(BOY_HOME), *reward(2)),
        When(unset(FOUND_BOY),
             raise_flag(ASKED_FOR_BOY),
             say(MOTHER, 'My son went to play in the North woods and never came home. The police '
                         'are busy, and there are wolves! Will you look for him?\n'
                         '- I will find him!\n- I am sorry, I cannot.'),
             When(first_choice(), travel(NORTH_WOODS, 112, 224)))])
    street.person(INVENTOR, (120, 168), [
        When(lacks(DYNA_CAP),
             say(INVENTOR, 'I am trying to think up ideas for capsules here. If you ever find one '
                           'lying around, bring it to me!')),
        When(carries(DYNA_CAP),
             say(INVENTOR, 'Is that a new Dyna-Cap? Please, please, please let me have it! I will '
                           'trade you a Senzu Bean!\n- Deal!\n- I will keep it.'),
             When(first_choice(),
                  take_item(DYNA_CAP) + give_item(SENZU_BEAN),
                  say(GOKU, 'Where did you get a Senzu Bean?'),
                  say(INVENTOR, 'A cat sold it to me. Long story.')))])
    street.save()
    add_capsule(image, text, 1, TOWN, (300, 68))


def add_lost_boy(image, text, kind):
    """He climbed the rocks to get away from the wolves."""
    woods = open_place(image, text, NORTH_WOODS)
    for way_out in (2, 14), (2, 16):
        woods.reroute(way_out, TOWN, (232, 136))
    for spot in (200, 184), (184, 128), (144, 80):
        woods.enemy(kind, WOLF, spot, until(FOUND_BOY))
    woods.person(LOST_BOY, (72, 88), when=until(FOUND_BOY), steps=[
        say(LOST_BOY, 'Mister! The wolves chased me up here, and now I am too scared to climb '
                      'down.'),
        say(GOKU, 'It is all right, your mom sent me. Do you like clouds?'),
        say(LOST_BOY, 'Clouds?'),
        say(GOKU, 'Flying Nimbus!'),
        raise_flag(FOUND_BOY), travel(TOWN, 232, 136)])
    woods.save()
    add_capsule(image, text, 2, NORTH_WOODS, (152, 64))
