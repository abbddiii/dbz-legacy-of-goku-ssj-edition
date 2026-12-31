"""See that the Scouter's list names the right people in saves from every build that went out.

tools/check_namek.py calls this at the computer in Capsule Corporation's lab, on the way through
the story. Captures go to local/scouter-*.png for visual review.
"""
import cast
import scanned
from emulator import A, B, L, LEFT, SELECT, UP, check
from namek import COMPUTER
from scouter import ENTRIES

LIST_CLASS, LIST_SIZE = 0x0804A950, 0x3B4  # The open list, with a count and the rows from +0x10.
WORK_RAM = 0x02000000, 0x40000
LOOKS = [(look.sprite, kind) for _, _, people in ENTRIES for look, kind in people]
BYTES = 29
# Their places moved when pull request 91 went out, except Goku's.
SOME = [(115, -2), (311, -1), (319, 70), (346, -1), (357, 102), (384, 87), (18, -1)]


def open_list(p):
    """The looks that the lab's computer lists."""
    start, (left, _, right, bottom) = p.e.position(), COMPUTER
    p.go((left + right)//2, bottom - 4)
    p.e.run(20, UP)
    p.e.tap(A, 150)
    p.e.capture('scouter-list')
    memory = p.e.read(*WORK_RAM)
    found = [LOOKS[int.from_bytes(memory[at + 0x14 + 4*n:][:4], 'little')]
             for at in range(0, len(memory) - LIST_SIZE, 4)
             if memory[at:at+4] == LIST_CLASS.to_bytes(4, 'little')
             for n in range(int.from_bytes(memory[at + 0x10:][:4], 'little'))]
    p.e.tap(B, 60)
    p.e.tap(B, 90)
    p.go(*start)
    return found


def scan_brief(p):
    """Scan Dr. Brief, who stands to the left of Goku. The aim starts at Goku."""
    distance = p.e.position()[0] - p.find(cast.BRIEF)[0][0]
    p.e.tap(SELECT, 60)
    p.e.tap(L, 60)
    p.e.run(distance//2, LEFT)  # It moves two pixels a frame.
    p.e.run(10)
    p.e.tap(A, 60)
    p.e.capture('scouter-brief')
    for _ in range(3):
        p.e.tap(B, 60)


def set_save(p, order, looks, skills):
    """Make it look as if an earlier build had saved these looks as scanned, in its own order."""
    bits = sum(1 << order.index(look) for look in looks)
    p.e.write(scanned.BITS, bits.to_bytes(BYTES, 'little'))
    p.e.write(scanned.VEGETAS_SKILLS, skills)


def check_scouter(p):
    count = scanned.RELEASED[0]
    shifted = [scanned.SAVED[bit] for bit in scanned.shifted_order()]
    for name, order, skills in (
            ('before pull request 91', scanned.SAVED[:count - len(scanned.SHIFTED)], bytes((4, 7))),
            ('from pull request 91', shifted, scanned.HIS_SKILLS)):
        set_save(p, order, SOME, skills)
        listed = open_list(p)
        check(f'the Scouter knows who was scanned in a save {name}', listed == SOME, listed)
        scan_brief(p)
        listed = open_list(p)
        check('and adds Dr. Brief to them', listed == [
            look for look in LOOKS if look in (*SOME, (cast.BRIEF.sprite, -1))], listed)
