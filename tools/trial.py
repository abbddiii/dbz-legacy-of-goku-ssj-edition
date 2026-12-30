"""Build build/trial.gba, a practice fight off Snake Way, in a temporary Postboy project."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from rom import read_games, root
from tools.creator.model import jobs
from tools.creator.model.maps import MapStudio
from tools.creator.model.project import CreatorProject
from tools.webfoot import events
from tools.webfoot.formats import bps, map_collision

SNAKE_WAY = 'map:0033'


def add_room(project, maps):
    room = maps.create('practice', SNAKE_WAY)
    maps.remove_door(room, 'game:0')
    maps.add_door(SNAKE_WAY, (296, 152, 312, 216), room, (144, 176))
    maps.add_door(room, (256, 136, 276, 216), SNAKE_WAY, (200, 168))
    maps.set_collision(room, map_collision.with_cells(
        maps.collision(room), [(35, y) for y in range(19, 26)], False))
    events.write_document(project.directory, {'evt-1': events.Event('Coach', steps=(
        ('say', 0, 'One round. Keep moving!'), ('say', 0, 'Head right to leave.')))})
    donor = maps.character_choices()[0]
    coach = maps.add_character(room, donor.donor_map, donor.donor_slot, 184, 160)
    maps.set_says(room, coach, 'evt-1')
    maps.add_enemy(room, 'enemy:86', 240, 168)


if __name__ == '__main__':
    source = read_games()['BG3E']
    out = root / 'build'
    out.mkdir(exist_ok=True)
    (root / 'local').mkdir(exist_ok=True)
    with TemporaryDirectory(dir=root / 'local') as temp:
        rom = Path(temp) / 'base.gba'
        rom.write_bytes(source)
        project = CreatorProject.create(rom, Path(temp) / 'Trial', 'Trial')
        add_room(project, MapStudio(project.directory, rom))
        result = jobs.run_blocking('build', project.directory, rom, project.output)
        if not result['ok']:
            raise RuntimeError(result)
        target = project.output.read_bytes()
    patch = bps.encode(source, target)
    if bps.apply(source, patch) != target:
        raise RuntimeError('BPS round trip failed')
    for suffix, data in (('gba', target), ('bps', patch)):
        (out / f'trial.{suffix}').write_bytes(data)
        print(suffix, len(data), sha256(data).hexdigest())
