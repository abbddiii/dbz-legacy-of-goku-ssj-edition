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
    return rooms[113]


def stage_cast(maps, room, early_krillin=False):
    """Replace inherited outdoor actors with the chosen lineup and talk events."""
    import tomllib
    from pathlib import Path
    from tools.webfoot import donor_resources, events, map_objects
    from tools.webfoot.formats.map_collision import walkable
    from tools.webfoot.sprite_identity import SPRITE_ID_FLOOR

    roster = tomllib.loads((Path(__file__).resolve().parents[1] / 'cast.toml').read_text())
    definitions = donor_resources.appearance_records(maps.image)
    objects = map_objects.census(maps.image, maps.profile)
    grid = maps.collision(room)
    for actor in maps.characters(room):
        maps.remove_character(room, actor.key)
    from tools.webfoot import story_flags as sf
    sf.write_flags(maps.directory, sf.assign(sf.Flags(), 'departed', maps.profile))
    dialogue = {}
    for i, row in enumerate(roster['actor'], 1):
        donor, slot = row['donor']
        x, y = row['position']
        npc = next(o for o in objects[donor] if o.slot == slot)
        expected = row['sprite'] + SPRITE_ID_FLOOR
        if npc.family != map_objects.NPC or npc.sprite_id != expected or not any(
            d.name == row['name'] and d.sprite_id == expected and d.portrait_slot == row['portrait']
            for d in definitions
        ):
            raise ValueError(f"Check donor and portrait for {row['name']}")
        if not walkable(grid, x // 8, y // 8):
            raise ValueError(f"Blocked position for {row['name']}")
        portrait = row['portrait']
        if early_krillin and row['name'] == 'Krillin':
            walker = next(c for c in maps.character_choices() if c.new)
            print(walker)
            key = maps.add_character(room, walker.donor_map, walker.donor_slot, x, y, walker.sprite)
            maps.set_box(room, key, (416, 344, 480, 408))
            portrait = 0  # Avoid the later, haired portrait.
        else:
            key = maps.add_character(room, donor, slot, x, y)
        event = f'evt-{i}'
        dialogue[event] = events.Event(row['name'], steps=(('say', portrait, row['line']),))
        maps.set_says(room, key, event)
        maps.set_appears(room, key, '!departed')
    events.write_document(maps.directory, dialogue)
