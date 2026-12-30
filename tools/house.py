"""Goku's own house, where he can look around. Buu's Fury has its rooms, but nobody is in them."""
from cast import GOKU
from places import open_place
from script import heal, say
from sidequests import until_home

KITCHEN, LIVING_ROOM, HALL, GOHANS_ROOM, BEDROOM = ((2, n) for n in range(1, 6))


def fill_house(image, text):
    def look(place, area, before, after):
        """Something Goku says when he looks up at a thing, while Gohan is away and after that."""
        place.desk(until_home([say(GOKU, before)], [say(GOKU, after)]), area)

    kitchen = open_place(image, text, KITCHEN)
    kitchen.desk([
        *until_home([say(GOKU, 'The table is set for three. Gohan, hang on. We will all eat here '
                               'again soon!')],
                    [say(GOKU, 'The table is set for three again. Chi-Chi cooked for ten, just to '
                               'be safe!')]),
        heal()], (96, 140, 168, 180))
    kitchen.save()

    living_room = open_place(image, text, LIVING_ROOM)
    look(living_room, (96, 296, 128, 328),
         'The telephone. Bulma says I should call more often. I always forget which end to talk '
         'into.', 'Bulma called! She wants to know if I broke anything else on that ship.')
    look(living_room, (180, 280, 240, 308),
         'Grandpa Gohan. He found me in these woods and raised me. Watch over my boy, Grandpa.',
         'Grandpa Gohan. You would have liked your namesake. He is braver than both of us!')
    living_room.save()

    hall = open_place(image, text, HALL)
    look(hall, (144, 92, 180, 116),
         'Gohan painted this flower. Chi-Chi hung it up the same day.',
         'Gohan painted this flower. He says he saw stranger ones on Namek.')
    hall.save()

    gohans_room = open_place(image, text, GOHANS_ROOM)
    look(gohans_room, (76, 104, 140, 132),
         "Gohan's bed. It looks so big without him.", "Gohan's bed. Shh, let him sleep in today!")
    look(gohans_room, (168, 180, 208, 204),
         'Math, history, science... Chi-Chi wants Gohan to be a scholar. I can not even read the '
         'titles!', 'More homework than ever. I think I would rather fight Frieza again.')
    gohans_room.save()

    bedroom = open_place(image, text, BEDROOM)
    look(bedroom, (264, 72, 304, 104),
         'Our wedding picture. I thought a wedding was something to eat!',
         'Our wedding picture. Chi-Chi still laughs about what I thought a wedding was.')
    bedroom.save()
