"""Make the sprites and portraits of everyone in cast.py that Buu's Fury doesn't have.

To add someone, name the next numbers in cast.py and add a line at the end of the list here. The
build stops if the two don't agree.
"""
from itertools import chain
from struct import unpack_from

import cast
import log1
from art import (BLAST, BLOCK, BRAWLER, FIGHTER, GIANT, HURT, KICK, PUNCH, SHOOT, STAND, STRIKE,
                 WALK, Look, Piece)
from drawings import (FISH, FISH_COLORS, SPRIG, SPRIG_COLORS, TREE, TREE_COLORS, add_artifact,
                      add_barrier, add_beam, add_boat, add_capsule, add_clash, add_drawing,
                      add_egg, add_flowers, add_herb, add_magazine, add_nest, add_sapling,
                      add_senzu_bag, add_stepping_stone)
from portraits import add_portrait, add_remade, read_new_art
from rom import BASE, GAMES, root
from tools.webfoot import sprite_import
from tools.webfoot.formats import webfoot_lz
from tools.webfoot.formats.sprite_graphics import expand_bgr555, unswizzle_tiles

# Krillin comes from Legacy of Goku II.
KRILLIN_ART, KRILLIN_PORTRAIT = 0x082E94B4, 0x3EC9F4 + 4*65
LOG2_PALETTE = 0x1DA6C8
LOG2_SPRITES, GOHAN_NUMBER = 0x3B4E80, 53  # Its table of sprites. Gohan has armor and short hair.
SAIBAMAN_FRAMES = root / 'local/sprites/saibaman.raw'  # Drawn for this game, 32x32 a cell.
SAIBAMAN_HASH = 'f550e0b150f31a976cd2d947a3e0f15891ae6882847d33643169d6ebe0b166f5'
OGRE = 19  # Goz, in the original's art.
# Animations that only a player's character has, and Buu's Fury's own Vegeta, who has them all.
RUN, CHARGE, LIE, FALL, GREAT_BLAST, PLAYERS_OTHERS = 2, 8, 16, 17, 19, (10, 12, 13, 14, 15, 21)
PLAYER_MODEL = 279
# The same for Gohan, who raises his arms for the Masenko.
AIM, THROW, GOHANS_OTHERS, GOHAN_MODEL = 12, 13, (8, 10, 14, 15, 19, 20), 107
# The commander's face is blue in his portrait but tan in his sprite, so these colors change.
NO_PAINT, BLUE_FACE = {}, {3: (24, 140, 156), 4: (24, 115, 123), 5: (24, 57, 82),
                           9: (99, 189, 206), 10: (49, 160, 180)}


def add_walker(art, alge, number, fixed=None):
    return art.add_sprite(
        {STAND: log1.pose(alge, number, 0, (0, 1)), WALK: log1.pose(alge, number, 1, range(4))},
        art.match(log1.art_colors(alge, number), fixed))


def add_stander(art, alge, source, name):
    """Someone who never walks in the original, and so has one pose."""
    number, portrait = source
    return add_standing(art, alge, number, add_portrait(art, alge, portrait, name))


def add_standing(art, alge, number, portrait):
    sprite = art.add_sprite({STAND: log1.pose(alge, number, 0, (0, 1))},
                            art.match(log1.art_colors(alge, number)))
    return Look(sprite, portrait)


def add_from_log1(art, alge, source, name, fixed=None):
    number, portrait = source
    return Look(add_walker(art, alge, number, fixed), add_portrait(art, alge, portrait, name))


def repaint(art, alge, number, paint):
    """Match a sprite's colors to the game's, with some of them changed first."""
    return art.match([paint.get(n, color) for n, color in enumerate(log1.art_colors(alge, number))])


def fighter_sprite(art, alge, number, hurt=2, shots=(1, 2), paint=NO_PAINT):
    """Add the art of someone who fights. `hurt` is the pose for pain.

    Someone who fights like the gunmen needs four shots, or the engine reads past the last one
    and the game can freeze.
    """
    table = repaint(art, alge, number, paint)

    def pose(which, order):
        return log1.pose(alge, number, which, order)

    return art.add_sprite({
        STAND: pose(0, (0, 1)), WALK: pose(1, range(4)), PUNCH: pose(3, range(4)),
        KICK: pose(4, range(4)), STRIKE: pose(3, range(4)), BLOCK: pose(hurt, (0,)),
        HURT: pose(hurt, (0, 0, 0)), BLAST: pose(5, (1, 1, 2)),
        SHOOT: pose(5, shots)}, table, FIGHTER)


def add_fighter(art, alge, source, name, **poses):
    number, portrait = source
    return Look(fighter_sprite(art, alge, number, **poses),
                add_portrait(art, alge, portrait, name))


def add_brawler(art, alge, source, name=None):
    """Someone with one kind of attack, a blow or a shot. Animals have no portrait."""
    number, portrait = source
    stand, walk, hurt, punch = (
        log1.pose(alge, number, which, order)
        for which, order in enumerate(((0, 1), range(4), (0, 0, 0), range(4))))
    sprite = art.add_sprite({STAND: stand, WALK: walk, PUNCH: punch, HURT: hurt,
                             SHOOT: punch[:2]},
                            art.match(log1.art_colors(alge, number)), BRAWLER)
    return Look(sprite, add_portrait(art, alge, portrait, name) if portrait else 0)


def add_played_vegeta(art, alge):
    """Vegeta in his armor with every animation that a player's character has.

    The original has fewer poses than Buu's Fury, so some stand for several.
    """
    def pose(which, order):
        return log1.pose(alge, 79, which, order)

    stand, walk, block = pose(0, (0, 1)), pose(1, range(4)), pose(2, (0,))
    return Look(art.add_sprite({
        STAND: stand, WALK: walk, RUN: walk, BLAST: pose(5, range(3)), PUNCH: pose(3, range(4)),
        KICK: pose(3, range(4)), STRIKE: pose(4, range(4)), BLOCK: block, HURT: block*3,
        CHARGE: pose(5, (0, 0, 1, 1)), FALL: pose(2, range(4)),
        LIE: pose(2, (3, 3, 3, 3)), SHOOT: pose(5, (1, 2)),
        GREAT_BLAST: pose(5, (0, 0, 1, 2, 2)), **{n: stand*6 for n in PLAYERS_OTHERS}},
        art.match(log1.art_colors(alge, 79)), PLAYER_MODEL),
        cast.PLAYED_VEGETA.portrait)


def add_fallen(art, alge, number, fighter, paint=NO_PAINT):
    """Someone lying where he fell."""
    return Look(art.add_sprite({STAND: log1.pose(alge, number, 2, (3, 3))},
                               repaint(art, alge, number, paint)), fighter.portrait)


def add_great_ape(art, alge, source, name):
    """The original only stands and walks, so a blow is a lunge and pain is a step back."""
    number, portrait = source
    stand, walk = (log1.pose(alge, number, *which) for which in ((0, (0, 1)), (1, range(4))))

    def push(frame, distance):
        ways = (0, 1), (0, -1), (-1, 0), (1, 0)
        return [piece._replace(x=piece.x + distance*x, y=piece.y + distance*y)
                for piece, (x, y) in zip(frame, ways)]

    lunge = [push(walk[n], distance) for n, distance in enumerate((-4, 6, 12, 4))]
    sprite = art.add_sprite({
        STAND: stand, WALK: walk, PUNCH: lunge, HURT: [push(stand[0], -4)]*4,
        SHOOT: [push(stand[1], n) for n in (-2, -4, 2, 0)]},
        art.match(log1.art_colors(alge, number)), GIANT)
    return Look(sprite, add_portrait(art, alge, portrait, name))


def add_saibaman(art, alge):
    """The original has no Saibamen. Without the new art, an ogre stands in."""
    drawn = read_new_art(SAIBAMAN_FRAMES, SAIBAMAN_HASH)
    if drawn is None:
        return Look(add_walker(art, alge, OGRE), 0)
    cells = [Piece(-8, -24, 32, 32, False, drawn[at:at+1024])
             for at in range(0, len(drawn), 1024)]
    frames = [cells[at:at+4] for at in range(0, len(cells), 4)]
    return Look(art.add_sprite(
        {STAND: frames[:2], WALK: frames[2:6], PUNCH: frames[6:10], HURT: frames[10:]},
        bytes(range(256)), BRAWLER), 0)


def log2_poses(alfe, art_address):
    """A function that gives the frames of an animation in Legacy of Goku II."""
    source = sprite_import.RomImage(root, GAMES['ALFE'], alfe)

    def pose(number, order):
        facings = [sprite_import.donor_frames(source, 'webfoot-piece-run', art_address, number,
                                              facing) for facing in range(4)]
        return [[piece(facing[n]) for facing in facings] for n in order]

    def piece(frame):
        shape, pixels = sprite_import.frame_indices(source, frame)
        return Piece(shape.x, shape.y, shape.width, shape.height, shape.horizontal_flip,
                     unswizzle_tiles(pixels, shape.width, shape.height, colour_256=True))

    return pose


def numbered_poses(alfe, number):
    return log2_poses(alfe, unpack_from('<I', alfe, LOG2_SPRITES + 4*number)[0])


def match_log2(art, alfe):
    return art.match([expand_bgr555(n & 0x7FFF)
                      for n in unpack_from('<256H', alfe, LOG2_PALETTE)])


def add_krillin(art, alfe):
    pose, table = log2_poses(alfe, KRILLIN_ART), match_log2(art, alfe)
    sprite = art.add_sprite({STAND: pose(0, range(2)), WALK: pose(1, range(4))}, table)
    if made := add_remade(art, 'krillin'):
        return Look(sprite, made)
    portrait = unpack_from('<I', alfe, KRILLIN_PORTRAIT)[0] - BASE
    pixels = webfoot_lz.unpack(alfe, portrait, maximum_output=4096).data
    return Look(sprite, art.add_portrait(pixels, table))


def add_played_gohan(art, alfe):
    """Gohan in Saiyan armor from Legacy of Goku II, where he is a player's character too."""
    pose = numbered_poses(alfe, GOHAN_NUMBER)
    stand, walk, lying = pose(0, range(2)), pose(1, range(4)), pose(3, (3,)*4)
    return Look(art.add_sprite({
        STAND: stand, WALK: walk, RUN: walk, BLAST: pose(5, range(3)), PUNCH: pose(6, range(4)),
        KICK: pose(7, range(4)), STRIKE: pose(8, range(4)), BLOCK: pose(5, (0,)),
        HURT: pose(2, range(3)), FALL: pose(3, range(4)), LIE: lying, SHOOT: pose(5, range(3)),
        AIM: pose(4, (1, 0)), THROW: pose(4, range(2)), **{n: stand*6 for n in GOHANS_OTHERS}},
        match_log2(art, alfe), GOHAN_MODEL), cast.PLAYED_GOHAN.portrait)


def add_log2_animal(art, alfe, number, portrait=0):
    """An animal of Legacy of Goku II, which bites or rams."""
    pose = numbered_poses(alfe, number)
    stand, walk, hurt, bite = (pose(which, order) for which, order in (
        (0, (0, 1)), (1, range(4)), (2, range(3)), (6, range(4))))
    return Look(art.add_sprite(
        {STAND: stand, WALK: walk, PUNCH: bite, HURT: hurt, SHOOT: bite[:2]},
        match_log2(art, alfe), BRAWLER), portrait)


def add_log2_small_animal(art, alfe, number):
    """One that nobody fights in Legacy of Goku II, and so it only stands and runs."""
    pose = numbered_poses(alfe, number)
    stand, run = pose(0, (0, 1)), pose(1, range(4))
    return Look(art.add_sprite(
        {STAND: stand, WALK: run, PUNCH: run, HURT: stand[:1]*3, SHOOT: run[:2]},
        match_log2(art, alfe), BRAWLER), 0)


# Below, a pair like (6, 11) is the original's number for someone's art and for his portrait.


def add_first_chapters(art, alge, alfe):
    yield cast.KRILLIN, add_krillin(art, alfe)
    # Nearest colors turn Bulma's three hair shades green and grey, so choose them.
    yield cast.BULMA, add_from_log1(art, alge, (6, 11), 'bulma', {7: 180, 8: 173, 9: 71})
    yield cast.GOHAN, add_from_log1(art, alge, (29, 49), 'gohan')
    yield cast.RADITZ, add_fighter(art, alge, (65, 84), 'raditz', hurt=12)
    yield cast.CHICHI, add_from_log1(art, alge, (10, 15), 'chichi')
    yield cast.FALLEN_RADITZ, add_fallen(art, alge, 65, cast.RADITZ)
    yield cast.BEAM, add_beam(art)
    yield cast.MEZ, add_from_log1(art, alge, (20, 31), 'mez')
    yield cast.GOZ, add_from_log1(art, alge, (OGRE, 30), 'goz')
    yield cast.KAMI, add_stander(art, alge, (42, 57), 'kami')
    yield cast.NAPPA, add_fighter(art, alge, (56, 73), 'nappa')
    yield cast.FALLEN_NAPPA, add_fallen(art, alge, 56, cast.NAPPA)
    yield cast.VEGETA, add_fighter(art, alge, (80, 103), 'vegeta')
    yield cast.FALLEN_VEGETA, add_fallen(art, alge, 80, cast.VEGETA)
    yield cast.GREAT_APE, add_great_ape(art, alge, (60, 103), 'ape')
    yield cast.SAIBAMAN, add_saibaman(art, alge)
    yield cast.YOUNG_GOHAN, add_from_log1(art, alge, (30, 50), 'gohan-gi')
    yield cast.MAGAZINE, add_magazine(art)
    yield cast.NEKO, add_from_log1(art, alge, (44, 60), 'neko')
    yield cast.WISE_MAN, add_stander(art, alge, (81, 75), 'wise-man')
    yield cast.PRINCESS_SNAKE, add_brawler(art, alge, (64, 91), 'princess-snake')
    yield cast.ATTENDANT, add_stander(art, alge, (77, 4), 'attendant')
    yield cast.HERB, add_herb(art)
    yield cast.ROBBER, add_brawler(art, alge, (67, 86), 'robber')
    yield cast.POLICE, add_stander(art, alge, (16, 24), 'police')


def add_namek(art, alge, alfe):
    yield cast.NAMEKIAN, add_stander(art, alge, (52, 68), 'namekian')
    for who, number in ((cast.GARDENER, 53), (cast.OLD_NAMEKIAN, 54), (cast.ELDER, 55),
                        (cast.YOUNG_NAMEKIAN, 18)):
        yield who, add_standing(art, alge, number, who.portrait)
    for who, number in ((cast.SOLDIER, 35), (cast.HORNED_SOLDIER, 36), (cast.BLUE_SOLDIER, 37)):
        yield who, Look(fighter_sprite(art, alge, number), who.portrait)
    for who, color in zip(cast.ARTIFACTS, ((224, 40, 32), (40, 184, 56), (56, 88, 232))):
        yield who, add_artifact(art, color)
    yield cast.LOST_BOY, add_stander(art, alge, (3, 7), 'lost-boy')
    yield cast.MOTHER, add_stander(art, alge, (49, 64), 'mother')
    yield cast.WOLF, add_log2_animal(art, alfe, 143)
    yield cast.NAMEK_VEGETA, add_from_log1(art, alge, (79, 104), 'vegeta2')
    yield cast.ARMORED_KRILLIN, Look(add_walker(art, alge, 47), cast.ARMORED_KRILLIN.portrait)
    yield cast.ARMORED_GOHAN, Look(add_walker(art, alge, 31), cast.ARMORED_GOHAN.portrait)
    yield cast.RECOOME, add_fighter(art, alge, (66, 85), 'recoome')
    yield cast.BURTER, add_fighter(art, alge, (7, 12), 'burter')
    yield cast.JEICE, add_fighter(art, alge, (41, 56), 'jeice', shots=(1, 1, 2, 2))
    yield cast.GINYU, add_fighter(art, alge, (27, 46), 'ginyu')
    yield cast.FALLEN_RECOOME, add_fallen(art, alge, 66, cast.RECOOME)
    yield cast.FALLEN_BURTER, add_fallen(art, alge, 7, cast.BURTER)
    yield cast.FALLEN_JEICE, add_fallen(art, alge, 41, cast.JEICE)
    yield cast.FALLEN_GINYU, add_fallen(art, alge, 27, cast.GINYU)
    for n, form in enumerate(cast.FRIEZA):
        yield form, add_fighter(art, alge, (23 + n, 34 + n), f'frieza{n + 1}')
    yield cast.FALLEN_FRIEZA, add_fallen(art, alge, 26, cast.FRIEZA[-1])


def add_later_ones(art, alge, alfe):
    """What came after the story was complete. New ones go at the end."""
    yield cast.CAPSULE, add_capsule(art)
    yield cast.SUE, add_stander(art, alge, (28, 47), 'sue')
    yield cast.CORY, add_stander(art, alge, (74, 9), 'cory')
    yield cast.SUES_FATHER, add_stander(art, alge, (22, 33), 'sues-father')
    yield cast.APRON_MOTHER, add_stander(art, alge, (50, 65), 'apron-mother')
    yield cast.FLOWERS, add_flowers(art)
    yield cast.BOAT, add_boat(art)
    yield cast.STEPPING_STONE, add_stepping_stone(art)
    yield cast.PTERODACTYL, add_log2_animal(
        art, alfe, 102, add_portrait(art, alge, 80, 'pterodactyl'))
    yield cast.EGG, add_egg(art)
    yield cast.NEST, add_nest(art)
    yield from ((sapling, add_sapling(art)) for sapling in cast.SAPLINGS)
    yield cast.NAMEK_TREE, add_drawing(art, TREE_COLORS, TREE)
    yield cast.GOHAN_APE, Look(add_walker(art, alge, 59), cast.GREAT_APE.portrait)
    yield from zip(cast.CLASH, add_clash(art))
    yield from ((who, add_standing(art, alge, number, 0)) for number, who in enumerate(cast.ARMY))
    yield cast.SMALL_HERB, add_drawing(art, SPRIG_COLORS, SPRIG)
    yield cast.NURSE, add_standing(art, alge, 57, cast.NURSE.portrait)
    yield cast.SQUAD_LEADER, Look(fighter_sprite(art, alge, 38), cast.SQUAD_LEADER.portrait)
    yield cast.GENERAL, Look(fighter_sprite(art, alge, 39), cast.GENERAL.portrait)
    yield cast.COMMANDER, Look(fighter_sprite(art, alge, 40, paint=BLUE_FACE),
                               cast.COMMANDER.portrait)
    yield cast.FALLEN_LEADER, add_fallen(art, alge, 38, cast.SQUAD_LEADER)
    yield cast.FALLEN_GENERAL, add_fallen(art, alge, 39, cast.GENERAL)
    yield cast.FALLEN_COMMANDER, add_fallen(art, alge, 40, cast.COMMANDER, BLUE_FACE)
    yield cast.BARRIER, add_barrier(art)
    yield cast.BIG_FISH, add_drawing(art, FISH_COLORS, FISH)
    yield cast.SENZU_BAG, add_senzu_bag(art)
    yield cast.PLAYED_VEGETA, add_played_vegeta(art, alge)
    yield cast.PLAYED_GOHAN, add_played_gohan(art, alfe)
    yield cast.FALLEN_NAMEK_VEGETA, add_fallen(art, alge, 79, cast.NAMEK_VEGETA)
    yield cast.DINOSAUR, add_log2_animal(art, alfe, 124)
    yield cast.TURTLE, add_log2_small_animal(art, alfe, 133)
    yield cast.VIPER, add_log2_animal(art, alfe, 112)
    yield cast.SQUIRREL, add_log2_small_animal(art, alfe, 117)
    # Neither later game has a crab.
    yield cast.CRAB, add_brawler(art, alge, (17, None))
    yield cast.CLOUD, add_brawler(art, alge, (70, None))
    yield cast.NAMEK_PTERODACTYL, add_brawler(art, alge, (62, None))
    yield cast.SMALL_DINOSAUR, add_log2_animal(art, alfe, 122)


def add_late_portraits(art, alge):
    """Faces for people above who had none at first. Added last, so that no number changes."""
    yield cast.ARMORED_GOHAN, add_portrait(art, alge, 51, 'gohan-armor')
    yield cast.SOLDIER, add_portrait(art, alge, 38, 'soldier')
    yield cast.GARDENER, add_portrait(art, alge, 68, 'dende')
    yield cast.NURSE, add_portrait(art, alge, 74, 'nurse')
    yield cast.GENERAL, add_portrait(art, alge, 44, 'general')
    yield cast.COMMANDER, add_portrait(art, alge, 45, 'commander')
    yield cast.ARMORED_KRILLIN, add_portrait(art, alge, 63, 'krillin-armor')


def add_cast(art, games):
    alge, alfe = games['ALGE'], games['ALFE']
    for who, made in chain(add_first_chapters(art, alge, alfe), add_namek(art, alge, alfe),
                           add_later_ones(art, alge, alfe)):
        if who != made:
            raise ValueError(f'{who} in cast.py was made as {made}')
    for who, made in add_late_portraits(art, alge):
        if who.portrait != made:
            raise ValueError(f'The portrait of {who} in cast.py was made as {made}')
