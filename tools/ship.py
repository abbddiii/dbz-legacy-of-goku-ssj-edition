"""Namek's islands and Frieza's ship, between the Ginyu Squad and Frieza.

docs/NAMEK.md has the plan. All maps are the original's.
"""
from cast import (ARMORED_GOHAN, ARMORED_KRILLIN, BLUE_SOLDIER, HORNED_SOLDIER, KING_KAI,
                  NAMEK_VEGETA, SOLDIER)
from maps import door
from namek import ORIGINALS, add_soldiers, open_original
from otherworld import goku, name_place
from places import until
from script import (DOWN, LEFT, PLAYER, RIGHT, UP, When, blast, both, face, first_choice, flag,
                    heal, raise_flag, say, travel, unset, wait, walk)
from sidequests import reward

ISLANDS, CRATER = (21, 12), (21, 13)  # The ship stands in the crater.
OUTPOST, BARRACKS, EMPTY_HOUSE = (21, 19), (21, 21), (20, 8)
CORRIDOR, CHAMBER, THRONE, ARMORY = ((21, n) for n in (15, 16, 17, 18))
SPACESHIP = (8, 18)  # Inside Babidi's ship, whose song plays in Frieza's.
ORIGINALS.update({ISLANDS: 31, BARRACKS: 32, OUTPOST: 33, CRATER: 34, EMPTY_HOUSE: 35,
                  CORRIDOR: 36, CHAMBER: 37, THRONE: 38, ARMORY: 39})
# Story flags. The Ginyu Squad ends at 260.
SAW_ISLANDS, SAW_SHIP, REGROUPED, TOOK_ARMOR, RESTED, SHIP_DONE = 430, 431, 432, 433, 434, 444

ISLANDS_START = 56, 584
ISLANDS_PAD, CRATER_PAD = (850, 305), (190, 262)
ISLAND_SOLDIERS = [(BLUE_SOLDIER, (160, 600)), (SOLDIER, (304, 264)), (BLUE_SOLDIER, (216, 176)),
                   (SOLDIER, (472, 232)), (HORNED_SOLDIER, (704, 152)),
                   (BLUE_SOLDIER, (872, 192))]
# Four of the original's ten, because they all come running at once.
CRATER_SOLDIERS = [(HORNED_SOLDIER, (416, 344)), (BLUE_SOLDIER, (568, 400)), (SOLDIER, (288, 112)),
                   (SOLDIER, (264, 392))]
# Shores Goku flies from, and where he lands. He flies back only if asked, because soldiers fight
# beside those shores.
CROSSINGS = [((336, 480, 400, 500), (320, 264)), ((576, 160, 600, 256), (728, 172))]
WAYS_BACK = [((248, 290, 376, 312), (368, 524)), ((656, 196, 690, 250), (552, 208))]


def fly(place, shore, spot):
    """Carry Goku over the water as soon as he reaches a shore."""
    place.scene([walk(PLAYER, *spot, 100)], until(SHIP_DONE), area=shore)


def fill_islands(image, text, alge):
    inside = 176, 136
    islands = open_original(image, text, alge, ISLANDS, [
        door((840, 208, 864, 248), UP, BARRACKS, inside),
        door((344, 208, 368, 256), UP, OUTPOST, inside),
        door((152, 488, 176, 528), UP, EMPTY_HOUSE, inside),
        door((928, 224, 960, 288), RIGHT, CRATER, (48, 272))], pads=[ISLANDS_PAD])
    islands.scene([
        wait(30), goku('Islands, everywhere. I can fly to the next one from the shore.'),
        goku("Frieza's ship has to be over the cliffs, to the east."), raise_flag(SAW_ISLANDS)],
        until(SAW_ISLANDS))
    for shore, spot in CROSSINGS:
        fly(islands, shore, spot)
    for shore, spot in WAYS_BACK:
        islands.desk([
            goku('Should I fly back over the water?\n- Yes.\n- No.'),
            When(first_choice(), walk(PLAYER, *spot, 100))], shore)
    add_soldiers(islands, ISLAND_SOLDIERS)
    islands.save()
    for key, outside, soldiers, line in (
            (EMPTY_HOUSE, (136, 552), [], 'Nobody is home. I hope they got away.'),
            (OUTPOST, (328, 272), [(SOLDIER, (104, 112))],
             "This must be an outpost for Frieza's forces."),
            (BARRACKS, (832, 272), [(HORNED_SOLDIER, (64, 112))],
             'They threw the family out and made themselves at home.')):
        house = open_original(image, text, alge, key, [
            door((144, 144, 216, 160), DOWN, ISLANDS, outside)])
        house.desk([goku(line)], (24, 80, 220, 144))
        add_soldiers(house, soldiers)
        house.save()


def fill_crater(image, text, alge):
    crater = open_original(image, text, alge, CRATER, [
        door((0, 232, 32, 304), LEFT, ISLANDS, (904, 250))], pads=[CRATER_PAD])
    crater.scene([
        goku("That's Frieza's ship! And I can feel Gohan and Krillin inside."),
        goku('There is a hatch on top. I can fly in from the front.'), raise_flag(SAW_SHIP)],
        until(SAW_SHIP))
    crater.scene([walk(PLAYER, 424, 200, 100) + travel(CORRIDOR, 80, 88)], until(SHIP_DONE),
                 area=(392, 304, 456, 330))
    # They are gone once Goku goes to meet Frieza, or they would push him off his way.
    add_soldiers(crater, CRATER_SOLDIERS, until(SHIP_DONE))
    crater.save()


def fill_corridor(image, text, alge):
    corridor = open_original(image, text, alge, CORRIDOR, [
        door((224, 16, 256, 56), UP, THRONE, (112, 136)),
        door((0, 48, 16, 152), LEFT, ARMORY, (112, 136)),
        door((464, 48, 480, 152), RIGHT, CHAMBER, (112, 136))], music=SPACESHIP)
    corridor.person(ARMORED_GOHAN, (192, 80), [
        When(unset(SHIP_DONE), say(ARMORED_GOHAN, 'Hey, do you like my new armor?')),
        When(flag(SHIP_DONE), say(ARMORED_GOHAN, "We'll be right behind you, Dad. Be careful."))])
    corridor.person(ARMORED_KRILLIN, (264, 96), [
        When(unset(SHIP_DONE),
             say(ARMORED_KRILLIN, 'We got new gear in the armory, at the west end.')),
        When(flag(SHIP_DONE),
             say(ARMORED_KRILLIN, 'The throne room is through the door in the north. Go get him, '
                                  'Goku!'))])
    corridor.person(NAMEK_VEGETA, (248, 120), when=until(RESTED), steps=[
        say(NAMEK_VEGETA, 'The rejuvenation chamber, Kakarot. At the east end. Move!')])
    corridor.scene([
        face(PLAYER, RIGHT) + face(ARMORED_GOHAN, LEFT),
        say(ARMORED_GOHAN, 'Dad! You made it!'),
        goku('Gohan, Krillin! Nice outfits. And you, Vegeta... You are still here.'),
        say(NAMEK_VEGETA, 'We have a common enemy. None of us wants Frieza to get his wish.'),
        say(ARMORED_KRILLIN, 'You look awful, Goku. That last fight took a lot out of you.'),
        say(NAMEK_VEGETA, 'Get into the rejuvenation chamber, Kakarot. Frieza will be here '
                          'soon.'),
        raise_flag(REGROUPED)], until(REGROUPED))
    corridor.scene([
        face(PLAYER, LEFT) + wait(30), say(ARMORED_GOHAN, 'Dad! Frieza came, and...'),
        say(ARMORED_KRILLIN, 'Vegeta is dead. He fought him alone. It was over in a minute.'),
        goku('Vegeta... He was proud to the end.'),
        say(ARMORED_GOHAN, 'But he left the Dragon Balls alone, and we got to make a wish!'),
        say(KING_KAI, "It worked, Goku! Piccolo is alive again, and so are Earth's Dragon Balls!"),
        goku("That's great, King Kai!"),
        say(KING_KAI, 'But Namek is falling apart. Beat Frieza and get out of there before it '
                      'is too late!'),
        goku("Then I'll finish this. I can fly out through the hole in the throne room's window."),
        raise_flag(SHIP_DONE)], both(flag(RESTED), unset(SHIP_DONE)))
    corridor.save()


def fill_rooms(image, text, alge):
    way_out = 96, 144, 136, 160
    armory = open_original(image, text, alge, ARMORY, [
        door(way_out, DOWN, CORRIDOR, (32, 96))], music=SPACESHIP)
    armory.desk([
        When(unset(TOOK_ARMOR),
             goku('I guess this is where Frieza outfits his troops.'),
             goku('This vest is light, but it stops a punch. It fits under my gi.'),
             heal(), raise_flag(TOOK_ARMOR), *reward(2)),
        goku('Nothing else in my size.')], (136, 80, 200, 124))
    armory.save()

    throne = open_original(image, text, alge, THRONE, [
        door(way_out, DOWN, CORRIDOR, (240, 72))], music=SPACESHIP)
    throne.desk([
        goku('Somebody blew a hole in the window.\n'
             '- Fly out.\n- Stay.'),
        When(first_choice(), travel(CRATER, 280, 272))], (108, 80, 240, 136))
    throne.desk([goku('What is this, some kind of chair vehicle?')], (40, 80, 108, 136))
    throne.save()

    chamber = open_original(image, text, alge, CHAMBER, [
        door(way_out, DOWN, CORRIDOR, (440, 96))], music=SPACESHIP)
    chamber.desk([
        When(flag(RESTED), goku('It is out of power for good.')),
        When(both(flag(REGROUPED), unset(RESTED)),
             goku('There is just enough power left for one more use.'),
             goku('After this there is no turning back.\n- Climb in.\n- Not yet.'),
             When(first_choice(),
                  wait(60) + blast(wait(60)), heal(),
                  goku('I feel great! Better than ever. But what was that noise?'),
                  raise_flag(RESTED) + travel(CORRIDOR, 420, 88)))], (0, 100, 232, 136))
    chamber.save()


def add_ship(image, text, alge):
    name_place(image, CORRIDOR, "Frieza's Ship")
    fill_islands(image, text, alge)
    fill_crater(image, text, alge)
    fill_corridor(image, text, alge)
    fill_rooms(image, text, alge)
