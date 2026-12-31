"""The road from the Lookout to the wastelands: the North woods and Pepper Town.

It is the road of The Legacy of Goku. The woods, one street and the lost boy are on Goku's way. The
bank, its robbers and the homes beside the cafe are there for whoever has the time.
"""
from atlas import (ANNOUNCERS_HOME, BANK, CAFE, CITY_EAST, CITY_NORTH, CITY_WEST, LOOKOUT,
                   MOTHERS_HOME, NORTH_WOODS, ORIGINALS, SHOP, STREET, TOWN, WASTES, WORKSHOP)
from cast import (ANNOUNCER, CAPSULE, DINOSAUR, GOKU, INVENTOR, LOST_BOY, MOTHER, NURSE, POLICE,
                  ROBBER, SQUIRREL, TOWNSPEOPLE, WOLF)
from enemies import ROBBER_TYPE, SQUIRREL_TYPE, WOLF_TYPE, WOODS_DINOSAUR_TYPE
from flags import (ASKED_FOR_BOY, BOY_HOME, FOUND_BOY, FOUND_CAPSULE, IN_TOWN, ON_ROAD,
                   PASSED_QUIZ, PICCOLO_DEAD, ROBBERS_BEATEN, SAVED_BANK)
from log1 import read_map
from maps import door, replace_map
from music import INDOORS, WOODS
from otherworld import WASTES_START
from places import NAME_FIELD, ON_ARRIVAL, Place, name_place, once, open_place, until
from script import (DOWN, DYNA_CAP, PLAYER, SENZU_BEAN, UP, When, both, carries, face,
                    first_choice, flag, give_item, heal, lacks, raise_flag, say, second_choice,
                    take_item, travel, unset, vanish)
from signs import paint_signs
from steps import reward, until_home

# Ways between the maps, and where Goku comes out.
SOUTH_EDGE, FROM_TOWN, FROM_WOODS = (176, 620, 248, 640), (212, 600), (104, 40)
SOUTH_OF_WASTES, WEST_END = (88, 292, 208, 320), (24, 144)
BANK_DOOR, OUTSIDE_BANK = (384, 72, 405, 86), (392, 96)
SHOP_DOOR, OUTSIDE_SHOP = (168, 72, 185, 86), (174, 96)
WEST_OF_CAFE, EAST_OF_CAFE = (32, 196), (272, 196)
ROOM_DOOR, INSIDE = (104, 145, 136, 160), (116, 136)
PAD = 640, 112
# As in the original, nobody leaves town while the boy is missing. Older saves can be past that.
ROAD_CLOSED = both(unset(BOY_HOME), unset(PICCOLO_DEAD))
KEEPER, BEFORE_KEEPER = (56, 104), (72, 144)
TURNED_BACK = [
    When(flag(FOUND_BOY),
         say(POLICE, 'You found the boy, sir? Then talk to his mother first, down the street to '
                     'the south.')),
    When(unset(FOUND_BOY),
         say(POLICE, 'Sorry, sir. A boy is missing in the North woods, and nobody goes west until '
                     'he is home.'),
         say(GOKU, "A lost boy? Then I'd better find him, and fast!"),
         raise_flag(ASKED_FOR_BOY))]
# The original's animals, where it has them.
IN_THE_SNOW = {(WOLF_TYPE, WOLF): [(240, 192), (632, 296), (304, 488), (152, 504), (664, 432),
                                   (560, 464)],
               (SQUIRREL_TYPE, SQUIRREL): [(320, 336), (160, 408)],
               (WOODS_DINOSAUR_TYPE, DINOSAUR): [(240, 400)]}
SQUIRRELS_IN_TOWN = {STREET: [(400, 200), (560, 144)], TOWN: [(120, 200)]}
ANNOUNCERS_SPOT = 144, 112
LEDGE, BESIDE_MOTHER = (48, 72), (232, 136)


def fill_woods(image, text, alge):
    """A snowy forest around a frozen lake, with the original's wolves,
    two squirrels and a dinosaur."""
    woods = open_place(image, text, NORTH_WOODS)
    name_place(image, NORTH_WOODS, 'North Woods')
    woods.play(WOODS)
    replace_map(image, woods, read_map(alge, ORIGINALS[NORTH_WOODS]),
                [door(SOUTH_EDGE, DOWN, STREET, FROM_WOODS)], [PAD])
    woods.scene([
        face(PLAYER, DOWN),
        say(GOKU, "Brrr! Nimbus can't see a thing in this snow. Thanks, buddy, I'll walk from "
                  'here.'),
        say(GOKU, 'Pepper Town must be south of these woods, and the wastelands are just past '
                  'it.'),
        raise_flag(ON_ROAD)], until(ON_ROAD))
    for (kind, who), spots in IN_THE_SNOW.items():
        for spot in spots:
            woods.enemy(kind, who, spot)
    # He climbed the rocks to get away from the wolves.
    woods.person(LOST_BOY, LEDGE, when=until(FOUND_BOY), steps=[
        say(LOST_BOY, "Mister! Are the wolves gone? I climbed up super fast, but I don't know "
                      'how to climb down.'),
        When(flag(ASKED_FOR_BOY), say(GOKU, "It's all right, your mom sent me. Do you like "
                                            'clouds?')),
        When(unset(ASKED_FOR_BOY), say(GOKU, "It's all right, I'll take you home. Do you like "
                                             'clouds?')),
        say(LOST_BOY, 'Clouds?'),
        say(GOKU, 'Flying Nimbus!'),
        raise_flag(FOUND_BOY), travel(TOWN, *BESIDE_MOTHER)])
    woods.person(CAPSULE, (600, 304), when=until(FOUND_CAPSULE), steps=[
        raise_flag(FOUND_CAPSULE) + give_item(DYNA_CAP) + vanish(CAPSULE)])
    woods.save()


def add_squirrels(street, key):
    for spot in SQUIRRELS_IN_TOWN[key]:
        street.enemy(SQUIRREL_TYPE, SQUIRREL, spot)


def fill_street(image, text):
    """The street that Goku has to cross."""
    street = open_place(image, text, STREET)
    street.reroute(CITY_NORTH, NORTH_WOODS, FROM_TOWN)
    street.reroute(CITY_WEST, WASTES, WASTES_START)
    street.reroute(CITY_EAST, LOOKOUT, (300, 420))
    street.add_exit(door(SHOP_DOOR, UP, WORKSHOP, INSIDE))
    street.scene([
        face(PLAYER, DOWN),
        say(GOKU, 'So this is Pepper Town. The road to the wastelands goes west.'),
        raise_flag(IN_TOWN)], both(unset(IN_TOWN), unset(PICCOLO_DEAD)))
    street.desk([
        *until_home(
            [say(GOKU, "That's them, on the news! The Saiyans! All those cities... I hope "
                       'everyone got out.'),
             say(GOKU, 'And that dust cloud is in the wastelands. Gohan is there! I have to '
                       'hurry!')],
            [say(GOKU, "They're showing the wastelands. The grass is growing back already!")])],
        (200, 72, 328, 92))
    street.person(NURSE, (344, 104), [
        say(NURSE, 'You there! You look like you fell off a cloud. Hold still, this only takes a '
                   'moment.'),
        heal(),
        say(NURSE, 'There. Eat well, sleep well, and no more falling off clouds.')])
    street.person(POLICE, (456, 184), [
        When(flag(SAVED_BANK), say(POLICE, 'The bank is safe, and the streets are open. The '
                                           'wastelands are west of here, sir.')),
        When(unset(SAVED_BANK),
             say(POLICE, 'Robbers have the bank, down the street to the south! Better stay '
                         'away from there, sir.'))])
    street.person(POLICE, KEEPER, when=ROAD_CLOSED, steps=TURNED_BACK)
    # A region speaks once each time the map loads.
    street.region([*TURNED_BACK, travel(STREET, *BEFORE_KEEPER)], ROAD_CLOSED, ON_ARRIVAL,
                  (8, 80, 40, 220))
    lines = {TOWNSPEOPLE[3]: ((264, 104),
                              'Those Saiyans took out a whole army! They said so on TV!',
                              'I saw the aliens on TV, but then the picture went out.'),
             TOWNSPEOPLE[0]: ((104, 152),
                              'You came through the North woods? With all those wolves?',
                              'The snow is melting up north. The wolves are still there, though.')}
    for who, (spot, before, after) in lines.items():
        street.person(who, spot, until_home([say(who, before)], [say(who, after)]))
    add_squirrels(street, STREET)
    street.save()


def fill_cafe(image, text):
    cafe = open_place(image, text, CAFE)
    name_place(image, CAFE, 'Pepper Town Café')
    for home in MOTHERS_HOME, ANNOUNCERS_HOME:
        cafe.reroute(home, home, INSIDE)
    who = TOWNSPEOPLE[2]
    cafe.person(who, (104, 200), [
        say(who, "I'm only on my eighth cup today. Take the bank, take the TV shop, but if they "
                 "ever rob THIS place, I'll cry!")])
    who = TOWNSPEOPLE[1]
    cafe.person(who, (200, 208), until_home(
        [say(who, "I'd like to go out there and help. After lunch.\n"
                  'The man next door talks as if there was a crowd in his room.')],
        [say(who, 'Things have been quiet since the aliens left. I still eat a lot, though.')]))
    cafe.save()


def fill_bank(image, text, alge):
    bank = open_place(image, text, BANK)
    bank.copy(NAME_FIELD, TOWN)
    bank.play(INDOORS)
    replace_map(image, bank, read_map(alge, ORIGINALS[BANK]),
                [door(ROOM_DOOR, DOWN, TOWN, OUTSIDE_BANK)])
    bank.person(TOWNSPEOPLE[1], (72, 112), [
        say(TOWNSPEOPLE[1], 'They hit me on the head and tore the place up! I was the guard. I '
                            'mean, I am. I think.')])
    bank.desk([
        When(flag(SAVED_BANK),
             say(GOKU, "'Closed for repairs.' What a mess! Those robbers even broke the plants.")),
        When(unset(SAVED_BANK), say(GOKU, 'Nobody is at the counter. They must be hiding.'))],
        (104, 96, 200, 116))
    bank.save()


def fill_workshop(image, text, alge):
    """The home of the inventor, who lives behind the TV shop."""
    room = open_place(image, text, WORKSHOP)
    room.copy(NAME_FIELD, TOWN)
    room.play(INDOORS)
    replace_map(image, room, read_map(alge, ORIGINALS[WORKSHOP]),
                [door(ROOM_DOOR, DOWN, STREET, OUTSIDE_SHOP)])
    room.person(INVENTOR, (144, 112), [
        When(lacks(DYNA_CAP),
             say(INVENTOR, 'A capsule with a bath in it... no, a capsule with a cat in it... '
                           'Oh, hello! If you ever find one lying around, bring it to me!')),
        When(carries(DYNA_CAP),
             say(INVENTOR, "Is that a new Dyna-Cap? I have to take it apart! I'll trade you a "
                           'Senzu Bean for it!\n'
                           "- Deal!\n- I'll keep it."),
             When(first_choice(),
                  take_item(DYNA_CAP) + give_item(SENZU_BEAN),
                  say(GOKU, 'Where did you get a Senzu Bean?'),
                  say(INVENTOR, 'A cat sold it to me. Long story.')))])
    room.desk([say(GOKU, 'I think a bike like this ran into me once. The bike broke.')],
              (88, 88, 124, 112))
    room.desk([say(GOKU, 'Capsules, posters, a Capsule Corporation lamp... Bulma would like it '
                         'here.')], (152, 88, 208, 136))
    room.save()


def open_home(image, text, alge, key, exit_spot):
    """A room of the original on one side of the cafe."""
    home = open_place(image, text, key)
    home.copy(NAME_FIELD, TOWN)
    home.play(INDOORS)
    replace_map(image, home, read_map(alge, ORIGINALS[key]),
                [door(ROOM_DOOR, DOWN, CAFE, exit_spot)])
    return home


def fill_mothers_home(image, text, alge):
    """It is empty while she is out in the street, worried about her son."""
    home = open_home(image, text, alge, MOTHERS_HOME, WEST_OF_CAFE)
    home.person(MOTHER, (144, 112), when=once(BOY_HOME), steps=[
        say(MOTHER, "It's you! Sit down, there is plenty. It's the least I can do."),
        heal(),
        say(GOKU, 'Mmm! Thanks! Is there any more?'),
        say(MOTHER, 'You ate all of it? That was dinner until Friday!')])
    home.person(LOST_BOY, (88, 120), when=once(BOY_HOME), steps=[
        say(LOST_BOY, 'Mister, how do I get as strong as you?\n- Train!\n- Eat!'),
        When(first_choice(),
             say(GOKU, 'I carried milk to a whole island every morning, with a heavy shell on my '
                       'back.'),
             say(LOST_BOY, "Mom won't even let me carry the eggs.")),
        When(second_choice(),
             say(GOKU, 'Eat everything your mom cooks! It worked for my son.'),
             say(LOST_BOY, 'Even the spinach?'))])
    home.desk(until_home(
        [say(GOKU, "The news is on. Uh oh, that's a lot of broken houses. I hope everyone is "
                   'okay.')],
        [say(GOKU, "They're showing how to make dumplings. And I just missed the best part!")]),
        (56, 96, 124, 124))
    home.desk([
        When(flag(BOY_HOME), say(GOKU, 'He made a drawing of the wolves. The one with the hair '
                                       'must be me!')),
        When(unset(BOY_HOME), say(GOKU, 'Two beds, a big one and a small one. Nobody has slept in '
                                        'the small one.'))],
        (152, 108, 192, 136))
    home.save()


def quiz():
    """The man who announced every World Tournament Goku fought in asks him about them."""
    def ask(question, answers, right, *then):
        """Go on only with the right one of two answers."""
        return [say(ANNOUNCER, '\n- '.join([question, *answers])), When(right, *then)]

    return [
        When(flag(PASSED_QUIZ), *until_home(
            [say(ANNOUNCER, 'Three right answers from the champion himself! I wish the crowd had '
                            'seen that.')],
            [say(ANNOUNCER, 'Folks, he is back! When the next World Tournament comes, I want to '
                            'call your name again!'),
             say(GOKU, "I'll be there! I hope they still have the free lunch.")])),
        When(unset(PASSED_QUIZ),
             say(ANNOUNCER, "Ladies and gentlemen, he's here! Son Goku! I announced all three of "
                            'your World Tournaments!'),
             say(GOKU, "Oh, hey! You're the man with the microphone!"),
             *ask('Three questions, champion! Are you ready?',
                  ('Ready!', 'Not now.'), first_choice(),
                  say(ANNOUNCER, 'Question one! In your first final your leg was a hair too '
                                 'short.'),
                  *ask('Who became the champion?',
                       ('Jackie Chun', 'Yamcha'), first_choice(),
                       say(ANNOUNCER, 'Correct! Question two! In your second final you both fell '
                                      'out of the sky.'),
                       *ask('Who hit the ground last, and won?',
                            ('Krillin', 'Tien'), second_choice(),
                            say(ANNOUNCER, 'Correct! The last question! In your third final you '
                                           'beat Piccolo.'),
                            *ask('What did you give him afterwards?',
                                 ('A Senzu Bean', 'A black eye'), first_choice(),
                                 raise_flag(PASSED_QUIZ),
                                 say(ANNOUNCER, "That's right! He wins again! The champion takes "
                                                'it!'),
                                 *reward(1)))),
                  When(unset(PASSED_QUIZ),
                       say(ANNOUNCER, 'Ooh, that was wrong! Too bad! Come back when you '
                                      'remember.'))))]


def fill_announcers_home(image, text, alge):
    home = open_home(image, text, alge, ANNOUNCERS_HOME, EAST_OF_CAFE)
    home.person(ANNOUNCER, ANNOUNCERS_SPOT, quiz())
    home.desk([say(GOKU, "The names of all the champions. Jackie Chun, Tien, Goku... Hey, that's "
                         'me!')], (152, 88, 192, 104))
    home.desk([say(GOKU, "This fridge is full! But I'd better ask first. Chi-Chi made me "
                         'promise.')], (184, 106, 216, 130))
    home.save()


def fill_town(image, text):
    """Three robbers have the police pinned down outside the bank."""
    street = open_place(image, text, TOWN)
    street.reroute(SHOP, TOWN, (140, 96))  # The shop stays shut.
    street.add_exit(door(BANK_DOOR, UP, BANK, INSIDE))
    for beaten, spot in zip(ROBBERS_BEATEN, ((344, 104), (384, 184), (304, 152))):
        street.enemy(ROBBER_TYPE, ROBBER, spot, until(beaten), defeated=raise_flag(beaten))
    safe = both(*map(flag, ROBBERS_BEATEN))
    street.person(POLICE, (464, 104), [
        When(flag(SAVED_BANK), say(POLICE, 'All quiet, sir! Thanks to you.')),
        When(both(safe, unset(SAVED_BANK)),
             say(POLICE, 'You beat all three with your bare hands? Citizen, that was amazing!'),
             say(GOKU, 'No problem! They were pretty slow.'),
             say(POLICE, 'The bank would like to thank you. And if you ever need a job, call us!'),
             raise_flag(SAVED_BANK), *reward(2)),
        When(unset(SAVED_BANK),
             say(POLICE, "Get back, sir! Three armed men came out of that bank, and they won't "
                         'let us near it!'))])
    street.person(POLICE, (464, 184), [
        When(flag(SAVED_BANK), say(POLICE, "Between us, I was hiding. Please don't tell anybody.")),
        When(unset(SAVED_BANK), say(POLICE, 'My shots do nothing! Stay down, sir!'))])
    lines = [('Is it over? I only came to buy bread!', "What a day! I'm going home."),
             ('Aliens on the news, robbers in the street. I want to live in South City!',
              'Did you see that? One man, no gun, three robbers!'),
             ('I only guard the shop. That bank is not my problem.',
              'I was about to go in there, you know. My knee hurts today.'),
             ('Shh! Keep your head down!', 'You were so cool, mister! Do it again!')]
    spots = (80, 112), (56, 184), (184, 104), (528, 136)
    for who, spot, (before, after) in zip(TOWNSPEOPLE, spots, lines):
        street.person(who, spot, [When(flag(SAVED_BANK), say(who, after)),
                                  When(unset(SAVED_BANK), say(who, before))])
    # Once the boy is safe, they go home.
    street.person(LOST_BOY, (256, 104), when=both(flag(FOUND_BOY), unset(BOY_HOME)), steps=[
        say(LOST_BOY, "I'm never going into the woods again. Well, not this week.")])
    street.person(MOTHER, (232, 104), when=until(BOY_HOME), steps=[
        When(flag(BOY_HOME), say(MOTHER, 'He is grounded until he is thirty. Come and see us! '
                                          'We live next to the café.')),
        When(both(flag(FOUND_BOY), unset(BOY_HOME)),
             say(MOTHER, 'You found him! Oh, thank you! What were you thinking, young man?'),
             say(LOST_BOY, 'Mom, he beat up the wolves and we flew on a cloud!'),
             say(GOKU, 'Take care of him. I know how it feels to lose your son.'),
             say(MOTHER, 'Here, have this capsule. I found it in the street.'),
             raise_flag(BOY_HOME) + give_item(DYNA_CAP), *reward(2)),
        When(unset(FOUND_BOY),
             raise_flag(ASKED_FOR_BOY),
             say(MOTHER, 'My son went to play in the North woods and never came home. The police '
                         'are busy, and there are wolves! Will you look for him?'),
             say(GOKU, "The woods up north? I came through there. I'll keep my eyes open!"),
             say(MOTHER, 'He likes to climb the rocks in the west. Please be quick!'))])
    add_squirrels(street, TOWN)
    street.save()


def lead_back(image, text):
    """Without Nimbus, Goku walks home from the wastelands."""
    Place(image, text, WASTES).add_exit(door(SOUTH_OF_WASTES, DOWN, STREET, WEST_END))


def add_north_road(image, text, alge):
    name_place(image, TOWN, 'Pepper Town')
    fill_woods(image, text, alge)
    fill_street(image, text)
    fill_cafe(image, text)
    fill_workshop(image, text, alge)
    fill_mothers_home(image, text, alge)
    fill_announcers_home(image, text, alge)
    fill_town(image, text)
    fill_bank(image, text, alge)
    lead_back(image, text)
    paint_signs(image, STREET, CAFE)
