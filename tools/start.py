"""Build build/start.gba, the playable game, from the owner's three ZIPs in roms/."""
from hashlib import sha256

from atlas import HOME
from rom import Image, read_games, root
from army import add_army
from arrival import add_arrival
from art import Art
from casting import add_cast
from creatures import add_creatures
from drops import remove_gear
from earth import add_earth
from film import add_player, add_wish
from fishing import add_big_fish
from flare import add_solar_flare
from flying import add_flying, plain_sky
from frieza import add_frieza
from ginyu import add_squad
from gohan import FALL as GOHAN_FALLS, add_gohan
from heights import add_heights, namek_skies
from herbs import add_herbs
from homecoming import add_homecoming
from hospital import add_hospital
from house import fill_house
from journal import add_journal
from kaioken import add_kaioken
from levels import add_levels
from namek import add_namek
from north_road import add_north_road
from opening import add_opening
from otherworld import add_otherworld
from party import add_party
from ship import add_ship
from saiyans import add_saiyans
from saplings import add_saplings
from scouter import add_scouter
from second_run import add_second_run
from speed import add_speed_command
from spirit_bomb import add_spirit_bomb
from script import Text
from prologue import add_prologue
from river import RIVERBANKS
from story import add_story
from title import add_title
from tools.webfoot.formats import bps
from tournament import add_tournament
from truce import add_truce
from vegeta import FALL as VEGETA_FALLS, add_vegeta
from wise_man import add_wise_man
from worldmap import mark_earth


def build(games):
    image = Image(games['BG3E'])
    art, text = Art(image), Text(image)
    add_cast(art, games)
    add_levels(image, games['ALFE'])
    add_opening(image)
    add_arrival(image)
    add_prologue(image, text)
    add_story(image, text)
    add_wise_man(image, text, games['ALGE'])
    add_otherworld(image, text, games['ALGE'])
    add_saiyans(image, text, games['ALGE'])
    add_north_road(image, text, games['ALGE'])
    add_army(image, text, games['ALGE'])
    add_namek(image, text, games['ALGE'])
    add_saplings(image, text)
    add_squad(image, text, games['ALGE'])
    add_ship(image, text, games['ALGE'])
    add_frieza(image, text, games['ALGE'])
    add_homecoming(image, text)
    add_tournament(image, text)
    add_hospital(image, text)
    add_earth(image, text)
    add_speed_command(image)
    add_kaioken(image, art)
    add_vegeta(image, text, games['ALGE'])
    add_gohan(image, text, games['ALGE'])
    add_party(image, [VEGETA_FALLS, GOHAN_FALLS])
    add_solar_flare(image)
    add_spirit_bomb(image)
    add_heights(image, text)
    add_creatures(image, text)
    add_herbs(image, text, art)
    fill_house(image, text)
    add_big_fish(image, text)
    add_journal(image)
    add_scouter(image)
    skies = [plain_sky(image, text, key) for key in (HOME, *RIVERBANKS)]
    add_truce(image, add_flying(image, skies + namek_skies(image, text, games['ALGE'])))
    remove_gear(image)
    add_second_run(image, text)
    mark_earth(image)
    film_player = add_player(image)
    add_title(image, games['ALGE'], film_player)
    add_wish(image, games['ALGE'], film_player)
    art.save()
    text.save()
    print(f'{(len(image.data) - image.free) >> 10} KB free')
    return bytes(image.data)


if __name__ == '__main__':
    out = root / 'build'
    out.mkdir(exist_ok=True)
    games = read_games()
    target = build(games)
    patch = bps.encode(games['BG3E'], target)
    if bps.apply(games['BG3E'], patch) != target:
        raise SystemExit('BPS round trip failed')
    for suffix, data in (('gba', target), ('bps', patch)):
        (out / f'start.{suffix}').write_bytes(data)
        print(suffix, len(data), sha256(data).hexdigest())
