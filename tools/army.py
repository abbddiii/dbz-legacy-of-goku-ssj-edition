"""The army base of The Legacy of Goku, between the wastelands' two maps.

Three soldiers are all that is left of it. Nobody fights here, as in the original.
"""
from atlas import AIRSHIP, ARMY_BASE, CAMP, ORIGINALS, SKIPPED_WASTES, WASTES
from cast import ARMY, CAPSULE, GOKU
from flags import FOUND_WEIGHTS, NAPPA_DEAD
from log1 import read_map
from maps import door, replace_map
from places import NAME_FIELD, Place, name_place, open_place, until
from script import FANFARE, RIGHT, UP, When, flag, play_sound, raise_flag, say, unset, vanish
from steps import reward

GUARD, SCOUT, RECRUIT = ARMY
# The original keeps the road closed here until its story opens it.
BARRIER, ROAD = 26, range(25, 32)
FROM_WASTES, FROM_CAMP = (672, 272), (80, 56)


def open_road(source):
    walk = list(source.walk)
    for y in ROAD:
        walk[y*source.width + BARRIER] = True
    return source._replace(walk=walk)


def add_army(image, text, alge):
    base = open_place(image, text, ARMY_BASE)
    base.copy(NAME_FIELD, AIRSHIP)
    name_place(image, ARMY_BASE, 'Army Base')
    replace_map(image, base, open_road(read_map(alge, ORIGINALS[ARMY_BASE])), [
        door((696, 177, 720, 320), RIGHT, WASTES, (68, 40)),
        door((33, 0, 135, 24), UP, CAMP, (360, 164))])
    base.person(GUARD, (592, 104), [
        When(unset(NAPPA_DEAD),
             say(GUARD, "Halt! No civilians past this... Wait. You're walking TOWARD them?"),
             say(GOKU, "My son is up there. I'm in a hurry!"),
             say(GUARD, 'Your SON? Sir, I never saw you. The way out is in the north-west corner. '
                        'Go!')),
        When(flag(NAPPA_DEAD),
             say(GUARD, "The big one is down?! I'm keeping this gate open for you, sir!"))])
    base.person(SCOUT, (336, 64), [
        say(SCOUT, 'Did you hear? Two men climbed out of a pair of steel balls, and the whole '
                   'Northern army is gone. Tanks, planes, everything!')])
    base.person(RECRUIT, (168, 216), [
        say(RECRUIT, 'Little green men jumped our patrol. They came right out of the ground!'),
        say(GOKU, "They're called Saibamen. Stay inside until this is over.")])
    # The original has something to find behind the barracks too.
    base.person(CAPSULE, (560, 256), when=until(FOUND_WEIGHTS), steps=[
        raise_flag(FOUND_WEIGHTS) + play_sound(FANFARE) + vanish(CAPSULE),
        say(GOKU, 'Army training weights! Just a few push-ups, then...'), *reward(1)])
    base.save()
    for key, next_waste, spot in zip((WASTES, CAMP), SKIPPED_WASTES, (FROM_WASTES, FROM_CAMP)):
        Place(image, text, key).reroute(next_waste, ARMY_BASE, spot)
