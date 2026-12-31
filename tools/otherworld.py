"""The chapter after Raditz: Snake Way, HFIL, King Kai's training and the way home.

docs/OTHERWORLD.md has the plan. In a chase, each time Goku reaches the runner a story flag goes
up and the map loads again, with the runner somewhere else or gone.
"""
from struct import pack

from atlas import (BEND, GROVE, HFIL_BRIDGE, HFIL_FALLS, HFIL_LANDING, HFIL_LEDGES, KAIS_HOUSE,
                   KAIS_PLANET, LAKE, LEDGE, LOOKOUT, MAZE, NORTH_WOODS, ORCHARD, ORIGINALS, PALACE,
                   SHORE, SIDE_PATHS, SNAKE_WAY)
from cast import (BARRIER, BUBBLES, CLOUD, FALLEN_RADITZ, GOKU, GOZ, GREGORY, KAMI, KING_KAI, MEZ,
                  RADITZ, ZOMBIE)
from enemies import (BANDITS, CLOUD_TYPE, RADITZ_TYPE, ROBBER_TYPE, SNAKE_TYPE, WOLF_TYPE,
                     ZOMBIE_TYPE)
from flags import (BACK_ON_EARTH, BEAT_BROTHER, BUBBLES_RAN, CAUGHT_GOZ, FELL, FOUND_BROTHER,
                   GOZ_LEFT_BEND, GOZ_LEFT_LEDGE, GREGORY_RAN, GREGORY_STARTED, LANDED_IN_HFIL,
                   LEFT_HFIL, LONG_WALK, MET_KAI, MET_MEZ, PICCOLO_DEAD, PICKED_FRUIT,
                   REMATCH_OVER, RETURNED_SPIRITS, TAUGHT_KAIOKEN, TAUGHT_SPIRIT_BOMB, TRAINED)
from log1 import read_map
from maps import door, joined_exit, keep_in_reach, replace_map
from music import BROTHERS
from places import ALWAYS, ON_ARRIVAL, name_place, once, open_place, tune, until
from script import (COMMANDS, DOWN, FANFARE, GIVE_POINTS, HEAVY_BLOW, KAIOKEN, KAMEHAMEHA, LEFT,
                    PLAYER, RIGHT, SPIRIT_BOMB, UP, When, both, face, fade_out, first_choice, flag,
                    give_points, heal, learn_skill, lie_down, play_music, play_sound, raise_flag,
                    reload, say, show_wish, stand_up, travel, unset, wait, walk, wear)
from sidequests import add_lookout_friends, add_princess_snake
from spirits import add_spirits, leads_no_one
from speed import faster
from steps import goku

# The barrier around King Yemma's tree.
FENCE = [(432, 250), (432, 264), (448, 274), (464, 274), (480, 264), (480, 250)]
# Zombies come from Buu's Fury. The original has only angry spirits here, fourteen of them.
DEAD, ANGRY = (ZOMBIE_TYPE, ZOMBIE), (CLOUD_TYPE, CLOUD)
SIDE_PATH_ENEMIES = ([(ANGRY, (130, 120))],
                     [(DEAD, (120, 264)), (ANGRY, (170, 200))],
                     [(DEAD, (120, 200)), (ANGRY, (220, 200)), (ANGRY, (170, 210))])
WASTES_START = 150, 250  # Where the next chapter begins.
TRAINING, REMATCH = 10, 5


def add_give_points(image):
    """Make a script command that adds its operand to Goku's unspent stat points."""
    code = bytes.fromhex('0168 0139 0160 8900 0918 4968'  # Pop the operand into r1.
                         '024a 1378 5b18 1370 7047 c046')  # Add it to the byte named below.
    routine = image.put(code + pack('<I', 0x0300158C))
    image.point(COMMANDS + 4*GIVE_POINTS, routine + 1)  # The low bit marks Thumb code.


KAIOKEN_LESSON = [
    say(KING_KAI, 'And one more thing, my own secret: the Kaio-ken! It makes you faster and '
                  'stronger for a short time.'),
    learn_skill(KAIOKEN) + raise_flag(TAUGHT_KAIOKEN) + play_sound(FANFARE),
    say(KING_KAI, "Choose it the same way, hold B, then let go. You're an easy target while you "
                  'do. When it wears off, catch your breath before you try again!')]

SPIRIT_BOMB_LESSON = [
    say(KING_KAI, 'And for the day when nothing else helps: the Spirit Bomb! Raise your hands, '
                  'and every living thing will lend you some of its strength.'),
    learn_skill(SPIRIT_BOMB) + raise_flag(TAUGHT_SPIRIT_BOMB) + play_sound(FANFARE),
    say(KING_KAI, "Hold B until it's big. It's slow, so keep away from your enemy while it "
                  'grows, and let him walk right into it!')]


def fill_snake_way(image, text):
    """Goku enters on the right. The road repeats once before he falls."""
    road = open_place(image, text, SNAKE_WAY)
    far_end = (90, 100, 170, 260)
    road.scene([
        goku('This road just keeps going. Did I pass that spike already?'),
        raise_flag(LONG_WALK), travel(SNAKE_WAY, 940, 188)], until(LONG_WALK), area=far_end)
    road.scene([
        goku("I'm so hungry I could eat the road. Is that a noodle down there?"),
        walk(PLAYER, 130, 215), face(PLAYER, DOWN), wait(20),
        goku('Whoa! Whoa, whoa, WHOA!'),
        walk(PLAYER, 130, 420, 300), raise_flag(FELL), travel(HFIL_LANDING, 190, 190)],
        both(flag(LONG_WALK), unset(FELL)), area=far_end)
    road.save()


def fill_landing(image, text):
    landing = open_place(image, text, HFIL_LANDING)
    landing.scene([
        lie_down(), wait(60), goku('Ow... That was a long way down.'), stand_up(), wait(20),
        face(PLAYER, RIGHT), goku('Hey, somebody lives here!'), raise_flag(LANDED_IN_HFIL)],
        until(LANDED_IN_HFIL))
    landing.person(MEZ, (250, 190), [
        When(unset(MET_MEZ),
             say(MEZ, 'Another one off the road! Welcome to the Home For Infinite Losers, pal!'),
             goku("Hi! I'm looking for King Kai. Which way is up?"),
             say(MEZ, 'My buddy Goz knows one. But he guards the fruit in the orchard, and he has '
                      'no time for losers.'),
             raise_flag(MET_MEZ)),
        When(both(unset(RETURNED_SPIRITS), unset(CAUGHT_GOZ)),
             say(MEZ, 'Help out our assistant, the blue fellow over there. Then maybe Goz will '
                      'have time for you.')),
        When(flag(RETURNED_SPIRITS),
             say(MEZ, 'Goz is on the path to the right. He never waits long.'))])
    landing.save()
    # A dead end to grow stronger in.
    for key, enemies in zip(SIDE_PATHS, SIDE_PATH_ENEMIES):
        side = open_place(image, text, key)
        for enemy, spot in enemies:
            side.enemy(*enemy, spot, when=leads_no_one())  # They let a spirit pass.
        side.save()


def fill_race(image, text):
    """Goz waits on two maps, and gives up on the third."""
    bend = open_place(image, text, BEND)
    bend.person(GOZ, (190, 110), when=until(GOZ_LEFT_BEND), steps=[
        When(unset(RETURNED_SPIRITS),
             say(GOZ, 'Huh? What do you want, halo head?'),
             goku("I'm looking for the way to King Kai."),
             say(GOZ, "Nobody sees anybody while I'm on duty! I guard King Yemma's fruit. Go "
                      'and help our assistant, he lost his spirits again.')),
        When(flag(RETURNED_SPIRITS),
             goku("Hey, Goz! I bet I'm faster than you!"),
             say(GOZ, 'Faster than ME? Ha! Try to catch me, slowpoke!'),
             raise_flag(GOZ_LEFT_BEND), reload(BEND))])
    bend.save()

    ledge = open_place(image, text, LEDGE)
    ledge.person(GOZ, (190, 90), when=both(flag(GOZ_LEFT_BEND), unset(GOZ_LEFT_LEDGE)), steps=[
        say(GOZ, 'Still behind me? I even stopped for a nap!'),
        raise_flag(GOZ_LEFT_LEDGE), reload(LEDGE)])
    ledge.enemy(*DEAD, (110, 120))
    ledge.enemy(*ANGRY, (60, 100))
    ledge.reroute(HFIL_LEDGES, LAKE, (170, 224))
    ledge.save()

    lake = open_place(image, text, LAKE)
    lake.person(GOZ, (110, 170), when=once(GOZ_LEFT_LEDGE), steps=[
        When(unset(CAUGHT_GOZ),
             say(GOZ, '*huff* Okay... *puff* You win. Nobody ever kept up before.'),
             goku('That was fun! You should sit down for a while. Take all the time you need!'),
             say(GOZ, 'Good idea... Hey, who is watching the fruit now?'),
             goku('Er... See you later, Goz!'),
             raise_flag(CAUGHT_GOZ)),
        say(GOZ, 'Five more minutes. *puff* Then I go back past the water, to my orchard.'),
        say(GOZ, 'Stay out of the grove below it. A sore loser with a tail is sulking there.')])
    # The way back is behind the fence on the right.
    lake.region([travel(LEDGE, 190, 40)], ALWAYS, ON_ARRIVAL, (272, 96, 304, 312))
    lake.desk([
        goku("A whole lake of cherry juice! Don't mind if I... Wait."),
        goku("That's not juice! Bleh! Who puts a pond of BLOOD next to a path?")],
        (0, 120, 88, 152))
    lake.reroute(HFIL_LEDGES, SHORE, (90, 270))
    lake.save()


def fill_orchard(image, text):
    shore = open_place(image, text, SHORE)
    shore.enemy(*DEAD, (150, 180))
    shore.enemy(*ANGRY, (200, 80))
    shore.reroute(HFIL_LEDGES, LAKE, (30, 200))
    shore.reroute(HFIL_BRIDGE, ORCHARD, (24, 236))
    shore.save()

    orchard = open_place(image, text, ORCHARD)
    orchard.reroute(HFIL_FALLS, SHORE, (280, 60))
    orchard.reroute(MAZE, GROVE, (30, 80))
    for spot in FENCE:  # The assistant lifts it while Goz is away.
        orchard.person(BARRIER, spot, when=until(CAUGHT_GOZ), steps=[
            goku("What a fruit! My stomach is growling. But I can't get through this light. "
                 'Somebody who works here must know how.')])
    orchard.desk([
        When(both(flag(CAUGHT_GOZ), unset(PICKED_FRUIT)),
             goku("The barrier is gone! And the fruit came right off. I'm so hungry..."),
             raise_flag(PICKED_FRUIT), reload(ORCHARD))], (420, 240, 490, 290))
    chased = both(flag(PICKED_FRUIT), unset(LEFT_HFIL))
    orchard.person(GOZ, (400, 268), when=chased)
    orchard.scene([
        face(PLAYER, LEFT),
        say(GOZ, 'HEY! Put that down! Do you know what King Yemma does to people who touch his '
                 'fruit? Do you know what he does to ME?'),
        goku('You can have it back! If you show me the way to King Kai.'),
        say(GOZ, 'Hold on... The race. The rest by the lake. That was all a TRICK!'),
        goku('It was a good race, though!'),
        say(GOZ, "It was. Fine, a deal is a deal. There's a crack here that needs a good kick..."),
        play_sound(HEAVY_BLOW) + wait(40),
        say(GOZ, "There! It drops you off right at King Kai's door."),
        goku("Thanks, Goz! You're all right!"),
        say(GOZ, "Heh heh... I didn't tell him how heavy everything is up there."),
        raise_flag(LEFT_HFIL), travel(KAIS_PLANET, 152, 400)], chased)
    orchard.save()


def fill_rematch(image, text):
    """Raditz is in the grove below the orchard. Goku can leave without ever meeting him."""
    grove = open_place(image, text, GROVE)
    grove.reroute(MAZE, ORCHARD, (360, 270))
    grove.person(RADITZ, (190, 170), when=until(FOUND_BROTHER))
    grove.scene([
        walk(PLAYER, 130, 170), face(PLAYER, RIGHT), face(RADITZ, LEFT),
        goku('Raditz! So this is where you ended up.'),
        say(RADITZ, 'Kakarot! One lucky shot, and I am stuck with two giggling ogres!'),
        goku('Mez and Goz? I like them!'),
        say(RADITZ, 'Enough! This time there is no Namekian to help you.'),
        raise_flag(FOUND_BROTHER), reload(GROVE)], until(FOUND_BROTHER),
        area=(48, 144, 288, 288))  # Below the save pad.
    fighting = both(flag(FOUND_BROTHER), unset(BEAT_BROTHER))
    grove.scene([play_music(BROTHERS)], fighting)
    grove.enemy(RADITZ_TYPE, RADITZ, (190, 170), fighting,
                defeated=raise_flag(BEAT_BROTHER) + wait(60) + travel(GROVE, 150, 170))
    grove.person(FALLEN_RADITZ, (190, 170), when=once(BEAT_BROTHER), steps=[
        say(RADITZ, 'Go away, Kakarot. I am resting.')])
    grove.scene([
        face(PLAYER, RIGHT),
        say(RADITZ, 'Twice... And this time you did it alone.'),
        goku('That was a great match! Come and train with me. King Kai lives right up there!'),
        say(RADITZ, 'Save your pity. Next to Vegeta and Nappa, I am nothing. You will see.'),
        give_points(REMATCH),
        goku("Then I'd better keep going. I feel stronger already! I have 5 points to spend."),
        raise_flag(REMATCH_OVER)], both(flag(BEAT_BROTHER), unset(REMATCH_OVER)))
    grove.save()
    keep_in_reach(image, grove)


def add_chase(place, key, who, flags, start, spots, lines):
    """Someone who runs off to the next spot each time, until the last flag."""
    for run, spot, line in zip(flags, spots, lines):
        x, y = spot
        place.person(who, spot, when=both(start, unset(run)), steps=[
            *line, raise_flag(run), reload(key)], wander=(x-24, y-24, x+24, y+24))
        start = flag(run)


def fill_planet(image, text, alge):
    planet = open_place(image, text, KAIS_PLANET)
    # Walking off one side comes back on the other, because the planet is tiny. The way up and
    # down is along the road.
    replace_map(image, planet, read_map(alge, ORIGINALS[KAIS_PLANET]), [
        joined_exit((0, 0, 32, 480), LEFT, KAIS_PLANET, (656, 0)),
        joined_exit((680, 0, 720, 480), RIGHT, KAIS_PLANET, (64, 0)),
        joined_exit((112, 0, 192, 40), UP, KAIS_PLANET, (112, 416)),
        joined_exit((112, 448, 192, 480), DOWN, KAIS_PLANET, (112, 32)),
        door((288, 176, 324, 200), UP, KAIS_HOUSE, (120, 132))])
    planet.desk([goku('Wow, King Kai drives a car! On a planet this small?')], (112, 144, 184, 176))
    planet.desk([
        goku('The garage is empty. Then why is the car out there?'),
        say(KING_KAI, 'So that I can look at it! It moves in here as soon as it rains. Any '
                      'century now.')],
        (400, 152, 496, 184))
    caught, bopped = BUBBLES_RAN[-1], GREGORY_RAN[-1]
    # Later steps come first, so that none runs right after the one that unlocks it.
    planet.person(KING_KAI, (300, 290), [
        When(both(flag(bopped), unset(TRAINED)),
             say(KING_KAI, 'Remarkable! King Yemma needed a whole month for that!'), *faster(),
             give_points(TRAINING),
             say(KING_KAI, 'All that running made you much stronger. Look at your status screen, '
                           'you have 10 points to spend!'),
             say(KING_KAI, 'You have earned a real attack, too: the Kamehameha! It beats '
                           'everything you have.'),
             learn_skill(KAMEHAMEHA) + play_sound(FANFARE),
             say(KING_KAI, 'Press L to choose it. Then hold B to gather energy, and let go to '
                           'fire.'),
             *KAIOKEN_LESSON, *SPIRIT_BOMB_LESSON,
             say(KING_KAI, 'Wait... My antennae are buzzing. Your friends have all seven Dragon '
                           'Balls, and they are calling the dragon!'),
             goku('Then I can go home! Thank you, King Kai. I hope I never have to come back!'),
             say(KING_KAI, 'Hey! ...Oh, a joke. Good one! Now hurry, the Saiyans are close!'),
             fade_out() + show_wish(), raise_flag(TRAINED), wear(GOKU),
             travel(LOOKOUT, 300, 420)),
        When(both(flag(GREGORY_STARTED), unset(bopped)),
             say(KING_KAI, 'Bop Gregory on the head! He is small, green and very rude.')),
        When(both(flag(caught), unset(GREGORY_STARTED)),
             say(KING_KAI, 'You caught him! Next, bop Gregory on the head with this mallet.'),
             say(KING_KAI, "Swing hard! He's tougher than he looks."),
             raise_flag(GREGORY_STARTED), reload(KAIS_PLANET)),
        When(both(flag(MET_KAI), unset(caught)),
             say(KING_KAI, 'Go on, catch Bubbles! He never holds still for long.')),
        When(unset(MET_KAI),
             goku('My legs... So heavy... Are you King Kai?'),
             say(KING_KAI, 'The one and only! Did you come all this way for my jokes?'),
             goku('Two Saiyans are coming to Earth. Please train me!'),
             say(KING_KAI, 'Saiyans? Then we start right now. Things weigh ten times more here.'),
             say(KING_KAI, 'First, catch my monkey. Go, Bubbles!'),
             raise_flag(MET_KAI), reload(KAIS_PLANET))])
    add_chase(planet, KAIS_PLANET, BUBBLES, BUBBLES_RAN, flag(MET_KAI),
              [(470, 350), (250, 400), (560, 200)],
              [[say(BUBBLES, 'Ook! Ook ook!')], [say(BUBBLES, 'Eek! Ook!')],
               [say(BUBBLES, 'Ook... *pant* ...ook.'), goku('Got you!')]])
    add_chase(planet, KAIS_PLANET, GREGORY, GREGORY_RAN, flag(GREGORY_STARTED),
              [(480, 220), (64, 220), (640, 130)],
              [[say(GREGORY, 'Missed me by a mile!')], [say(GREGORY, 'Too slow, big hair!')],
               [say(GREGORY, 'OW! All right, all right! He passes!')]])
    planet.save()


def fill_room(image, text, alge):
    room = open_place(image, text, KAIS_HOUSE)
    room.regions = []
    # The doorway is just as wide as Goku, so the exit starts in front of it.
    replace_map(image, room, read_map(alge, ORIGINALS[KAIS_HOUSE]), [
        door((96, 140, 144, 160), DOWN, KAIS_PLANET, (306, 212))])
    room.desk([goku("'Universal Joke Contest, second place.' I wonder who won?")],
              (24, 96, 80, 140))
    room.desk([goku('Lunch! He made enough for ten people. So, one for me.'), heal(),
               goku('Ahh. Much better!')], (88, 96, 160, 140))
    room.save()


def fill_lookout(image, text):
    lookout = open_place(image, text, LOOKOUT)
    lookout.reroute(PALACE, LOOKOUT, (312, 262))
    lookout.person(KAMI, (300, 376), when=until(PICCOLO_DEAD), steps=[
        say(KAMI, 'The wastelands lie past Pepper Town. Hurry, your friends cannot hold out for '
                  'long.\n'
                  "- I'm on my way!\n- Give me a moment."),
        When(first_choice(), goku('Flying Nimbus!'), travel(NORTH_WOODS, 576, 88))])
    lookout.scene([
        face(PLAYER, UP),
        say(KAMI, 'Welcome back to the living, Goku.'),
        goku('Hi, Kami! Am I in time?'),
        say(KAMI, 'Only just. The Saiyans have landed, and your friends are losing.'),
        goku("Then I'm on my way!"), raise_flag(BACK_ON_EARTH)], until(BACK_ON_EARTH))
    lookout.save()


def add_otherworld(image, text, alge):
    add_give_points(image)
    name_place(image, KAIS_PLANET, "King Kai's Planet")
    name_place(image, SNAKE_WAY, 'Snake Way')
    tune(image, ZOMBIE_TYPE, experience=30, hp=45, level=5, strength=12, power=0, endurance=6)
    tune(image, CLOUD_TYPE, like=BANDITS, level=4, hp=30, experience=25, strength=11, power=0,
         endurance=5)
    tune(image, SNAKE_TYPE, like=BANDITS, level=6, hp=110, experience=90, strength=12, power=0,
         endurance=5)
    tune(image, ROBBER_TYPE, like=BANDITS, level=5, hp=45, experience=60, strength=11, power=0,
         endurance=6)
    tune(image, WOLF_TYPE, like=BANDITS, level=5, hp=35, experience=45, strength=10, power=0,
         endurance=4)
    fill_snake_way(image, text)
    fill_landing(image, text)
    fill_race(image, text)
    fill_orchard(image, text)
    fill_rematch(image, text)
    fill_planet(image, text, alge)
    fill_room(image, text, alge)
    fill_lookout(image, text)
    add_princess_snake(image, text, SNAKE_WAY)
    add_spirits(image, text, HFIL_LANDING, SIDE_PATHS)
    add_lookout_friends(image, text, LOOKOUT)
