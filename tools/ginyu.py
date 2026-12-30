"""The Ginyu Squad, between the temple and Frieza's ship.

docs/NAMEK.md has the plan. The four wait in one valley, on the original's own map: Recoome blocks
the way up to Burter and Jeice, and Captain Ginyu only fights once they are beaten.
"""
from cast import (BURTER, FALLEN_BURTER, FALLEN_GINYU, FALLEN_JEICE, FALLEN_RECOOME, GINYU, JEICE,
                  KRILLIN, NAMEK_VEGETA, RECOOME, YOUNG_GOHAN)
from maps import door, keep_in_reach
from moves import GUNMAN, Plan
from music import CANYON, CHAMPION, TOURNAMENT
from namek import TEMPLE, VALLEY, open_original
from otherworld import goku
from places import once, tune, until
from script import (DOWN, FANFARE, HEAVY_BLOW, LEFT, PLAYER, RIGHT, UP, When, both, face,
                    first_choice, flag, play_music, play_sound, raise_flag, reload, say, travel,
                    unset, wait, walk, when_true)
from ship import ISLANDS, ISLANDS_START
from story import CYBORGS, GUNMEN

# Steps of the story. The islands start at the last.
(ARRIVED, CALLED_RECOOME, RECOOME_BEATEN, CALLED_PAIR, BURTER_BEATEN, JEICE_BEATEN, CALLED_GINYU,
 GINYU_BEATEN) = range(251, 259)
SQUAD_DONE = 260

# Enemy types that nothing else in the story uses.
RECOOME_TYPE, BURTER_TYPE, JEICE_TYPE, GINYU_TYPE = 97, 98, 99, 101
START, PAD = (664, 584), (740, 408)
FRIENDS = {KRILLIN: (640, 536), YOUNG_GOHAN: (712, 536), NAMEK_VEGETA: (704, 488)}
AFTER = {KRILLIN: (456, 472), YOUNG_GOHAN: (456, 504), NAMEK_VEGETA: (552, 456)}
BRIDGE, STAGE = (536, 256), (512, 416)  # Where Recoome and Ginyu wait.
PAIR = {BURTER: (656, 184), JEICE: (696, 200)}
# Where Goku stands after a fight. Left where he was, he could be stuck in someone lying there.
BY_RECOOME, BY_PAIR, END = (536, 312), (676, 172), (496, 488)


def set_squad(image):
    tune(image, RECOOME_TYPE, like=CYBORGS, level=12, hp=320, experience=500, strength=18,
         power=12, endurance=10)
    Plan(image, RECOOME_TYPE).fire(shots=4, charge=60, pause=0)
    tune(image, BURTER_TYPE, like=CYBORGS, level=12, hp=180, experience=400, strength=16,
         power=12, endurance=10)
    Plan(image, BURTER_TYPE).fire(shots=1, charge=6, pause=6)
    tune(image, JEICE_TYPE, like=GUNMEN, level=12, hp=160, experience=400, strength=16,
         power=14, endurance=10)
    Plan(image, JEICE_TYPE, GUNMAN).fire(shots=1, charge=14, pause=12)
    tune(image, GINYU_TYPE, like=CYBORGS, level=14, hp=400, experience=900, strength=18,
         power=16, endurance=12)
    Plan(image, GINYU_TYPE).fire(shots=3, charge=28, pause=4, follow=True)


def meet_friends(valley):
    checks = (unset(RECOOME_BEATEN), both(flag(RECOOME_BEATEN), unset(JEICE_BEATEN)),
              both(flag(BURTER_BEATEN), flag(JEICE_BEATEN)))
    hints = {
        KRILLIN: ('The big one on the bridge is Recoome. He hits like a truck!',
                  'Burter and Jeice are up on the cliffs. They always fight together!',
                  "Only the captain is left. Watch out, he's the strongest!"),
        YOUNG_GOHAN: ("Recoome is on the bridge. He didn't even blink when I hit him!",
                      'Two of them are up on the cliffs, Dad. I can hardly see the blue one move!',
                      "That's their captain down there. The others all do what he says.")}
    for friend, lines in hints.items():
        valley.person(friend, FRIENDS[friend], when=until(GINYU_BEATEN), steps=[
            When(check, say(friend, line)) for check, line in zip(checks, lines)])
    valley.person(NAMEK_VEGETA, FRIENDS[NAMEK_VEGETA], when=until(GINYU_BEATEN), steps=[
        say(NAMEK_VEGETA, 'Do not talk to me, Kakarot. Fight!')])
    valley.scene([
        face(PLAYER, UP) + face(YOUNG_GOHAN, DOWN) + face(KRILLIN, DOWN) + wait(30),
        say(YOUNG_GOHAN, 'DAD! You came!'),
        goku('Gohan! Krillin! You look terrible. Here, have a Senzu Bean each.'),
        play_sound(FANFARE) + wait(30),
        say(KRILLIN, "Phew! Goku, it's the Ginyu Squad, Frieza's best fighters. They play with "
                     'us like toys!'),
        face(PLAYER, RIGHT),
        goku("Vegeta? You're here too?"),
        say(KRILLIN, 'He wants the Dragon Balls before Frieza gets them. So do we. For now, that '
                     'makes us a team.'),
        goku('Works for me. Vegeta, catch!'),
        say(NAMEK_VEGETA, 'I did not ask for help. But I will not say no to a front row seat.'),
        goku('Rest, all of you. I trained a little on the way here.'),
        raise_flag(ARRIVED)], until(ARRIVED))


def fight_recoome(valley):
    waiting = unset(CALLED_RECOOME)
    valley.person(RECOOME, BRIDGE, when=waiting, steps=[
        say(RECOOME, "RE-COOOOOME! That was my best pose, and you didn't even clap!"),
        say(RECOOME, 'Nobody crosses this bridge without playing with me first.\n'
                     "- Let's play.\n- Later."),
        When(first_choice(),
             goku('All right. But I play to win.'),
             raise_flag(CALLED_RECOOME) + reload(VALLEY))])
    fighting = both(flag(CALLED_RECOOME), unset(RECOOME_BEATEN))
    valley.scene([play_music(TOURNAMENT)], fighting)
    valley.enemy(RECOOME_TYPE, RECOOME, (544, 312), fighting,
                 defeated=raise_flag(RECOOME_BEATEN) + wait(60) + travel(VALLEY, *BY_RECOOME))
    valley.person(FALLEN_RECOOME, (488, 312), when=once(RECOOME_BEATEN), steps=[
        say(RECOOME, 'Recoome is... out of poses...')])


def fight_pair(valley):
    """Burter and Jeice come together, and the last one to fall ends the fight."""
    challenge = [
        When(unset(RECOOME_BEATEN), say(JEICE, 'One at a time, mate. Play with Recoome first!')),
        When(flag(RECOOME_BEATEN),
             face(BURTER, LEFT) + face(JEICE, LEFT),
             say(BURTER, 'I am Burter! The fastest there is!'),
             say(JEICE, 'And I am Jeice! Together we are the Red and Blue Comets of the '
                        'universe!'),
             goku('Did you two rehearse that?\n- Show me the rest!\n- Take five, guys.'),
             When(first_choice(),
                  say(JEICE, 'For three weeks, mate! Get him, Burter!'),
                  raise_flag(CALLED_PAIR) + reload(VALLEY)))]
    for who, spot in PAIR.items():
        valley.person(who, spot, when=until(CALLED_PAIR), steps=challenge)
    over = both(flag(BURTER_BEATEN), flag(JEICE_BEATEN))
    for who, kind, beaten in ((BURTER, BURTER_TYPE, BURTER_BEATEN),
                              (JEICE, JEICE_TYPE, JEICE_BEATEN)):
        valley.enemy(kind, who, PAIR[who], both(flag(CALLED_PAIR), unset(beaten)),
                     defeated=raise_flag(beaten) + when_true(
                         over, wait(60) + travel(VALLEY, *BY_PAIR)))
        valley.scene([play_music(TOURNAMENT)], both(flag(CALLED_PAIR), unset(beaten)))
    valley.person(FALLEN_BURTER, (648, 188), when=over, steps=[
        say(BURTER, 'But... nobody is faster than me... Nobody...')])
    valley.person(FALLEN_JEICE, (704, 204), when=over, steps=[
        say(JEICE, 'Captain Ginyu will... wipe the floor with you, mate...')])


def fight_ginyu(valley):
    ready = both(flag(BURTER_BEATEN), flag(JEICE_BEATEN))
    valley.person(GINYU, STAGE, when=until(CALLED_GINYU), steps=[
        When(unset(ARRIVED), goku("He isn't even looking at me.")),
        When(ready,
             say(GINYU, 'Recoome, Burter AND Jeice? Hmph. A captain has to do everything himself.'),
             say(GINYU, 'Then behold the might of Captain Ginyu! And his new pose!\n'
                        '- Bring it on!\n- Not yet.'),
             When(first_choice(),
                  goku("You're strong. I can feel it. This is going to be fun!"),
                  raise_flag(CALLED_GINYU) + reload(VALLEY))),
        When(both(flag(ARRIVED), unset(JEICE_BEATEN)),
             say(GINYU, 'Left leg up... arms wide... now the smile. No, more teeth...'),
             say(GINYU, 'Silence! A great pose takes time. This one is for your funeral.'))])
    fighting = both(flag(CALLED_GINYU), unset(GINYU_BEATEN))
    valley.scene([play_music(CHAMPION)], fighting)
    valley.enemy(GINYU_TYPE, GINYU, (456, 440), fighting,
                 defeated=raise_flag(GINYU_BEATEN) + wait(60) + travel(VALLEY, *END))


def move_on(valley):
    """The others go ahead to the ship, and the way to the islands opens."""
    ending = both(flag(GINYU_BEATEN), unset(SQUAD_DONE))
    valley.person(FALLEN_GINYU, (520, 440), when=once(GINYU_BEATEN), steps=[
        say(GINYU, 'It had... a spin at the end...')])
    for friend, spot in AFTER.items():
        valley.person(friend, spot, when=ending)
    valley.scene([
        face(PLAYER, UP) + wait(30),
        say(GINYU, 'No... My victory pose... I practiced it for weeks...'),
        play_sound(HEAVY_BLOW) + wait(30),
        face(PLAYER, LEFT) + face(KRILLIN, RIGHT) + face(YOUNG_GOHAN, RIGHT)
        + face(NAMEK_VEGETA, LEFT),
        say(KRILLIN, "You're amazing, Goku! All four of them!"),
        say(NAMEK_VEGETA, 'Hmph. You let them live. That softness will kill you, Kakarot.'),
        say(YOUNG_GOHAN, "Dad, Frieza's ship is past the islands, up that path in the "
                         "north-west. Vegeta says there's armor in it!"),
        goku("You three go ahead and get some. I'll be right there. I just need a minute."),
        walk(KRILLIN, 368, 440, 200) + walk(YOUNG_GOHAN, 368, 472, 200),
        raise_flag(SQUAD_DONE) + reload(VALLEY)], ending)
    corner = 0, 0, 208, 136
    valley.scene([travel(ISLANDS, *ISLANDS_START)], once(SQUAD_DONE), area=corner)
    valley.scene([
        goku("I can't go on. The others still need me here."),
        walk(PLAYER, 248, 120)], until(SQUAD_DONE), area=corner)


def add_squad(image, text, alge):
    set_squad(image)
    valley = open_original(image, text, alge, VALLEY, [
        door((625, 617, 743, 647), DOWN, TEMPLE, (1384, 60))], pads=[PAD], song=CANYON)
    meet_friends(valley)
    fight_recoome(valley)
    fight_pair(valley)
    fight_ginyu(valley)
    move_on(valley)
    valley.save()
    keep_in_reach(image, valley)
