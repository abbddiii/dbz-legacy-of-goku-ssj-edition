"""Watch the opening film and the title in headless mGBA. Captures go to local/title-*.png."""
from struct import unpack

from emulator import A, B, DOWN, START, UP, Emulator, check, read_build
from film import DISPLAY

SCREEN_MODE, PICTURES, PACE = 0x04000000, 269, 7
TITLE = 0x0200  # What the screen's register holds during the title.


def mode(e):
    return unpack('<H', e.read(SCREEN_MODE, 2))[0]


def wait_for(e, wanted, limit):
    for n in range(limit):
        e.run(1)  # First, because some cores name the memory only once the game runs.
        if mode(e) == wanted:
            return n
    raise SystemExit(f'FAIL the screen never got to {wanted:#x}')


def watch(e):
    wait_for(e, DISPLAY, 1200)
    images, frames = set(), 0
    while mode(e) == DISPLAY:
        if frames % 400 == 200:
            e.capture(f'title-film{frames//400}')
        images.add(e.image)
        e.run(1)
        frames += 1
    # Unpacking a picture can cost a frame that the film doesn't count.
    check('the film runs to its end',
          -2*PACE < frames - PICTURES*PACE < PICTURES + 2*PACE, f'{frames} frames')
    check('its pictures move', len(images) > PICTURES*9//10, len(images))
    wait_for(e, TITLE, 60)
    e.run(60)
    e.capture('title')


def leaf_through(e):
    """Open the pages of the title's menu and come back."""
    for name, keys in (('options', (DOWN, A)), ('back', (B,)), ('players', (UP, A))):
        for key in keys:
            e.tap(key, 40)
        e.capture(f'title-{name}')


def skip(e):
    wait_for(e, DISPLAY, 1200)
    e.run(100)
    e.run(5, START)
    check('a button ends the film', wait_for(e, TITLE, 30) < 30)


if __name__ == '__main__':
    core, raw = read_build()
    e = Emulator(core, raw)
    watch(e)
    leaf_through(e)
    skip(Emulator(core, raw))
    print('Review local/title*.png')
