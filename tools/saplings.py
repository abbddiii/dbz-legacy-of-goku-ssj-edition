"""A side quest on Namek: plant the four saplings that Frieza's soldiers tore out."""
from cast import GARDENER, NAMEK_TREE, PLANTED_POSE, SAPLINGS
from namek import LANDING, TEMPLE_GATE
from otherworld import goku
from places import Place, once, until
from script import (HEAVY_BLOW, PLAYER, UP, When, both, face, flag, play_sound, pose, raise_flag,
                    say, unset, wait, walk)
from sidequests import reward

# Save flags, from those for side quests.
PLANTED, SAVED_TREES, ASKED_FOR_TREES = range(372, 376), 376, 377
SPOTS = {LANDING: [(820, 120), (150, 560)], TEMPLE_GATE: [(392, 256), (96, 180)]}
GROWS = goku('This tree will grow big and strong one day.')


def add_saplings(image, text):
    flags = iter(PLANTED)
    for key, spots in SPOTS.items():
        place = Place(image, text, key)
        # Two on one map differ in their sprite, because that is how the game tells them apart.
        for sapling, spot in zip(SAPLINGS, spots):
            planted = next(flags)
            place.person(sapling, spot, when=until(planted), steps=[
                When(unset(planted),
                     goku('A baby tree! They tore it right out of the ground. Back in you go.'),
                     walk(PLAYER, spot[0], spot[1] + 30) + face(PLAYER, UP),
                     pose(sapling, PLANTED_POSE) + play_sound(HEAVY_BLOW)
                     + raise_flag(planted) + wait(30)),
                GROWS])
            place.person(NAMEK_TREE, spot, when=once(planted), steps=[GROWS])
        if key == LANDING:
            add_gardener(place)
        place.save()


def add_gardener(place):
    all_planted = both(*map(flag, PLANTED))
    # Later steps come first, so that none runs right after the one that unlocks it.
    place.person(GARDENER, (680, 512), [
        When(flag(SAVED_TREES),
             say(GARDENER, 'Listen... You can almost hear them grow.')),
        When(both(all_planted, unset(SAVED_TREES)),
             say(GARDENER, 'The t-trees... You planted all four! You saved a piece of Namek.'),
             goku('They looked like they wanted to live. Take good care of them!'),
             raise_flag(SAVED_TREES) + raise_flag(ASKED_FOR_TREES), *reward(2)),
        When(both(flag(ASKED_FOR_TREES), unset(SAVED_TREES)),
             say(GARDENER, 'P-please, friend... There are still saplings to save. Four in all, '
                           'here and outside the temple.')),
        When(unset(ASKED_FOR_TREES),
             say(GARDENER, 'H-have you s-seen any saplings, friend? Trees gave our world its '
                           'life.'),
             say(GARDENER, 'Those s-soldiers tore them out. If you find a baby tree, will you '
                           'please plant it for me?'),
             goku('I will keep my eyes open. Stay hidden, all right?'),
             raise_flag(ASKED_FOR_TREES))])
