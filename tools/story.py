"""The story from Roshi's Island to the Other World, following The Legacy of Goku.

Each function fills one or more original maps. A flag marks each step of the story, and a map
loads again whenever its people have to change.
"""
from atlas import (BACK_ROOM, BEDROOM, CAVE, CITY, DEEP_WOODS, GOHANS_ROOM, HOME, HOUSE, ISLAND,
                   OFFICE, OUTSIDE_OFFICE, RADITZ_CRATER, SNAKES_HEAD, SNAKE_WAY, VILLAGE, WOODS)
from cast import (BEAM, BULMA, CHICHI, DEAD_GOKU, FALLEN_RADITZ, GOHAN, GOKU, KAMI, KRILLIN,
                  PICCOLO, RADITZ, ROSHI, TURTLE, YEMMA)
from enemies import BANDITS, BOMBERS, CYBORGS, GUNMEN, MERCENARIES, RADITZ_TYPE
from flags import (ATE_FISH, CAUGHT_FISH, FOUND_RADITZ, GOHAN_TAKEN, HOME_AGAIN, LEFT_HOME,
                   MET_BULMA, MET_GOHAN, MET_KRILLIN, MET_YEMMA, PROLOGUE, RADITZ_BEATEN,
                   RADITZ_DEAD, RADITZ_LANDED, TRUCE)
from lessons import FIRST_STEPS, SAVING, explain_points, teach_fighting
from maps import wall_off
from moves import Plan
from music import DANGER
from opening import SAVE_MENU
from places import Place, name_place, once, open_place, tune, until
from script import (DOWN, HEAVY_BLOW, LEFT, PLAYER, RIGHT, UP, Say, When, blast, both, face,
                    first_choice, flag, heal, lie_down, play_music, play_sound, raise_flag, say,
                    stand_up, travel, unset, vanish, wait, walk, wear)
from sidequests import MAGAZINE_TALK, add_friends, add_magazines
from steps import goku, reward
from village import ENTRANCE, add_village

CRATER_RIM = 46  # A row of cells.
# The rocks in the middle of the crater, in cells: columns and rows.
ROCKS = range(24, 32), range(27, 34)
FACE_OFF = (144, 208), (192, 208)  # Goku and Raditz, beside the rocks.
BEACH = (396, 384)  # Where Goku stands on the island during scenes.
TURTLE_AT, TURTLES_BEACH = (332, 544), (296, 528, 372, 560)


def set_enemies(image):
    # At level 1 a blow from Goku takes 1 or 2. Fighting most of the woods should bring him to
    # level 3 or 4, where Raditz can be beaten but wins against a careless player.
    tune(image, BANDITS, level=1, hp=14, experience=30, strength=7, power=0, endurance=1)
    tune(image, BOMBERS, level=1, hp=12, experience=30, strength=6, power=6, endurance=1)
    tune(image, GUNMEN, level=2, hp=18, experience=38, strength=8, power=6, endurance=2)
    tune(image, MERCENARIES, level=3, hp=24, experience=48, strength=9, power=7, endurance=2)
    tune(image, RADITZ_TYPE, like=CYBORGS, level=7, hp=260, experience=150, strength=13,
         power=9, endurance=5)
    Plan(image, RADITZ_TYPE).fire(shots=1, charge=45, pause=20)


def fill_island(image, text):
    island = Place(image, text, ISLAND)
    island.people = []
    island.scene([
        *FIRST_STEPS,
        raise_flag(PROLOGUE)], both(unset(PROLOGUE), unset(RADITZ_LANDED)))  # Older saves lack it.
    place_friends(island)
    take_gohan(island)
    offer_truce(island)
    island.save()


# When people on the island say something: before Raditz comes, after that and once it is all over.
BEFORE, AFTER = unset(GOHAN_TAKEN), both(flag(GOHAN_TAKEN), unset(HOME_AGAIN))
AT_LAST = flag(HOME_AGAIN)


def place_friends(island):
    # Whoever Goku greets last is interrupted.
    landing = When(
        both(flag(MET_BULMA), flag(MET_KRILLIN), flag(MET_GOHAN), unset(RADITZ_LANDED)),
        say(KRILLIN, 'Whoa... Goku, do you feel that? Something huge is coming!'),
        say(GOKU, "It's heading right for us. Everybody, stay back!"),
        raise_flag(RADITZ_LANDED) + travel(ISLAND, *BEACH))
    island.person(KRILLIN, (448, 368), wander=(416, 344, 480, 408), steps=[
        When(BEFORE,
             say(KRILLIN, "Hey, Goku! Married life hasn't slowed you down, has it?"),
             say(GOKU, 'Nope! Chi-Chi still chases me with a frying pan.'),
             say(KRILLIN, SAVING),
             raise_flag(MET_KRILLIN), landing),
        When(AFTER,
             say(KRILLIN, 'He knocked me flat with his tail. Get Gohan back, Goku.')),
        When(AT_LAST,
             say(KRILLIN, "Blown up and wished back. I'm never leaving this island again!"))])
    island.person(ROSHI, (328, 408), wander=(224, 392, 376, 480), steps=[
        *MAGAZINE_TALK,
        When(BEFORE,
             say(ROSHI, 'You named the boy after your grandpa. He would be proud.')),
        When(AFTER,
             say(ROSHI, "Even all of us together couldn't match him. Use your head.")),
        When(AT_LAST,
             say(ROSHI, 'A Super Saiyan! And to think I taught you how to carry milk.'))])
    island.person(BULMA, (344, 368), wander=(312, 344, 368, 392), steps=[
        When(BEFORE,
             say(BULMA, "Goku! It's been five years! And who's the little guy?"),
             say(GOKU, 'This is my son, Gohan.'),
             say(BULMA, 'Your SON? You sure know how to keep a secret.'),
             raise_flag(MET_BULMA), landing),
        When(AFTER,
             say(BULMA, "That thing on his face was reading everyone's strength. "
                        'Be careful, Goku.')),
        When(AT_LAST,
             say(BULMA, 'The Namekians are staying at my house. All of them. Dad is thrilled.'))])
    island.person(GOHAN, (392, 416), when=until(GOHAN_TAKEN), wander=(368, 392, 424, 440), steps=[
        say(GOHAN, "Daddy, there's a turtle! He talked to me!"),
        say(GOKU, 'Ha ha! Stay close to the house, okay?'),
        raise_flag(MET_GOHAN), landing])
    island.person(TURTLE, TURTLE_AT, wander=TURTLES_BEACH, steps=[
        When(BEFORE,
             say(TURTLE, 'Hello, Goku! Your boy asked how old I am. A thousand years, give or '
                         'take!')),
        When(AFTER,
             say(TURTLE, "I hid in my shell when that man came. I'm so sorry, Goku.")),
        When(AT_LAST,
             say(TURTLE, "Welcome back, Goku! The master cried when he heard that you're alive. "
                         "Don't tell him I said so."))])


def take_gohan(island):
    """Raditz lands, says who he is and leaves with Gohan."""
    landed = both(flag(RADITZ_LANDED), unset(GOHAN_TAKEN))
    island.person(RADITZ, (396, 456), when=landed)
    island.scene([
        play_music(DANGER) + face(PLAYER, DOWN) + wait(30) + walk(RADITZ, 396, 420, 60)
        + face(RADITZ, UP),
        say(RADITZ, "There you are, Kakarot. You've grown to look just like our father."),
        say(GOKU, 'Kaka-what? Who are you?'),
        say(RADITZ, 'I am Raditz, your big brother. We are Saiyans, the strongest fighters in '
                    'the universe.'),
        say(RADITZ, 'You were sent to this planet to wipe it clean. Why are these people still '
                    'alive?'),
        say(GOKU, "I'd never do that! My name is Goku, and this is my home!"),
        say(RADITZ, "Then I'll take your son until you see sense."),
        walk(RADITZ, 396, 396, 200) + play_sound(HEAVY_BLOW) + lie_down() + wait(40),
        say(GOKU, "Ugh... I can't... breathe..."),
        walk(RADITZ, 392, 412, 200),
        say(GOHAN, 'DADDY!'),
        say(RADITZ, "Bring me one hundred dead Earthlings by tomorrow, or you'll never see him "
                    'again.'),
        raise_flag(GOHAN_TAKEN) + travel(ISLAND, *BEACH)], landed)


def offer_truce(island):
    """Piccolo wants to fight Raditz too. He waits until Goku is ready to go."""
    island.person(PICCOLO, (396, 440), when=once(GOHAN_TAKEN), steps=[
        When(AT_LAST, say(PICCOLO, 'Enjoy the quiet, Goku. It never lasts.')),
        When(AFTER,
             say(PICCOLO, 'He flew off to the east. I can still feel his power.'),
             say(PICCOLO, "Are you ready to go?\n- Let's go!\n- Not yet."),
             When(first_choice(),
                  say(GOKU, "Flying Nimbus! I'll stop at home first. Chi-Chi has to know."),
                  say(PICCOLO, "Make it quick. I'll wait where he landed, past the woods."),
                  travel(HOME, 248, 424)))])
    island.scene([
        walk(PICCOLO, 396, 424) + face(PLAYER, DOWN) + face(PICCOLO, UP),
        say(PICCOLO, "You can't beat him alone, Goku. Neither can I."),
        say(GOKU, 'Piccolo! What are you doing here?'),
        say(PICCOLO, "That man is stronger than both of us. If he stays, I can't rule this "
                     'world.'),
        say(PICCOLO, 'We fight him together. After that, you and I are enemies again.'),
        say(GOKU, 'Deal. I just want my son back.'),
        raise_flag(TRUCE),
        say(KRILLIN, "Goku and Piccolo on the same side... Here, take my last Senzu Bean. You'll "
                     'need it.')],
        both(flag(GOHAN_TAKEN), unset(TRUCE)))


def fill_home(image, text):
    for key in HOUSE:
        open_place(image, text, key).save()
    name_place(image, GOHANS_ROOM, "Gohan's Room")  # His brother isn't born yet.
    name_place(image, BEDROOM, "Chi-Chi's Room")
    home = open_place(image, text, HOME)
    home.person(CHICHI, (288, 256), [
        When(unset(LEFT_HOME),
             say(CHICHI, "Goku, you're back! Where is Gohan? He has reading to do."),
             say(GOKU, "Chi-Chi... A man called Raditz took him. He says he's my brother."),
             say(CHICHI, 'He WHAT?! Then why are you standing here? Go and get my baby!'),
             say(GOKU, 'I will. I promise.'),
             raise_flag(LEFT_HOME)),
        When(flag(HOME_AGAIN),
             say(CHICHI, 'There is always food for you here! And no training before Gohan has done '
                         'his homework!')),
        When(unset(HOME_AGAIN),
             say(CHICHI, 'Eat something first! Then cross the bridge to the south and follow the '
                         'path through the woods. Watch out for bandits!')),
        When(both(flag(CAUGHT_FISH), unset(ATE_FISH)),
             say(GOKU, 'How about this? I caught it in the lake!'),
             say(CHICHI, "It's bigger than the stove! Sit down, then. Nobody saves the world on "
                         'an empty stomach.'),
             Say(0, 'Goku ate the whole fish.'), raise_flag(ATE_FISH), *reward(2)),
        heal()])
    home.save()


# Bandits of the original that stood where their blows threw Goku out of the clearing. When he came
# back, everybody he had beaten was there again.
MOVED_BANDITS = {
    WOODS[0]: {(384, 192): (272, 176), (384, 216): (296, 208)},
    WOODS[3]: {(80, 80): (112, 56), (80, 112): (96, 72), (128, 96): (128, 56)}}


def move_bandits(image, text):
    for key, moves in MOVED_BANDITS.items():
        clearing = Place(image, text, key)
        for old, new in moves.items():
            clearing.move_enemy(old, new)


def join_woods(image, text):
    """Keep every path through the woods on the way to the crash site."""
    Place(image, text, WOODS[2]).reroute(CAVE, VILLAGE, ENTRANCE)
    add_village(image, text, WOODS[2], (264, 40))
    last = Place(image, text, WOODS[-1])
    for leaving in (CITY, DEEP_WOODS):
        last.reroute(leaving, RADITZ_CRATER, (88, 336))


def fill_crater(image, text):
    crater = open_place(image, text, RADITZ_CRATER)

    arriving = unset(FOUND_RADITZ)
    crater.person(RADITZ, FACE_OFF[1], when=until(FOUND_RADITZ))
    crater.person(PICCOLO, (104, 304), when=until(RADITZ_BEATEN), steps=[
        say(PICCOLO, 'Keep him busy! My new attack takes time to charge.')])
    crater.scene([
        face(PICCOLO, DOWN),
        say(PICCOLO, "Took you long enough. He's down in the crater."),
        say(GOKU, "Gohan's power... He's here! Now is a good time for Krillin's Senzu Bean."),
        heal(),
        walk(PICCOLO, 144, 248) + walk(PLAYER, *FACE_OFF[0]) + face(PLAYER, RIGHT)
        + face(PICCOLO, RIGHT) + face(RADITZ, LEFT),
        say(RADITZ, "Kakarot. I don't see one hundred bodies."),
        say(GOKU, 'Give me back my son!'),
        say(RADITZ, 'Then join me, brother! Together we could rule the universe!'),
        say(RADITZ, 'You are a Saiyan. You were born to fight and to conquer!'),
        say(GOKU, "Maybe I was born one. But that's not who I am. Let Gohan go!"),
        say(RADITZ, "What a shame. Two weaklings instead of one, then. This won't take long."),
        raise_flag(FOUND_RADITZ) + travel(RADITZ_CRATER, *FACE_OFF[0])], arriving)
    crater.enemy(RADITZ_TYPE, RADITZ, FACE_OFF[1], both(flag(FOUND_RADITZ), unset(RADITZ_BEATEN)),
                 defeated=raise_flag(RADITZ_BEATEN) + wait(60) + travel(RADITZ_CRATER, 192, 352))

    # The last blow is on open ground, away from the rocks.
    ending = both(flag(RADITZ_BEATEN), unset(RADITZ_DEAD))
    crater.person(RADITZ, (232, 352), when=ending)
    crater.person(PICCOLO, (128, 352), when=both(flag(RADITZ_BEATEN), unset(MET_YEMMA)))
    crater.person(BEAM, (40, 356), when=ending)  # Waits out of view.
    crater.scene([
        face(PLAYER, RIGHT) + face(PICCOLO, RIGHT) + face(RADITZ, LEFT),
        say(RADITZ, 'Impossible... Beaten by a low-class warrior?'),
        walk(PLAYER, 232, 324, 200) + walk(PLAYER, 256, 352, 200) + face(PLAYER, LEFT),
        say(GOKU, "I've got his tail! Piccolo, now!"),
        say(RADITZ, 'Let go, Kakarot! It will hit you too!'),
        say(GOKU, 'I know. Do it, Piccolo!'),
        say(PICCOLO, 'Special Beam Cannon!'),
        blast(walk(BEAM, 480, 356, 600) + lie_down() + wait(50)),
        raise_flag(RADITZ_DEAD) + travel(RADITZ_CRATER, 256, 352)], ending)

    over = both(flag(RADITZ_DEAD), unset(MET_YEMMA))
    crater.person(FALLEN_RADITZ, (216, 352), when=over)
    crater.person(GOHAN, (288, 344), when=over)
    crater.scene([
        lie_down() + face(PICCOLO, RIGHT) + face(GOHAN, LEFT) + wait(60),
        say(PICCOLO, "It's done. He held on to the end, the fool."),
        say(RADITZ, 'You are the fools... Two Saiyans, far stronger than me... will be here in a '
                    'year...'),
        say(GOHAN, 'Daddy...? Daddy, wake up!'),
        say(GOKU, 'Gohan... be good... for your mom...'),
        say(PICCOLO, 'A year. Then the boy trains with me. He has more power than he knows.'),
        stand_up() + heal() + wear(DEAD_GOKU) + travel(OFFICE, 232, 416)], over)
    crater.save()
    # Below this the rim of the crater, drawn in front, hides whoever stands there.
    # The rocks, which anyone could walk into, hid fighters too.
    wall_off(image, crater, lambda x, y: y >= CRATER_RIM or (
        x in ROCKS[0] and y in ROCKS[1]))


def fill_other_world(image, text):
    for key in SNAKE_WAY, SNAKES_HEAD, BACK_ROOM, OUTSIDE_OFFICE:
        open_place(image, text, key).save()
    office = Place(image, text, OFFICE)
    furniture = office.people[:4]  # King Yemma, two assistants and the doorman.
    office.clear()
    # The two in front of the desk open the same menu as a save pad.
    office.people = [office.always(at, SAVE_MENU if n < 2 else None)
                     for n, at in enumerate(furniture)]
    office.scene([
        face(PLAYER, UP) + wait(30),
        say(YEMMA, 'NEXT! Goku of Earth. Hmm, you saved a lot of people.'),
        say(GOKU, 'Huh? So this is the Other World?'),
        face(PLAYER, RIGHT) + wait(20),
        say(KAMI, 'It is. You gave your life to stop him, Goku. Gohan is safe.'),
        say(GOKU, "Kami! He's my boy. I'd do it again."),
        say(KAMI, 'You will have to. The two Saiyans on their way to Earth want the Dragon Balls, '
                  'to live forever.'),
        say(KAMI, 'Your friends will gather them first, and wish you back. Until then, train '
                  'with King Kai. He can make you strong enough.'),
        say(GOKU, "Someone even stronger to train with? I'm on my way!"),
        face(PLAYER, UP),
        say(YEMMA, 'Hold on! Your brother came through an hour ago, and he broke two of my chairs. '
                   "You won't make trouble too, will you?"),
        goku('Me? No, sir! I only ever break things by accident.'),
        say(YEMMA, 'Good. You can keep your body, because Kami asked so nicely.'),
        say(YEMMA, 'King Kai lives at the end of Snake Way. In a hundred million years, nobody '
                   'but me has made it that far. Good luck!'),
        say(YEMMA, 'Talk to my assistants before you go. They can save your place in the book.'),
        vanish(KAMI) + raise_flag(MET_YEMMA)], unset(MET_YEMMA))
    office.person(KAMI, (264, 416), when=until(MET_YEMMA))
    office.desk([say(YEMMA, 'Snake Way is out front. Try not to fall off.'),
                 say(YEMMA, 'And now hush. Three thousand spirits to go before lunch, and somebody '
                            'spilled tea on the letter G.')],
                (161, 353, 304, 368))
    office.save()


def add_story(image, text):
    set_enemies(image)
    fill_island(image, text)
    add_magazines(image, text)
    fill_home(image, text)
    join_woods(image, text)
    move_bandits(image, text)
    add_friends(image, text, WOODS)
    teach_fighting(image, text, WOODS[0])
    explain_points(image, text)
    fill_crater(image, text)
    fill_other_world(image, text)
