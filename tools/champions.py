"""Three stronger rivals for a Goku who has won the World Tournament once.

docs/TOURNAMENT.md has the plan. tools/tournament.py runs their rounds like its own. Each of them
fights as he does in the story.
"""
from cast import ANNOUNCER, FRIEZA, GINYU, VEGETA
from enemies import CHAMPION_TYPES, FRIEZA_TYPES, GINYU_TYPE, VEGETA_TYPE
from flags import BEAT_CHAMPIONS
from music import CHAMPION, DUEL, TYRANT
from places import tune
from script import SENZU_BEAN, Say, When, give_items, raise_flag, say, unset
from steps import goku, reward

PRIZE, BEANS = 8, 3  # Stat points and Senzu Beans, once.
CAPTAIN, PRINCE, EMPEROR = CHAMPION_TYPES
# Who, his enemy type, the song, how the announcer calls the round, and what is said before it.
ROUNDS = (
    (GINYU, CAPTAIN, CHAMPION,
     'First round! He has been posing in the corridor for an hour. King Yemma wants him back by '
     'midnight.', [
         say(ANNOUNCER, 'All the way from HFIL: the captain of the GINYU SQUAD!'),
         say(GINYU, 'One day off, and I spent half of it on my new entrance. It has TWO spins!'),
         goku('Go on, show me! I missed the last one.'),
         say(GINYU, 'Finally, somebody with taste! What a pity that I have to crush you.')]),
    (VEGETA, PRINCE, DUEL,
     'The semifinal! This one is alive, for a change. He says that he never signs anything, so I '
     'signed for him.', [
         say(ANNOUNCER, 'The semifinal! Son Goku against VEGETA, the prince of all Saiyans!'),
         goku('Vegeta! The wish brought you back, too! And you came to a tournament?'),
         say(VEGETA, 'I came for YOU, Kakarot. The ring and all these people are only in the way.'),
         goku("I've been waiting for this one!")]),
    (FRIEZA[3], EMPEROR, TYRANT,
     'The final! He told me to kneel when I say his name. I think I will.', [
         say(ANNOUNCER, 'And in the final, out of HFIL for one day... LORD FRIEZA! I will announce '
                        'this one from under my table!'),
         say(FRIEZA[3], 'They gave me a whole day, monkey. I only need five minutes.'),
         goku('Nobody in the seats gets hurt, Frieza. This is between you and me.'),
         say(FRIEZA[3], 'Of course. They may leave as soon as you are dead.')]))


def set_champions(image):
    """Their numbers. Moves and looks are those of the story."""
    tune(image, CAPTAIN, like=GINYU_TYPE, level=20, hp=850, experience=1500, strength=22,
         power=18, endurance=14)
    tune(image, PRINCE, like=VEGETA_TYPE, level=22, hp=900, experience=2500, strength=22,
         power=18, endurance=15)
    tune(image, EMPEROR, like=FRIEZA_TYPES[3], level=23, hp=850, experience=3500, strength=22,
         power=18, endurance=15)


# Vegeta stands beside Goku when it is over.
ENDING = [
    say(ANNOUNCER, 'Is it over? Can I come out? Then the champion of champions is SON GOKU!'),
    say(VEGETA, 'Frieza, beaten twice by a low-class Saiyan. Enjoy it. The next time, I will be '
                'the one in the final.'),
    goku("I hope so! That's the match I want to see!"),
    When(unset(BEAT_CHAMPIONS), raise_flag(BEAT_CHAMPIONS), *reward(PRIZE),
         say(ANNOUNCER, 'The prize money went into a new roof. But somebody left you a bag of '
                        'Senzu Beans!'),
         give_items(SENZU_BEAN, BEANS), Say(0, f'You got {BEANS} Senzu Beans!'))]
