"""The World Tournament, for a Goku who has finished the story.

docs/TOURNAMENT.md has the plan. The announcer in Pepper Town invites him, three old rivals wait in
the arena, and the one who wins may enter again. Nothing in the story depends on it: without the
call to add_tournament() in start.py the game is as it was.
"""
import champions
from atlas import (ANNOUNCERS_HOME, ARENA, COURTYARD, GROUNDS, HOME, INFIRMARY,
                   TOURNAMENT_LANDING, WAITING_ROOM)
from cast import (ANNOUNCER, BULMA, CHICHI, KRILLIN, NAPPA, PICCOLO, RADITZ, ROSHI, VEGETA, YAMCHA,
                  YOUNG_GOHAN)
from enemies import CYBORGS, NAPPA_TYPE, RADITZ_TYPE, TOURNAMENT_TYPES
from flags import (FREE, HEARD_OF_TOURNAMENT, MET_FRIENDS, PASSED_QUIZ, ROUNDS_TALKED, ROUNDS_WON,
                   STORY_OVER, STRONG_RIVALS, WON_TOURNAMENT)
from maps import door
from moves import Plan
from music import CHAMPION, TOURNAMENT
from north_road import ANNOUNCERS_SPOT, quiz
from places import Place, once, open_place, tune, until
from script import (DOWN, EQUAL, FANFARE, LEFT, PLAYER, RIGHT, UP, When, both, face,
                    first_choice, flag, heal, lower_flag, play_sound, raise_flag, say,
                    second_choice, travel, unset, wait)
from steps import goku, reward

# Buu's Fury has save pads on both maps already.
ARRIVAL, PADS = (232, 408), {TOURNAMENT_LANDING: (150, 332), WAITING_ROOM: (52, 292)}
BACK_INSIDE = 200, 96  # Where Goku stands in the waiting room after a round.
START, RIVAL, HOST = (296, 392), (400, 392), (348, 334)  # In the arena.
# The last words of the ending come first. Saves from before it had any lack both flags.
AFTER_ENDING = flag(MET_FRIENDS) + flag(FREE) + bytes([EQUAL])
PRIZE = 5  # Stat points, once.


# Who, his enemy type, the song, how the announcer calls the round, and what is said before it.
BROTHER, SEMIFINALIST, FINALIST = TOURNAMENT_TYPES
ROUNDS = (
    (RADITZ, BROTHER, TOURNAMENT,
     'First round! He is dead, but King Yemma gave him the day off. He says he is your brother!', [
         say(ANNOUNCER, 'Ladies and gentlemen, welcome! He has been to other worlds and back, '
                        'and today he is here: SON GOKU!'),
         say(RADITZ, 'One day out of HFIL, Kakarot, and I spend it on you. Be honored!'),
         goku('I am! But leave my son out of it this time, okay?')]),
    (NAPPA, SEMIFINALIST, TOURNAMENT,
     'The semifinal! He is dead as well, and he asked me how many people he may break. I said '
     'none.', [
         say(ANNOUNCER, 'The semifinal! Son Goku against NAPPA! Please stay in your seats!'),
         say(NAPPA, "Vegeta threw me away because of you! Now I'll pull off your arms!"),
         goku('You said that last time, too. Good luck!')]),
    (PICCOLO, FINALIST, CHAMPION,
     'The final! The other finalist calls himself Ma Junior. I had to sit down when I read that.',
     [say(ANNOUNCER, 'The FINAL! Son Goku against Ma Junior! Everybody in the first ten rows, '
                     'please move back twenty!'),
      goku('Piccolo! It IS you!'),
      say(PICCOLO, 'We have a match to finish, Goku. Last time I wanted the world. Today I only '
                   'want to win.'),
      goku("That's the best reason there is! Don't hold back!"),
      say(PICCOLO, 'I never planned to.')]))
ENDING = [
    say(ANNOUNCER, "He's down! It's over! The champion of the World Tournament is SON GOKU!"),
    say(PICCOLO, 'Hmph. You are still ahead of me. Not by much.'),
    goku('That was great! Again next year?'),
    say(PICCOLO, 'Count on it.'),
    When(unset(WON_TOURNAMENT), raise_flag(WON_TOURNAMENT), *reward(PRIZE),
         say(ANNOUNCER, 'And here is the prize money!'),
         goku("Chi-Chi is going to be so happy. I'd better not lose it on the way."),
         say(ANNOUNCER, 'By the way, some much stronger fighters have called. Ask me when you '
                        'come back!'))]


def turn(n):
    """Whether round n is the next one."""
    return both(flag(ROUNDS_WON[n-1]), unset(ROUNDS_WON[n])) if n else unset(ROUNDS_WON[0])


def start_over():
    """Lower the flags of the rounds, so that another tournament can begin."""
    return b''.join(map(lower_flag, (*ROUNDS_TALKED, *ROUNDS_WON)))


def set_fighters(image):
    """Old rivals keep their moves from the story, with new numbers."""
    tune(image, BROTHER, like=RADITZ_TYPE, level=16, hp=500, experience=400, strength=20, power=12,
         endurance=11)
    tune(image, SEMIFINALIST, like=NAPPA_TYPE, level=17, hp=700, experience=600, strength=21,
         power=14, endurance=12)
    tune(image, FINALIST, like=CYBORGS, level=18, hp=1000, experience=1500, strength=23,
         power=19, endurance=13)
    Plan(image, FINALIST).fire(shots=2, charge=30, pause=10)


def invite(image, text):
    """Chi-Chi passes on the news, and the announcer takes Goku along."""
    home = Place(image, text, HOME)
    home.scene([
        say(CHICHI, 'Goku! That man with the microphone was on the phone. There is going to be '
                    'another World Tournament!'),
        goku('Really? When? Where? Is there food?'),
        say(CHICHI, 'Ask him yourself. He lives in Pepper Town, next to the café. And bring home '
                    'the prize money!'),
        raise_flag(HEARD_OF_TOURNAMENT)],
        both(flag(STORY_OVER), unset(HEARD_OF_TOURNAMENT), AFTER_ENDING))
    home.save()
    room = Place(image, text, ANNOUNCERS_HOME)
    room.people = []
    room.person(ANNOUNCER, ANNOUNCERS_SPOT, quiz(), when=until(STORY_OVER))
    room.person(ANNOUNCER, ANNOUNCERS_SPOT, when=once(STORY_OVER), steps=[
        raise_flag(HEARD_OF_TOURNAMENT),
        When(unset(WON_TOURNAMENT),
             say(ANNOUNCER, 'Son Goku, just in time! The World Tournament is back, and it is not '
                            'the same without you!'),
             say(ANNOUNCER, 'Some of your old rivals have signed up. They are dead, but a Mr. '
                            'Yemma called and gave them the day off!')),
        When(flag(WON_TOURNAMENT),
             say(ANNOUNCER, 'The champion! The crowd keeps asking for you. We could do it all '
                            'over again!')),
        say(ANNOUNCER, 'My plane is outside. Shall we?\n- Let\'s go!\n- Not today.'),
        When(first_choice(), travel(TOURNAMENT_LANDING, *ARRIVAL)),
        When(second_choice(), When(unset(PASSED_QUIZ), *quiz()))])
    room.save()


def open_grounds(image, text):
    """The way from the plane to the arena, with friends and free food."""
    landing = open_place(image, text, TOURNAMENT_LANDING)
    landing.person(BULMA, (296, 408), [
        say(BULMA, 'I flew in with everybody. Go through the gate, past the stalls and into the '
                   'hall. When you want to leave, take the blue pad.')])
    landing.save()
    grounds = open_place(image, text, GROUNDS)
    grounds.add_exit(door((0, 777, 480, 800), DOWN, TOURNAMENT_LANDING, (232, 32)))
    grounds.person(ROSHI, (280, 420), [
        say(ROSHI, 'I would enter myself, but somebody has to keep an eye on the, uh, spectators.')
        ])
    grounds.desk([
        goku("'Free food for fighters.' I love this place!"),
        heal() + play_sound(FANFARE),
        goku('Ahh! ...Uh, sorry. Was that for everybody?')], (233, 577, 320, 592))
    grounds.desk([goku('Little dolls of all the old champions. Hey, that one has my hair!')],
                 (145, 457, 232, 472))
    grounds.desk([goku('They have twelve kinds of juice. I could try one of each...')],
                 (145, 697, 232, 712))
    grounds.save()
    courtyard = open_place(image, text, COURTYARD)
    # Nobody can walk as far as the original's way into the hall.
    courtyard.close_exits_to(INFIRMARY)
    courtyard.add_exit(door((216, 57, 249, 72), UP, INFIRMARY, (388, 128)))
    courtyard.person(CHICHI, (160, 170), [
        say(CHICHI, 'Win this one, Goku. The roof leaks, and Gohan needs new books.')])
    courtyard.person(YOUNG_GOHAN, (300, 170), [
        When(unset(WON_TOURNAMENT),
             say(YOUNG_GOHAN, "I'll cheer for you, Dad! Somebody else I know is fighting too, but "
                              'he made me promise not to tell.')),
        When(flag(WON_TOURNAMENT),
             say(YOUNG_GOHAN, "You're the champion, Dad! Don't tell Piccolo, but last time I "
                              'cheered for both of you.'))])
    courtyard.save()
    infirmary = open_place(image, text, INFIRMARY)
    # Both of its ways out would leave him inside a wall.
    infirmary.close_exits()
    infirmary.add_exit(door((32, 144, 72, 153), DOWN, WAITING_ROOM, (356, 80)))
    infirmary.add_exit(door((376, 144, 409, 153), DOWN, COURTYARD, (232, 84)))
    infirmary.desk([goku('A nap before a fight never hurts.'), heal() + play_sound(FANFARE)],
                   (0, 60, 480, 110))
    infirmary.save()


def open_waiting_room(image, text):
    room = open_place(image, text, WAITING_ROOM)
    room.close_exits()  # Rounds begin when the announcer calls them.
    room.add_exit(door((344, 57, 376, 72), UP, INFIRMARY, (48, 128)))
    room.person(ANNOUNCER, (200, 72), [
        When(both(flag(WON_TOURNAMENT), unset(ROUNDS_WON[0])),
             say(ANNOUNCER, 'Who would you like to fight this time, champion?\n'
                            '- The usual three.\n- Somebody stronger!'),
             When(first_choice(), lower_flag(STRONG_RIVALS)),
             When(second_choice(), raise_flag(STRONG_RIVALS))),
        *(When(both(chosen, turn(n)), say(ANNOUNCER, rounds[n][3]))
          for chosen, rounds in ((unset(STRONG_RIVALS), ROUNDS),
                                 (flag(STRONG_RIVALS), champions.ROUNDS)) for n in range(3)),
        say(ANNOUNCER, 'If you lose, you start again from your last save, so use the pad in the '
                       "corner. Ready?\n- Ready!\n- Not yet."),
        When(first_choice(), heal() + travel(ARENA, *START)),
        When(both(second_choice(), flag(WON_TOURNAMENT), flag(ROUNDS_WON[0])),
             say(ANNOUNCER, 'Shall I keep your place, or do you want to start over?\n'
                            '- Keep my place.\n- Start over.'),
             When(second_choice(), start_over(), say(ANNOUNCER, 'Then ask me again when you know '
                                                                'who you want to fight!')),
             When(first_choice(), say(ANNOUNCER, 'Take your time!'))),
        ])
    room.person(KRILLIN, (296, 120), [
        When(flag(STRONG_RIVALS),
             say(KRILLIN, 'Goku, that was FRIEZA back there! He blew me up! I only came to watch, '
                          'all right?')),
        When(both(unset(STRONG_RIVALS), unset(ROUNDS_WON[1])),
             say(KRILLIN, 'I drew Nappa in the first round. He remembered me. One moment he was '
                          'laughing, and then I was lying in the grass.')),
        When(both(unset(STRONG_RIVALS), flag(ROUNDS_WON[1])),
             say(KRILLIN, 'You got Nappa! For the final you had better rest first. I have a '
                          'bad feeling about that guy.'))])
    room.person(YAMCHA, (328, 200), [
        say(YAMCHA, "This time I'm only watching. I have never made it past the first round, and "
                    'my hair looks great today.')])
    room.save()


def win_round(n):
    return raise_flag(ROUNDS_WON[n]) + wait(60) + (
        heal() + travel(WAITING_ROOM, *BACK_INSIDE) if n < 2 else travel(ARENA, *START))


def open_arena(image, text):
    arena = open_place(image, text, ARENA)
    arena.close_exits()
    arena.person(ANNOUNCER, HOST)
    for chosen, rounds, last, ending in (
            (unset(STRONG_RIVALS), ROUNDS, PICCOLO, ENDING),
            (flag(STRONG_RIVALS), champions.ROUNDS, VEGETA, champions.ENDING)):
        for n, (who, kind, song, _, words) in enumerate(rounds):
            arena.talk_first(kind, who, RIVAL, both(chosen, turn(n)), ROUNDS_TALKED[n], [
                face(PLAYER, RIGHT) + face(ANNOUNCER, DOWN) + face(who, LEFT) + wait(30),
                *words], (ARENA, *START), song, win_round(n))
        won = both(chosen, flag(ROUNDS_WON[2]))
        arena.person(last, RIVAL, when=won)
        arena.scene([
            play_sound(FANFARE) + face(PLAYER, RIGHT) + face(last, LEFT) + wait(40), *ending,
            start_over() + heal() + travel(TOURNAMENT_LANDING, *ARRIVAL)], won)
    arena.save()


def add_tournament(image, text):
    set_fighters(image)
    champions.set_champions(image)
    invite(image, text)
    open_grounds(image, text)
    open_waiting_room(image, text)
    open_arena(image, text)
