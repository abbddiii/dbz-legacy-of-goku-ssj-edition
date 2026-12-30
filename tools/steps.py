"""Steps that many conversations share."""
from cast import GOKU
from flags import HOME_AGAIN
from script import FANFARE, Say, When, flag, give_points, play_sound, say, unset


def goku(text):
    return say(GOKU, text)


def reward(points):
    """Give stat points, and say so."""
    return [give_points(points) + play_sound(FANFARE),
            Say(0, f'You gained {points} stat point{"s" if points > 1 else ""}!')]


def until_home(before, after):
    """Steps for the time before Goku comes home from Namek, and others for afterwards."""
    return [When(unset(HOME_AGAIN), *before), When(flag(HOME_AGAIN), *after)]
