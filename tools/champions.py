"""Three stronger rivals for a Goku who has won the World Tournament once.

docs/TOURNAMENT.md has the plan. tools/tournament.py runs their rounds like its own. Each of them
fights the way Buu's Fury made him fight.
"""
from cast import ANNOUNCER, BROLY, JANEMBA, PIKKON
from enemies import BROLY_TYPE, JANEMBA_TYPE, PIKKON_TYPE
from flags import BEAT_CHAMPIONS
from music import DUEL, MONSTER, TYRANT
from places import tune
from script import SENZU_BEAN, Say, When, give_items, raise_flag, say, unset
from steps import goku, reward

PRIZE, BEANS = 8, 3  # Stat points and Senzu Beans, once.
# Who, his enemy type, the song, how the announcer calls the round, and what is said before it.
ROUNDS = (
    (PIKKON, PIKKON_TYPE, DUEL,
     'First round! Your rival is dead, and only has the day off. Please have him back by '
     'midnight.', [
         say(ANNOUNCER, 'All the way from the Other World: PIKKON! He asks you to keep your '
                        'flowers. He is fine.'),
         say(PIKKON, 'King Kai never stops talking about you. I want to see if any of it is true.'),
         goku('He talks about me? What does he say?'),
         say(PIKKON, 'That you eat too much. Show me the rest.')]),
    (BROLY, BROLY_TYPE, MONSTER,
     'The semifinal! He fell out of the sky an hour ago. I put him on the list, because nobody '
     'dared to tell him to leave.', [
         say(ANNOUNCER, "This is BROLY! If you sit in the first ten rows, you don't anymore!"),
         say(BROLY, 'KAKAROT...!'),
         goku('You know that name? Then you are a Saiyan too!'),
         say(BROLY, 'KAKAROOOT!'),
         goku('I guess we can talk afterwards.')]),
    (JANEMBA, JANEMBA_TYPE, TYRANT,
     'The final! For his address he wrote HFIL, and the pen melted.', [
         say(ANNOUNCER, 'And in the final... JANEMBA! I will announce this one from under my '
                        'table!'),
         Say(JANEMBA.portrait, 'Heh heh heh heh...'),
         goku('What an evil power! King Yemma must be missing somebody.'),
         goku("You're going back where you came from. But first, let's fight!")]))


def set_champions(image):
    """Set their numbers. Broly and Janemba have stronger moves, so they need less strength."""
    tune(image, PIKKON_TYPE, level=20, hp=1200, experience=1500, strength=27, power=20,
         endurance=14)
    tune(image, BROLY_TYPE, level=22, hp=700, experience=2500, strength=14, power=12, endurance=16)
    tune(image, JANEMBA_TYPE, level=23, hp=850, experience=3500, strength=18, power=14,
         endurance=16)


# Pikkon stands beside Goku again when it is over.
ENDING = [
    say(ANNOUNCER, 'Is it over? Can I come out? Then the champion of champions is SON GOKU!'),
    say(PIKKON, 'I will take that one back to HFIL. King Kai was right about you. All of it.'),
    goku('Thanks, Pikkon! Come back when you have another day off!'),
    When(unset(BEAT_CHAMPIONS), raise_flag(BEAT_CHAMPIONS), *reward(PRIZE),
         say(ANNOUNCER, 'The prize money went into a new roof. But somebody left you a bag of '
                        'Senzu Beans!'),
         give_items(SENZU_BEAN, BEANS), Say(0, f'You got {BEANS} Senzu Beans!'))]
