"""The trip to Namek: Dr. Brief's ship, the ruined village and the temple.

docs/NAMEK.md has the plan. Namek's maps are the original's, in the place of maps this story does
not use.
"""
from cast import (ARTIFACTS, BLUE_SOLDIER, BRIEF, ELDER, HORNED_SOLDIER, KING_KAI,
                  NAMEKIAN, OLD_NAMEKIAN, SOLDIER, YOUNG_NAMEKIAN)
from log1 import read_exits, read_map
from maps import door, replace_map
from music import NAMEK, PYRAMID
from otherworld import goku, name_place
from places import ALWAYS, once, open_place, tune, until
from script import (DOWN, HEAVY_BLOW, LEFT, PLAYER, RIGHT, UP, When, both, face, first_choice,
                    flag, heal, play_sound, raise_flag, reload, say, travel, unset, wait)
from sidequests import HOME_AGAIN

LAB, SHIP = (4, 31), (4, 25)  # The ship is the gravity chamber's room.
COMPUTER = 104, 108, 144, 128  # Where to stand in the lab to use it.
ARRIVAL = 262, 100  # Beside Dr. Brief.
# Maps inside a monster give way to Namek. Only ones without moving parts are used.
LANDING, OLD_HOUSE, ROOFLESS, BROKEN, TEMPLE_GATE, TEMPLE = (
    (21, n) for n in (2, 3, 5, 7, 8, 9))
VALLEY = 21, 10  # Where the Ginyu Squad waits, in tools/ginyu.py.
ORIGINALS = {LANDING: 24, OLD_HOUSE: 25, ROOFLESS: 26, BROKEN: 27, TEMPLE_GATE: 28,
             TEMPLE: 29, VALLEY: 30}
SEALED_DOORS = [(311, 264), (76, 464), (740, 560)]  # The ground below them.
LANDING_PAD, GATE_PAD = (396, 588), (560, 520)
# Story flags. The Saiyan chapter ends at 228.
MET_BRIEF, HEARD_KAI, LANDED, MET_ELDER, SAW_TEMPLE = range(400, 405)
FOUND, PLACED, TEMPLE_DONE = range(405, 408), range(408, 411), 419
LOOTERS_BEATEN = 230  # One flag for each soldier in the temple, because its pads reload the map.

# Enemy types that nothing before this chapter uses.
SOLDIERS = {SOLDIER: 92, HORNED_SOLDIER: 93, BLUE_SOLDIER: 94}
CYBORGS = 17  # The original enemy they fight like.
# Where the original places them.
LANDING_SOLDIERS = [(SOLDIER, (96, 120)), (HORNED_SOLDIER, (432, 176)), (SOLDIER, (568, 344)),
                    (BLUE_SOLDIER, (752, 64)), (HORNED_SOLDIER, (896, 584))]
GATE_SOLDIERS = [(SOLDIER, (360, 560)), (BLUE_SOLDIER, (608, 552)), (SOLDIER, (688, 472)),
                 (HORNED_SOLDIER, (760, 568)), (BLUE_SOLDIER, (208, 512)),
                 (HORNED_SOLDIER, (56, 480)), (SOLDIER, (184, 160)), (BLUE_SOLDIER, (672, 216))]

# The temple's looters, and which of them carry the artifacts.
LOOTERS = [(SOLDIER, (288, 432)), (BLUE_SOLDIER, (264, 112)), (BLUE_SOLDIER, (624, 504)),
           (HORNED_SOLDIER, (1600, 376)), (HORNED_SOLDIER, (1824, 80)),
           (HORNED_SOLDIER, (1792, 712)), (SOLDIER, (1392, 736)), (BLUE_SOLDIER, (1144, 856)),
           (HORNED_SOLDIER, (1096, 568)), (SOLDIER, (872, 600)), (BLUE_SOLDIER, (752, 904)),
           (SOLDIER, (848, 984)), (HORNED_SOLDIER, (416, 704)), (HORNED_SOLDIER, (272, 1072)),
           (SOLDIER, (1040, 1160)), (BLUE_SOLDIER, (1280, 1280)), (SOLDIER, (1512, 1224)),
           (SOLDIER, (1856, 1584)), (SOLDIER, (240, 1504)), (SOLDIER, (72, 1688)),
           (BLUE_SOLDIER, (376, 1488))]
CARRIERS = 12, 13, 4
# Each artifact's name, its place around the throne and where Goku stands to put it there.
PEDESTALS = [('red', (1336, 1856), (1320, 1840, 1368, 1896)),
             ('green', (1472, 1856), (1456, 1840, 1504, 1896)),
             ('blue', (1400, 1624), (1384, 1600, 1432, 1656))]
# Which warp pads lead from the entrance to each artifact, and then to the throne.
WAYS = ['Go west from here and step on the green plate. Then find a red one.',
        'Go west from here and step on the blue plate.',
        'Step on the orange plate in the far west. Then find a white one.']
WAY_TO_THRONE = ('Step on the orange plate in the far west. Then find a yellow one, a white one '
                 'and another white one.')
# What the wall tablets say, by the middle of each one's foot.
TABLETS = {(160, 400): 'Share what you have, and your brothers will honor you.',
           (480, 112): 'He who hides from his village has no village.',
           (288, 1456): 'Accept what must come, and nothing can hold you.',
           (96, 1616): 'Bow to the enemy, and your name is lost.',
           (928, 720): 'Respect the young. They will plant the trees.',
           (800, 656): 'A child you scorn today is an enemy tomorrow.',
           (1504, 1040): 'Wisdom outlasts strength.',
           (1408, 1392): 'Strength without sight will darken Namek.'}
KEEPER_SPOT = 888, 1816
TEMPLE_START, TEMPLE_HALL = (840, 1880), (1280, 728)  # The hall leads out to the north.


def leave_earth(image, text):
    lab = open_place(image, text, LAB)
    lab.close_exits()
    lab.database(COMPUTER)
    # Beside the stairs that lead to his computer.
    lab.person(BRIEF, (200, 104), when=until(HOME_AGAIN), steps=[
        When(flag(MET_BRIEF),
             say(BRIEF, 'My computer over there lists everyone you scanned.'),
             say(BRIEF, 'The ship is ready when you are.\n- Take off!\n- Not yet.'),
             When(first_choice(), travel(SHIP, 152, 200)))])
    lab.scene([
        face(PLAYER, LEFT), face(BRIEF, RIGHT),
        say(BRIEF, 'Goku! Out of the hospital already? You looked like a mummy last week!'),
        goku("Korin sent me Senzu Beans. I'm all better! Did the others leave yet?"),
        say(BRIEF, 'Days ago. The Dragon Balls of Namek are the only hope for your friends now.'),
        goku("Then I have to catch up. Is that my ship?"),
        say(BRIEF, 'It is! Built for one, with a very good coffee machine. Talk to me when you '
                   'want to go.'),
        heal(), raise_flag(MET_BRIEF)], unset(MET_BRIEF))
    lab.save()

    ship = open_place(image, text, SHIP)
    ship.close_exits()
    ship.scene([
        wait(60), say(KING_KAI, 'Goku! Hello? Is this thing on?'),
        goku('King Kai? Loud and clear!'),
        say(KING_KAI, 'I have a full house! Piccolo, Tien, Yamcha and Chiaotzu walked the whole '
                      "road, and I'm training all four. They even laugh at my jokes!"),
        goku('Ha ha! Tell them to train hard!'),
        say(KING_KAI, 'Listen. If your friends can wish Piccolo back on Namek, the Dragon Balls '
                      'on Earth come back with him.'),
        say(KING_KAI, 'But somebody terrible is looking for them too. His name is Frieza. '
                      'Do NOT fight him, Goku!'),
        goku('Somebody that strong? I hope I get there in time.'),
        raise_flag(HEARD_KAI), wait(60), travel(LANDING, 352, 592)], unset(HEARD_KAI))
    ship.save()


def open_original(image, text, alge, key, exits, pads=(), walls=None, song=NAMEK):
    """Put one of the original's maps in place. `walls` is one more place whose walls count here,
    and `song` the one it plays."""
    place = open_place(image, text, key)
    place.regions = []  # Its save pads are not on the new map.
    place.play(song)
    source = read_map(alge, ORIGINALS[key])
    if walls:
        other = read_map(alge, ORIGINALS[walls]).walk
        source = source._replace(walk=[here and there for here, there in zip(source.walk, other)])
    replace_map(image, place, source, exits, pads)
    return place


def open_house(image, text, alge, key, outside):
    return open_original(image, text, alge, key, [
        door((80, 140, 160, 160), DOWN, LANDING, outside)])


def add_soldiers(place, soldiers, when=ALWAYS):
    for who, spot in soldiers:
        place.enemy(SOLDIERS[who], who, spot, when)


def fill_landing(image, text, alge):
    inside = 112, 138
    landing = open_original(image, text, alge, LANDING, [
        door((48, 0, 128, 32), UP, TEMPLE_GATE, (472, 572)),
        door((344, 408, 368, 440), UP, OLD_HOUSE, inside),
        door((176, 232, 200, 264), UP, ROOFLESS, inside),
        door((728, 296, 752, 328), UP, BROKEN, inside)], pads=[LANDING_PAD])
    landing.scene([
        wait(30), goku('So this is Namek! The grass is blue!'),
        goku("Those houses, though... Something awful happened here."),
        raise_flag(LANDED)], until(LANDED))
    landing.person(OLD_NAMEKIAN, (376, 448), [
        When(unset(TEMPLE_DONE),
             say(OLD_NAMEKIAN, 'They burned our village, and now they are looting the temple in '
                               'the north! Please, talk to our elder. He is in the house behind '
                               'me.'),
             say(OLD_NAMEKIAN, 'The path to the temple starts in the north-west.')),
        When(flag(TEMPLE_DONE),
             say(OLD_NAMEKIAN, 'You saved our temple. Now somebody has to stop Frieza! The north '
                               'hall of the temple leads to the valley where his best men '
                               'wait.'))])
    landing.person(NAMEKIAN, (224, 272), [
        say(NAMEKIAN, "Men in white armor did this. They all answer to Frieza.")])
    for x, y in SEALED_DOORS:
        landing.desk([goku('The door melted into the wall. What did they do to this place?')],
                     (x - 24, y - 4, x + 24, y + 24))
    add_soldiers(landing, LANDING_SOLDIERS)
    landing.save()


def fill_houses(image, text, alge):
    old = open_house(image, text, alge, OLD_HOUSE, (356, 458))
    old.person(ELDER, (160, 116), when=until(TEMPLE_DONE), steps=[
        When(unset(MET_ELDER),
             say(ELDER, 'You do not look like one of Frieza\'s men. Who are you?'),
             goku("I'm Goku, from Earth. I came for the Dragon Balls, to bring my friends back."),
             say(ELDER, 'Frieza wants them to live forever. He took ours, and left us this.'),
             say(ELDER, 'I am too weak to save our treasures. His soldiers are stealing the three '
                        'artifacts of the temple in the north. Each one belongs on its '
                        'pedestal.'),
             say(ELDER, 'Only then are they safe. I have no right to ask a stranger. But will '
                        'you do this for us?'),
             goku('Leave it to me. You get some rest.'),
             raise_flag(MET_ELDER)),
        When(flag(MET_ELDER),
             say(ELDER, 'The temple lies north of here, and the pedestals are in its heart. '
                        'Bring the artifacts home... and I will sleep in peace...'))])
    old.person(YOUNG_NAMEKIAN, (160, 116), when=once(TEMPLE_DONE), steps=[
        say(YOUNG_NAMEKIAN, 'The elder felt the artifacts come home. He smiled, and went to '
                            'sleep. He will not wake up.'),
        goku("Sleep well. I'll stop them, all of them.")])
    old.save()

    roofless = open_house(image, text, alge, ROOFLESS, (188, 284))
    roofless.person(YOUNG_NAMEKIAN, (160, 116), [
        say(YOUNG_NAMEKIAN, 'They took our Dragon Ball and left. Only my brother and I are here '
                            'now...'),
        goku("I'll stop them. I promise.")])
    roofless.save()

    broken = open_house(image, text, alge, BROKEN, (740, 348))
    broken.person(YOUNG_NAMEKIAN, (72, 124), [
        say(YOUNG_NAMEKIAN, "D-don't come closer!"),
        goku("It's all right. I'm one of the good guys.")])
    broken.desk([goku("Who does this to somebody's home?")], (128, 100, 216, 144))
    broken.save()


def fill_gate(image, text, alge):
    gate = open_original(image, text, alge, TEMPLE_GATE, [
        door((432, 594, 536, 632), DOWN, LANDING, (88, 48)),
        door((456, 408, 496, 440), UP, TEMPLE, TEMPLE_START)], pads=[GATE_PAD], song=PYRAMID)
    gate.scene([
        goku("That's the temple. It must be older than Kami!"), raise_flag(SAW_TEMPLE)],
        until(SAW_TEMPLE))
    # A fighter's sprite keeps Goku too far away to be talked to, but not the ground before it.
    gate.person(SOLDIER, (428, 480), when=until(TEMPLE_DONE))
    gate.desk([
        say(SOLDIER, 'Well, well, a Saiyan who lost his tail. How careless.'),
        goku("You're not going to fight me?"),
        say(SOLDIER, 'On my break? No, thanks. The Ginyu Squad will finish you, and they have a '
                     'pose for it, too.')],
        (404, 488, 452, 520), until(TEMPLE_DONE))
    add_soldiers(gate, GATE_SOLDIERS)
    gate.save()


def fill_temple(image, text, alge):
    # Regions appear only while they are needed, to stay within places.LOADED_LIMIT.
    temple = open_original(image, text, alge, TEMPLE, [
        door((776, 1904, 920, 1920), DOWN, TEMPLE_GATE, (476, 470)),
        door((1305, 0, 1479, 31), UP, VALLEY, (664, 584))], song=PYRAMID)
    for area, place, spot in read_exits(alge, ORIGINALS[TEMPLE]):
        if place == ORIGINALS[TEMPLE]:
            temple.warp(area, TEMPLE, spot)
    for n, (who, spot) in enumerate(LOOTERS):
        beaten = LOOTERS_BEATEN + n
        temple.enemy(SOLDIERS[who], who, spot, until(beaten), defeated=raise_flag(beaten) + (
            wait(60) + reload(TEMPLE) if n in CARRIERS else b''))
    temple.person(NAMEKIAN, KEEPER_SPOT, when=until(TEMPLE_DONE), steps=[
        When(both(*map(unset, FOUND)),
             say(NAMEKIAN, 'I keep this temple. Three of these thieves have our artifacts, and '
                           'only the warp plates lead to them.')),
        *(When(both(unset(found), *map(flag, FOUND[:n])) if n else unset(found),
               say(NAMEKIAN, f'One of them has the {color} artifact. {way}'))
          for n, (found, (color, _, _), way) in enumerate(zip(FOUND, PEDESTALS, WAYS))),
        When(both(*map(flag, FOUND)),
             say(NAMEKIAN, f'You have all three! Their pedestals are around the throne. '
                           f'{WAY_TO_THRONE}'))])
    for (x, y), words in TABLETS.items():
        temple.desk([goku(f'It says: "{words}"')], (x - 24, y, x + 24, y + 32))
    for n, (color, spot, area) in enumerate(PEDESTALS):
        carrier = LOOTERS_BEATEN + CARRIERS[n]
        temple.scene([
            goku(f'That soldier had the {color} artifact! It belongs on its pedestal.'),
            raise_flag(FOUND[n])], both(flag(carrier), unset(FOUND[n])))
        temple.person(ARTIFACTS[n], spot, when=once(PLACED[n]))
        temple.desk([goku(f'An empty pedestal, with a {color} mark on it.')], area, until(carrier))
        temple.desk([
            goku(f'The {color} artifact goes here!'),
            raise_flag(PLACED[n]) + play_sound(HEAVY_BLOW) + reload(TEMPLE)],
            area, both(flag(FOUND[n]), unset(PLACED[n])))
    placed = both(*map(flag, PLACED))
    temple.scene([
        wait(40), goku('That was the last one. Huh? The floor is shaking!'),
        play_sound(HEAVY_BLOW) + wait(40),
        goku("A door is opening in the north! And that power out there... It's Gohan!"),
        raise_flag(TEMPLE_DONE) + travel(TEMPLE, *TEMPLE_HALL)],
        both(placed, unset(TEMPLE_DONE)))
    temple.desk([
        goku('The statue is warm. It can take me to the north hall again.\n- Touch it.\n'
             '- Leave it.'),
        When(first_choice(), travel(TEMPLE, *TEMPLE_HALL))],
        (1376, 1800, 1448, 1900), once(TEMPLE_DONE))
    temple.save()


def add_namek(image, text, alge):
    name_place(image, LANDING, 'Namek')
    tune(image, SOLDIERS[SOLDIER], like=CYBORGS, level=8, hp=55, experience=110, strength=12,
         power=5, endurance=8)
    tune(image, SOLDIERS[HORNED_SOLDIER], like=CYBORGS, level=9, hp=75, experience=150,
         strength=13, power=5, endurance=9)
    tune(image, SOLDIERS[BLUE_SOLDIER], like=CYBORGS, level=9, hp=60, experience=140,
         strength=12, power=6, endurance=8)
    leave_earth(image, text)
    fill_landing(image, text, alge)
    fill_houses(image, text, alge)
    fill_gate(image, text, alge)
    fill_temple(image, text, alge)
