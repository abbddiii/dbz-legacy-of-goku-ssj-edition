"""Build an isolated room in a temporary Postboy project."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from tools.creator.model import jobs
from tools.creator.model.maps import MapStudio
from tools.creator.model.project import CreatorProject
from tools.webfoot import events
from tools.webfoot.formats import bps, map_collision

root = Path(__file__).resolve().parents[1]
rom = root / 'local/base.gba'
source = rom.read_bytes()
if sha256(source).hexdigest() != '940ad5f01db4465b8877dfe739510cbf34f4ea3d390f3df13519808bc36f059e':
    raise SystemExit('Unexpected base')
out = root / 'build'
out.mkdir(exist_ok=True)
with TemporaryDirectory(dir=root / 'local') as temp:
    project = CreatorProject.create(rom, Path(temp) / 'Trial', 'Trial')
    maps = MapStudio(project.directory, rom)
    origin = 'map:0033'
    scenario = 'island' if '--island' in sys.argv else 'trial'
    if '--cast' in sys.argv:
        scenario = 'cast'
    if '--krillin' in sys.argv:
        scenario = 'krillin'
        from krillin import import_krillin
        import_krillin(project.directory, rom)
    if scenario in ('island', 'cast', 'krillin'):
        from island import connect_house
        room = connect_house(maps, origin)
        if scenario in ('cast', 'krillin'):
            from island import stage_cast
            stage_cast(maps, room, early_krillin=scenario == 'krillin')
    else:
        room = maps.create('practice', origin)
        maps.remove_door(room, 'game:0')
        maps.add_door(origin, (296, 152, 312, 216), room, (144, 176))
        maps.add_door(room, (256, 136, 276, 216), origin, (200, 168))
        grid = maps.collision(room)
        for y in range(16, 29):
            print(y, ''.join('.' if map_collision.walkable(grid,x,y) else '#' for x in range(12,42)))
        maps.set_collision(room, map_collision.with_cells(grid, [(35,y) for y in range(19,26)], False))
        events.write_document(project.directory, {'evt-1': events.Event('Coach', steps=(
            ('say', 0, 'One round. Keep moving!'), ('say', 0, 'Head right to leave.')))})
        donor = maps.character_choices()[0]
        print(donor)
        npc = maps.add_character(room, donor.donor_map, donor.donor_slot, 184, 160)
        maps.set_says(room, npc, 'evt-1')
        maps.add_enemy(room, 'enemy:86', 240, 168)
    result = jobs.run_blocking('build', project.directory, rom, project.output)
    if not result['ok']:
        raise RuntimeError(result)
    target = project.output.read_bytes()
    patch = bps.encode(source, target)
    if bps.apply(source, patch) != target:
        raise RuntimeError('Patch failed round trip')
    for name, data in [(f'{scenario}.gba', target), (f'{scenario}.bps', patch)]:
        (out / name).write_bytes(data)
        print(name, len(data), sha256(data).hexdigest())
