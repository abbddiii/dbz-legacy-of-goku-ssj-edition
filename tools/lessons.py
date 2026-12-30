"""Tell a first-time player about the controls, each when it is first needed."""
from cast import GOKU
from places import Place
from script import Say, raise_flag, say, unset

LEARNED_TO_FIGHT, LEARNED_TO_FLY = 371, 396  # Save flags from the range of the side quests.
# The step of the level-up message that counts the stat points. It names its text at the end.
POINTS_TEXT, OLD_POINTS_TEXT = 0x77C6CC, '801f0004'


def key(name):
    """A button's name in the color the game gives to buttons."""
    return f'\x08\x07{name}\x08\x02'


FIRST_STEPS = [
    Say(0, f'Press {key("A")} to talk to people and to pick things up. Tap the '
           f'{key("+Control Pad")} twice to run.'),
    Say(0, f'Press {key("START")} to open the menu. The journal there says what to do next.'),
    Say(0, f'Press {key("SELECT")} to see a map. Then press {key("L")} to scan the people around '
           'you.')]
SAVING = (f'See that round plate to the southeast? Stand on it and press {key("A")} to save your '
          'game and heal.')
BAG = f'Press {key("START")}, then {key("R")}, to find it in your bag.'


def teach_fighting(image, text, place):
    """Explain blows, blocking and energy before the first enemies of the game."""
    clearing = Place(image, text, place)
    clearing.scene([
        Say(0, f'Bandits live in these woods! Press {key("A")} to punch and kick. Hold '
               f'{key("R")} to block, which stops most of the harm.'),
        Say(0, f'Press {key("B")} to throw a ball of energy. It uses the lower bar, which slowly '
               'refills. The upper bar is health.'),
        raise_flag(LEARNED_TO_FIGHT)], unset(LEARNED_TO_FIGHT))
    clearing.save()


def flying_lesson(words):
    """Explain flying after something Goku says about it."""
    return [
        say(GOKU, words),
        Say(0, f'Tap {key("R")} twice to take off, and once to land on open ground. Each '
               'flight starts with full energy, and moving uses it up. If it runs out over water, '
               'Goku turns back.'),
        raise_flag(LEARNED_TO_FLY)]


def explain_points(image, text):
    """Say how to spend stat points each time Goku reaches a level."""
    message = text.handle(f'%s has %d stat points. Press {key("START")}, then {key("A")}, to '
                          'spend them.')
    image.swap(POINTS_TEXT, OLD_POINTS_TEXT, message.to_bytes(4, 'little').hex())
