"""The end of the story, and what Goku can do after it.

He meets his friends and his family again, and the credits roll. Then the blue flight pads take him
around the Earth, to old friends and to whoever still needs his help.
"""
from cast import (BRIEF, BULMA, CHICHI, KAMI, KRILLIN, OLD_NAMEKIAN, PICCOLO, ROSHI, YOUNG_GOHAN,
                  YOUNG_NAMEKIAN)
from flags import FREE, HOME_AGAIN, MET_FRIENDS, STORY_OVER
from frieza import SUPER_SAIYAN
from namek import ARRIVAL, LAB
from otherworld import LOOKOUT
from places import STEPPED_ON, Place, once
from script import (DOWN, FANFARE, LEFT, PLAYER, RIGHT, UP, Say, When, both, face, first_choice,
                    flag, learn_skill, play_sound, raise_flag, roll_credits, say, second_choice,
                    travel, unset, wait, walk)
from steps import goku
from story import BEACH, HOME, ISLAND
from village import ENTRANCE, NOT_LEADING_SUE, VILLAGE

CREDITS_SKIP = 0x3726  # Where the code that rolls them says whether a button may end them.
GARDEN, BESIDE_GOKU, BEFORE_GOKU = (284, 296), (258, 298), (284, 272)  # At home.
# Where Goku can fly after the end, where he lands and the blue pad he leaves from.
FLIGHTS = {ISLAND: ('Kame House', BEACH, (113, 121, 160, 152)),
           HOME: ('Home', GARDEN, (161, 369, 208, 400)),
           LOOKOUT: ("Kami's Lookout", (300, 420), (289, 545, 336, 576)),
           VILLAGE: ('The forest village', ENTRANCE, (369, 617, 416, 648)),
           LAB: ('Capsule Corporation', ARRIVAL, None)}


def ask(question, places):
    """Two places fit in one question, or one and the way to the next question."""
    near, *far = places
    if len(far) == 1:
        other, then = FLIGHTS[far[0]][0], [land(far[0])]
    else:
        other, then = 'Somewhere else', ask('Then how about...', far)
    return [goku(f'{question}\n- {FLIGHTS[near][0]}.\n- {other}.'),
            When(first_choice(), land(near)), When(second_choice(), *then)]


def land(key):
    return travel(key, *FLIGHTS[key][1])


def fly(here):
    """Ask Goku where to fly, among the places other than this one."""
    return ask('Flying Nimbus! Where to?', [key for key in FLIGHTS if key != here])


def open_flight_pads(image, text):
    for key, (_, _, pad) in FLIGHTS.items():
        if pad:
            place = Place(image, text, key)
            # Sue would be left behind.
            place.region(fly(key), both(flag(STORY_OVER), NOT_LEADING_SUE), STEPPED_ON, pad)
            place.save()


def meet_friends(image, text):
    """Speech covers the lower half of the screen, so everybody gathers beside Goku."""
    island = Place(image, text, ISLAND)
    island.person(YOUNG_GOHAN, (424, 416), when=both(flag(HOME_AGAIN), unset(STORY_OVER)))
    island.scene([
        Say(0, 'The wish brought back everyone Frieza had killed. The Namekians came to Earth '
               'without a world of their own, and Dr. Brief gave them rooms.'),
        Say(0, 'Of Goku there was no sign. Until one quiet morning, a year later...'),
        walk(YOUNG_GOHAN, 422, 386, 200) + face(YOUNG_GOHAN, LEFT) + face(PLAYER, RIGHT),
        say(YOUNG_GOHAN, 'DAD! You came back!'),
        goku("Hey, Gohan! Look how big you've gotten!"),
        face(KRILLIN, LEFT) + face(BULMA, RIGHT) + walk(ROSHI, 316, 384, 150) + face(ROSHI, RIGHT)
        + walk(PICCOLO, 476, 386, 200) + face(PICCOLO, LEFT),
        say(KRILLIN, 'Being dead is overrated, pal. Thanks for getting even.'),
        face(PLAYER, LEFT),
        say(BULMA, 'A YEAR, Goku! Do you know what a phone is?'),
        face(PLAYER, RIGHT),
        say(PICCOLO, 'Hmph. I knew one planet could not finish you.'),
        goku("It's a long story. Uh... Is there anything to eat?"),
        say(YOUNG_GOHAN, "Mom's cooking! She sets a plate for you every single day."),
        goku('Then what are we waiting for? Flying Nimbus!'),
        raise_flag(MET_FRIENDS) + travel(HOME, *GARDEN)],
        both(flag(HOME_AGAIN), unset(MET_FRIENDS), unset(STORY_OVER)))
    island.save()


def come_home(image, text):
    home = Place(image, text, HOME)
    dinner = both(flag(MET_FRIENDS), unset(STORY_OVER))
    home.person(YOUNG_GOHAN, BESIDE_GOKU, when=dinner)
    home.scene([
        face(PLAYER, UP) + face(YOUNG_GOHAN, UP) + wait(30),
        goku("Chi-Chi! I'm home!"),
        walk(CHICHI, *BEFORE_GOKU, 150) + face(CHICHI, DOWN),
        say(CHICHI, 'GOKU! A whole year without one word! Do you know how many dinners went '
                    'cold?'),
        goku('Sorry, Chi-Chi. I got lost. Space is really, really big.'),
        say(CHICHI, "You're impossible! ...Welcome home."),
        say(YOUNG_GOHAN, 'Is it over now, Dad? Nobody else is coming?'),
        goku("Nobody I know of. And if they do, we'll be ready. But first, dinner!"),
        play_sound(FANFARE) + learn_skill(SUPER_SAIYAN) + raise_flag(STORY_OVER),
        Say(0, 'THE END'),
        roll_credits() + travel(HOME, *GARDEN)], dinner)
    home.person(YOUNG_GOHAN, (240, 336), when=once(STORY_OVER), steps=[
        say(YOUNG_GOHAN, 'I finished my homework! Can we train now, Dad?'),
        goku("Sure! Just don't tell your mom.")])
    home.scene([
        Say(0, 'Earth is at peace, and Goku is home. He can turn into a Super Saiyan now, away '
               'from the house: press L to choose it, then hold B.'),
        Say(0, 'Stand on a blue pad, like the one by the bridge, and press A to fly to friends. '
               'Some people still need help. Thank you for playing!'),
        raise_flag(FREE)], both(flag(STORY_OVER), flag(MET_FRIENDS), unset(FREE)))
    home.save()


def greet_goku(image, text):
    """People in places that only the flight pads reach."""
    lookout = Place(image, text, LOOKOUT)
    lookout.person(KAMI, (300, 376), when=once(HOME_AGAIN), steps=[
        say(KAMI, 'From here I watched the whole Earth cheer for you, Goku. It is quiet now. '
                  'Listen, you can hear the wind again.')])
    lookout.save()
    lab = Place(image, text, LAB)
    lab.person(BRIEF, (200, 104), when=once(HOME_AGAIN), steps=[
        say(BRIEF, 'Goku! I built that ship for you, and you left it on a planet that blew up. '
                   'Ah, well. My guests keep me busy enough.'),
        *fly(LAB)])
    lab.person(OLD_NAMEKIAN, (228, 84), when=once(HOME_AGAIN), steps=[
        say(OLD_NAMEKIAN, 'You avenged our people. Soon the Dragon Balls will find us a new '
                          'world, with room for many trees.')])
    lab.person(YOUNG_NAMEKIAN, (252, 84), when=once(HOME_AGAIN), steps=[
        say(YOUNG_NAMEKIAN, 'Everything here is blue, like our grass! And they have something '
                            'called ice cream!')])
    lab.save()


def add_homecoming(image, text):
    image.swap(CREDITS_SKIP, '0121', '0021')  # A or B ends them, as from the title screen.
    meet_friends(image, text)
    come_home(image, text)
    greet_goku(image, text)
    open_flight_pads(image, text)
