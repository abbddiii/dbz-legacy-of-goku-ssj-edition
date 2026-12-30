"""Connect independent copies of Roshi's Island and both Kame House rooms."""
from tools.webfoot import map_authoring, map_transitions as mt


def connect_house(maps, origin):
    names = {113: 'island', 114: 'lower', 115: 'upper'}
    rooms = {i: maps.create(name, f'map:{i:04}') for i, name in names.items()}
    # Allocate every map before referencing the sorted appended table.
    map_authoring.sync_contents(maps.directory)
    first = map_authoring.record_count(maps.profile)
    ids = {i: mt.MapIdentity(first + sorted(names.values()).index(name))
           for i, name in names.items()}
    for i, name in names.items():
        edits = {}
        for door in maps.doors(rooms[i]):
            destination = int(door.destination.split()[0])
            slot = int(door.key.split(':')[1])
            key = mt.TransitionIdentity(mt.MapIdentity(i), slot)
            maps.remove_door(rooms[i], door.key)
            created = mt.CreatedTransitionIdentity(mt.MapIdentity(i), f'exit-{slot}')
            x, y, right, bottom = door.rect
            edits[created] = mt.TransitionCreation(
                created, key, ids[destination], mt.TransitionRegion((x, right), (y, bottom)),
                mt.TransitionArrival(*door.arrival))
            print(name, door.key, '->', names[destination], door.arrival)
        mt.set_transition_creations(map_authoring.content_directory(maps.directory, name),
                                maps.profile, maps.image, edits)
    maps.add_door(origin, (296, 152, 312, 216), rooms[113], (396, 368))
