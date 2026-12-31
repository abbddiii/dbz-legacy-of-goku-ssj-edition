"""Fight Namek's animals and get the artifacts outside the temple. check_namek.py calls this."""
import cast
import flags
from check_heights import fly
from check_otherworld import report
from creatures import OUTSIDE
from emulator import check
from player import EXPERIENCE

LEDGES = {'ridge': (0, 0, 776, 184), 'plateau': (784, 0, 960, 320)}


def clear_ledge(p, name):
    """Beat every animal on the ledge where Goku landed."""
    left, top, right, bottom = LEDGES[name]

    def fight(_):
        end = p.e.frame + 9000
        while p.health() > 0 and p.e.frame < end:
            near = [(x, y) for who in (cast.NAMEK_PTERODACTYL, cast.DINOSAUR, cast.SMALL_DINOSAUR)
                    for x, y in p.find(who, standing=True)
                    if left <= x < right and top <= y < bottom]
            if not near:
                return True
            before = p.e.word(EXPERIENCE)
            p.attack(near)
            if p.e.word(EXPERIENCE) > before:
                p.e.run(60)
                p.free()  # He may have reached a new level.
        return False

    p.repeat(f'Goku can beat the animals on the {name}', 6, fight)


def take(p, n):
    p.talk(cast.ARTIFACTS[n], lambda: p.flag(flags.FOUND_ARTIFACTS[n]))
    p.e.run(150)
    p.free()
    check('the artifact is his, and gone from there', not p.find(cast.ARTIFACTS[n]))


def outside_temple(p):
    """From the pad outside the temple to both artifacts and back."""
    pad = p.e.position()
    check('nobody walks to the artifacts', not any(p.route(*spot) for spot, _ in OUTSIDE))
    fly(p, (pad[0], 120), (300, 90))
    p.e.capture('creatures-ridge')
    clear_ledge(p, 'ridge')
    take(p, 0)
    print('With the red artifact:', report(p))
    fly(p, (300, 60), (300, 84), (856, 84))
    p.e.capture('creatures-plateau')
    clear_ledge(p, 'plateau')
    take(p, 1)
    print('With the green artifact:', report(p))
    fly(p, (pad[0], 84), (pad[0], pad[1] + 16))
