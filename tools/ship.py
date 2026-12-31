"""Namek's islands and Frieza's ship, between the Ginyu Squad and Frieza.

docs/NAMEK.md has the plan. All maps are the original's.
"""
from typing import NamedTuple

from art import Look
from atlas import (ARMORY, BARRACKS, CHAMBER, CORRIDOR, EMPTY_HOUSE, ISLANDS, NAMEK_LANDING,
                   OUTPOST, SHIP_CRATER, THRONE, WATCH)
from cast import (ARMORED_GOHAN, ARMORED_KRILLIN, BLUE_SOLDIER, COMMANDER, FALLEN_COMMANDER,
                  FALLEN_GENERAL, FALLEN_LEADER, GENERAL, HORNED_SOLDIER, KING_KAI, NAMEK_VEGETA,
                  SOLDIER, SQUAD_LEADER)
from enemies import COMMANDER_TYPE, CYBORGS, GENERAL_TYPE, GUARD_TYPE, LEADER_TYPE
from flags import (COMMANDER_BEATEN, COMMANDER_HEARD, GENERAL_BEATEN, GENERAL_HEARD, GOHAN_DONE,
                   LEADER_BEATEN, LEADER_HEARD, MORE_BEATEN, REGROUPED, RESTED, SAW_ISLANDS,
                   SAW_SHIP, SHIP_DONE, TOOK_ARMOR)
from gohan import PLAYED as GOHAN, START as GOHANS_START
from maps import door
from moves import Plan
from music import DOOM, SPACESHIP
from namek import add_soldiers, open_original
from party import leave_goku
from places import NAME_FIELD, name_place, tune, until
from script import (DOWN, LEFT, PLAYER, RIGHT, UP, Say, When, blast, both, face, first_choice,
                    flag, heal, raise_flag, say, travel, unset, wait, walk)
from steps import goku, reward

ISLANDS_START = 56, 584
ISLANDS_PAD = 850, 305
CRATER_PAD = 58, 266  # At the way in, where none of the guards notices Goku.
ISLAND_SOLDIERS = [(BLUE_SOLDIER, (160, 600)), (SOLDIER, (304, 264)), (BLUE_SOLDIER, (216, 176)),
                   (SOLDIER, (496, 432)), (HORNED_SOLDIER, (704, 152)),
                   (BLUE_SOLDIER, (872, 192))]
CRATER_SOLDIERS = [(HORNED_SOLDIER, spot) for spot in ((416, 344), (232, 192), (224, 336))]
# More of these ranks. They are no stronger than a soldier, and fall without a word.
MORE_OFFICERS = [(SQUAD_LEADER, (128, 272)), (SQUAD_LEADER, (272, 176)), (GENERAL, (224, 272)),
                 (GENERAL, (600, 16))]

# How near a guard of the ship lets Goku come. With the usual 100, most come running at once.
IN_REACH = 60


class Officer(NamedTuple):
    who: Look
    fallen: Look
    kind: int  # His enemy type.
    spot: tuple  # Where the original has him.
    beaten: int  # The flag for his defeat, and the one after his last words.
    heard: int
    after: tuple  # Where Goku stands afterwards.
    last_words: str


# One of each rank, who has something to say.
OFFICERS = [
    Officer(SQUAD_LEADER, FALLEN_LEADER, LEADER_TYPE, (264, 392), LEADER_BEATEN,
            LEADER_HEARD, (296, 392),
            'My squad... is the best he has... And one man...'),
    Officer(GENERAL, FALLEN_GENERAL, GENERAL_TYPE, (568, 400), GENERAL_BEATEN, GENERAL_HEARD,
            (536, 400),
            "I am a general of Frieza's... How could a monkey..."),
    Officer(COMMANDER, FALLEN_COMMANDER, COMMANDER_TYPE, (288, 112), COMMANDER_BEATEN,
            COMMANDER_HEARD, (288, 144),
            'A whole army... and nobody can stop you...')]
# Shores Goku flies from, and where he lands. He flies back only if asked, because soldiers fight
# beside those shores.
CROSSINGS = [((336, 480, 400, 500), (320, 264)), ((576, 160, 600, 256), (728, 172))]
WAYS_BACK = [((248, 290, 376, 312), (368, 524)), ((656, 196, 690, 250), (552, 208))]


def fly(place, shore, spot):
    """Carry Goku over the water as soon as he reaches a shore, until he can fly there himself."""
    place.scene([walk(PLAYER, *spot, 100)], until(SAW_SHIP), area=shore)


def fill_islands(image, text, alge):
    inside = 176, 136
    islands = open_original(image, text, alge, ISLANDS, [
        door((840, 208, 864, 248), UP, BARRACKS, inside),
        door((344, 208, 368, 256), UP, OUTPOST, inside),
        door((152, 488, 176, 528), UP, EMPTY_HOUSE, inside),
        door((928, 224, 960, 288), RIGHT, SHIP_CRATER, (48, 272))], pads=[ISLANDS_PAD])
    islands.scene([
        wait(30), goku('Islands, everywhere. I can fly to the next one from the shore.'),
        goku("I can feel Gohan. He's behind those cliffs, in the east. The ship has to be "
             'there, too!'), raise_flag(SAW_ISLANDS)],
        until(SAW_ISLANDS))
    for shore, spot in CROSSINGS:
        fly(islands, shore, spot)
    for shore, spot in WAYS_BACK:
        islands.desk([
            goku('Should I fly back over the water?\n- Yes.\n- No.'),
            When(first_choice(), walk(PLAYER, *spot, 100))], shore, until(SAW_SHIP))
    add_soldiers(islands, ISLAND_SOLDIERS)
    islands.save()
    whole_room = 24, 80, 220, 144
    for key, outside, soldiers, remarks in (
            (EMPTY_HOUSE, (136, 552), [], {}),  # heights.py has its story.
            (OUTPOST, (328, 272), [(SOLDIER, (104, 112))], {
                (24, 80, 96, 144): 'One of those healing tanks! Aw, somebody kicked in the glass.',
                (96, 80, 220, 144): "Frieza's men are using this place as an outpost."}),
            (BARRACKS, (832, 272), [(HORNED_SOLDIER, (64, 112))], {
                whole_room: 'They threw the family out and made themselves at home.'})):
        house = open_original(image, text, alge, key, [
            door((144, 144, 216, 160), DOWN, ISLANDS, outside)])
        house.copy(NAME_FIELD, NAMEK_LANDING)
        for area, line in remarks.items():
            house.desk([goku(line)], area)
        add_soldiers(house, soldiers)
        house.save()


def add_guards(image, crater):
    """Three soldiers and seven officers, three of them strong. Goku can get past them."""
    numbers = [dict(hp=130, experience=250, strength=14, power=8, endurance=9),
               dict(hp=160, experience=300, strength=14, power=10, endurance=10),
               dict(hp=200, experience=400, strength=15, power=11, endurance=10)]
    shots = [(1, 20, 20), (2, 24, 16), (3, 30, 12)]
    all_heard = both(*(flag(officer.heard) for officer in OFFICERS))
    here = unset(SHIP_DONE)
    # As strong as a horned soldier.
    tune(image, GUARD_TYPE, like=CYBORGS, level=9, hp=75, experience=150, strength=13, power=5,
         endurance=9)
    Plan(image, GUARD_TYPE).notice(IN_REACH)
    # They are gone once Goku goes to meet Frieza, or they would push him off his way.
    for who, spot in CRATER_SOLDIERS:
        crater.enemy(GUARD_TYPE, who, spot, here)
    for (who, spot), beaten in zip(MORE_OFFICERS, MORE_BEATEN):
        crater.enemy(GUARD_TYPE, who, spot, both(here, unset(beaten)), raise_flag(beaten))
    for officer, values, (count, charge, pause) in zip(OFFICERS, numbers, shots):
        tune(image, officer.kind, like=CYBORGS, level=12, **values)
        plan = Plan(image, officer.kind)
        plan.fire(count, charge, pause)
        plan.notice(IN_REACH)
        crater.enemy(officer.kind, officer.who, officer.spot, both(here, unset(officer.beaten)),
                     raise_flag(officer.beaten) + wait(60) + travel(SHIP_CRATER, *officer.after))
        lies_there = both(here, flag(officer.beaten))
        last_words = say(officer.fallen, officer.last_words)
        crater.person(officer.fallen, officer.spot, [last_words], lies_there)
        crater.scene([
            last_words, raise_flag(officer.heard),
            When(all_heard,
                 goku("That was the last of Frieza's commanders. Now there is only Frieza "
                      'himself.'))], both(lies_there, unset(officer.heard)))


def fill_crater(image, text, alge):
    crater = open_original(image, text, alge, SHIP_CRATER, [
        door((0, 232, 32, 304), LEFT, ISLANDS, (904, 250))], pads=[CRATER_PAD], song=DOOM)
    crater.scene([
        goku("That's Frieza's ship! And I can feel Gohan and Krillin inside."),
        goku("There's a hatch on top. I can fly in from the front."), raise_flag(SAW_SHIP)],
        until(SAW_SHIP))
    crater.scene([walk(PLAYER, 424, 200, 100) + travel(CORRIDOR, 80, 88)], until(SHIP_DONE),
                 area=(392, 304, 456, 330))
    add_guards(image, crater)
    crater.save()


def fill_corridor(image, text, alge):
    corridor = open_original(image, text, alge, CORRIDOR, [
        door((224, 16, 256, 56), UP, THRONE, (112, 136)),
        door((0, 48, 16, 152), LEFT, ARMORY, (112, 136)),
        door((456, 48, 480, 152), RIGHT, CHAMBER, (112, 136))], song=SPACESHIP)
    corridor.person(ARMORED_GOHAN, (192, 80), [
        When(unset(SHIP_DONE), say(ARMORED_GOHAN, 'Look, Dad, Saiyan armor! It even stretches!')),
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
        goku("Gohan, Krillin! Nice outfits. And you, Vegeta... You're still here."),
        say(NAMEK_VEGETA, 'We have a common enemy. None of us wants Frieza to get his wish.'),
        say(ARMORED_KRILLIN, 'You look awful, Goku. That last fight took a lot out of you.'),
        say(NAMEK_VEGETA, 'There is a rejuvenation chamber. It will heal you, Kakarot. Go, '
                          'before Frieza comes back.'),
        raise_flag(REGROUPED)], until(REGROUPED))
    corridor.scene([
        face(PLAYER, LEFT) + wait(30), say(ARMORED_GOHAN, 'Dad! Frieza came, and...'),
        say(ARMORED_KRILLIN, 'Vegeta is dead. He fought him alone. It was over in a minute.'),
        goku('Vegeta... He was proud to the end.'),
        say(ARMORED_GOHAN, 'But I kept Frieza busy, and Krillin got to the Dragon Balls! He made '
                           'a wish!'),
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
        door(way_out, DOWN, CORRIDOR, (32, 96))], song=SPACESHIP)
    armory.desk([
        When(unset(TOOK_ARMOR),
             goku("So this is where Frieza's men get their armor."),
             goku('This vest is light, but it stops a punch. It fits under my gi.'),
             heal(), raise_flag(TOOK_ARMOR), *reward(2)),
        goku('Nothing else in my size.')], (136, 80, 200, 124))
    armory.save()

    throne = open_original(image, text, alge, THRONE, [
        door(way_out, DOWN, CORRIDOR, (240, 72))], song=SPACESHIP)
    throne.desk([
        goku('A hole in the window! Practice on the guards?\n'
             '- Fly out.\n- Stay.'),
        When(first_choice(), travel(SHIP_CRATER, 280, 272))], (108, 80, 240, 136))
    throne.desk([goku("A chair that flies? I guess Frieza doesn't like to walk.")],
                (40, 80, 108, 136))
    throne.save()

    chamber = open_original(image, text, alge, CHAMBER, [
        door(way_out, DOWN, CORRIDOR, (440, 96))], song=SPACESHIP)
    chamber.desk([
        When(flag(RESTED), goku("It's out of power for good.")),
        When(both(flag(REGROUPED), unset(RESTED)),
             goku('The light is blinking. It only has power for one more use.'),
             goku('Frieza might be here when I come out.\n'
                  '- Climb in.\n- Not yet.'),
             When(first_choice(),
                  wait(60) + blast(wait(60)),
                  Say(0, 'Meanwhile, outside the ship...'),
                  leave_goku(GOHAN) + travel(WATCH, *GOHANS_START)))], (0, 100, 232, 136))
    chamber.scene([
        blast(wait(30)), goku('I feel great! Better than ever. But what was that noise?'),
        raise_flag(RESTED) + travel(CORRIDOR, 420, 88)], both(flag(GOHAN_DONE), unset(RESTED)))
    chamber.save()


def add_ship(image, text, alge):
    name_place(image, CORRIDOR, "Frieza's Ship")
    fill_islands(image, text, alge)
    fill_crater(image, text, alge)
    fill_corridor(image, text, alge)
    fill_rooms(image, text, alge)
