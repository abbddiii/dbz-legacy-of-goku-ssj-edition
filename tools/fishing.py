"""The big fish in the lake by Goku's house, which he can only catch from the air."""
from cast import BIG_FISH, GOKU
from lessons import LEARNED_TO_FLY, flying_lesson
from maps import fly_inland
from places import ON_ARRIVAL, Place, until
from script import FANFARE, play_sound, raise_flag, say, unset, vanish
from story import CAUGHT_FISH, HOME

SPOT, ABOVE = (344, 428), (328, 412, 360, 436)
BRIDGE = 216, 432, 280, 460  # South of where Nimbus sets him down.


def add_big_fish(image, text):
    home = Place(image, text, HOME)
    home.person(BIG_FISH, SPOT, when=until(CAUGHT_FISH))
    # Nobody can be talked to from the air, so Goku catches it as soon as he is above it.
    home.region([
        play_sound(FANFARE) + raise_flag(CAUGHT_FISH) + vanish(BIG_FISH),
        say(GOKU, "Got you! You're almost as big as I am! Chi-Chi has to see this!")],
                until(CAUGHT_FISH), ON_ARRIVAL, ABOVE)
    home.scene(flying_lesson('Whoa! Look at the size of that fish! I could grab it from the air.'),
               unset(LEARNED_TO_FLY), ON_ARRIVAL, BRIDGE)
    home.save()
    fly_inland(image, home)
