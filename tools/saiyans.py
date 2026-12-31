"""The arrival of Nappa and Vegeta, following The Legacy of Goku.

Goku crosses the wastelands to his friends and fights on the original's own battlefield. A flag
marks each step, and the battlefield loads again whenever its people have to change.
"""
from art import BLAST
from atlas import BATTLEFIELD, CAMP, INFIRMARY, ORIGINALS, WASTELAND_PATH, WASTES
from cast import (CLASH, FALLEN_NAPPA, FALLEN_VEGETA, GOHAN_APE, GOKU, GREAT_APE, HERB, KING_KAI,
                  KRILLIN, NAPPA, SAIBAMAN, VEGETA, YAJIROBE, YOUNG_GOHAN)
from drawings import AT_GOKU, AT_VEGETA, FIRED, MIDDLE, NEAR
from enemies import APE_TYPE, BANDITS, CYBORGS, DESTROYERS, NAPPA_TYPE, SAIBAMAN_TYPE, VEGETA_TYPE
from flags import (APE_BEATEN, APE_TALKED, ATE_WASTES_HERB, BEAMS_MET, CHALLENGED, FELT_GOHAN,
                   FOUND_SAIYANS, GOHAN_BACK, GOHAN_CHANGED, KAI_CALLED, MET_BRIEF, NAPPA_BEATEN,
                   NAPPA_DEAD, PICCOLO_DEAD, SAW_SAIBAMEN, SAW_TIEN, SAW_YAMCHA, SPARED, TAIL_CUT,
                   VEGETA_BEATEN, VEGETA_GONE)
from log1 import read_map
from maps import door, keep_in_reach, replace_map
from moves import DESTROYER, Plan
from music import BRAWL, DANGER, DUEL, MONSTER
from hospital import BESIDE_BED
from places import once, open_place, tune, until
from script import (DOWN, FANFARE, HEAVY_BLOW, LEFT, PLAYER, RIGHT, ROAR, ROAR_END,
                    UP, When, blast, both, face, first_choice, flag, heal, play_music,
                    play_sound, pose, raise_flag, say, stop_sound, travel, unset, vanish, wait,
                    walk)

SAIBAMEN_AT = {WASTELAND_PATH[0]: [(170, 330), (180, 220), (130, 110)],
               WASTELAND_PATH[1]: [(200, 130), (330, 150), (470, 160)],
               WASTELAND_PATH[2]: [(140, 300), (250, 330), (330, 110)],
               WASTELAND_PATH[3]: [(200, 200), (330, 330), (110, 170)]}

# Where everyone stands for the fights, on open ground.
GOKU_FIRES, VEGETA_FIRES = (232, 344), (340, 344)
CLASH_AT = (260, 345), (324, 345)
START, RIVAL = (256, 312), (336, 296)
FRIENDS = {KRILLIN: (72, 520), YOUNG_GOHAN: (96, 480)}
# What they say while Goku faces Nappa, before he faces Vegeta and at the end.
HINTS = {KRILLIN: ("Be careful! He's even stronger than he looks.",
                   "There's a healing pad just west of here. Use it before you face Vegeta.",
                   "Let's go home."),
         YOUNG_GOHAN: ("Mr. Piccolo hit him as hard as he could, and he just laughed!",
                       "That one never even got up to fight, Dad. He's a lot stronger.",
                       "I'm tired, Daddy. Can we go home?")}
# Once Vegeta's tail is cut.
KRILLIN_CLOSE, GOHAN_CLOSE, APE_HITS = (244, 270), (288, 266), (300, 296)


def set_enemies(image):
    tune(image, SAIBAMAN_TYPE, like=BANDITS, level=5, hp=50, experience=60, strength=10,
         power=0, endurance=6)
    tune(image, NAPPA_TYPE, like=CYBORGS, level=9, hp=370, experience=400, strength=17,
         power=11, endurance=8)
    Plan(image, NAPPA_TYPE).fire(shots=2, charge=30, pause=30)
    tune(image, VEGETA_TYPE, like=CYBORGS, level=11, hp=400, experience=600, strength=17,
         power=14, endurance=10)
    Plan(image, VEGETA_TYPE).fire(shots=3, charge=30, pause=14)
    tune(image, APE_TYPE, like=DESTROYERS, level=13, hp=600, experience=900, strength=26,
         power=14, endurance=10)
    Plan(image, APE_TYPE, DESTROYER).hunt()


# What Goku says as he comes to each map: a flag, where he walks first and his words. He stops in
# the upper half of the screen, clear of the words, and too far off for a Saibaman to come.
REMARKS = {
    WASTELAND_PATH[0]: (SAW_SAIBAMEN, (120, 380), [
        'What are those green things? They look like angry vegetables!',
        'They stand between me and Gohan. Sorry, guys, no time to play!']),
    WASTELAND_PATH[1]: (SAW_YAMCHA, (110, 130), [
        "Yamcha's power ended right around here... One of them must have blown himself up with "
        'him.',
        "You held them off this long, Yamcha. I'll do the rest."]),
    WASTELAND_PATH[2]: (SAW_TIEN, (60, 300), [
        'The ground is torn wide open. Only Tien hits that hard. He used up all he had...',
        "And Chiaotzu was right beside him. Rest easy, you two. I won't let it be for nothing."]),
    WASTELAND_PATH[3]: (FELT_GOHAN, (204, 376), [
        "I can feel Gohan now! He's scared, but he isn't running. Just a little longer, son!"])}


def fill_path(image, text):
    landing = open_place(image, text, WASTES)
    landing.scene([
        face(PLAYER, DOWN) + wait(30),
        say(GOKU, "Piccolo's power... It's gone. So are Tien's, Yamcha's and Chiaotzu's."),
        face(PLAYER, UP),
        say(GOKU, 'Gohan and Krillin are still fighting, north of here. Hold on!'),
        raise_flag(PICCOLO_DEAD)], until(PICCOLO_DEAD))
    catch_up(landing)
    landing.save()
    for key, spots in SAIBAMEN_AT.items():
        place = open_place(image, text, key)
        for spot in spots:
            place.enemy(SAIBAMAN_TYPE, SAIBAMAN, spot)
        said, stop, words = REMARKS[key]
        place.scene([walk(PLAYER, *stop), *(say(GOKU, line) for line in words),
                     raise_flag(said)], until(said))
        if key == WASTELAND_PATH[2]:  # Halfway between the save pads.
            place.person(HERB, (240, 128), when=until(ATE_WASTES_HERB), steps=[
                play_sound(FANFARE), say(GOKU, 'A healing herb, way out here? Lucky me!'),
                heal(), raise_flag(ATE_WASTES_HERB) + vanish(HERB)])
        place.save()
    camp = open_place(image, text, CAMP)
    camp.reroute(BATTLEFIELD, BATTLEFIELD, (28, 476))
    camp.scene([
        wait(30), say(KING_KAI, "Goku! It's King Kai! Can you hear me?"),
        say(GOKU, 'Loud and clear, King Kai!'),
        say(KING_KAI, "Then hurry! Your friends can't hold out much longer, and the whole Earth is "
                      'in danger!'),
        say(GOKU, "I'm almost there. Hang on, guys!"),
        raise_flag(KAI_CALLED)], both(unset(KAI_CALLED), unset(FOUND_SAIYANS)))
    catch_up(camp)
    camp.save()


def catch_up(place):
    """Send Goku on to the hospital. In older saves the story ended with him on the battlefield."""
    place.scene([
        say(GOKU, 'Krillin and Gohan are on their way... to Namek... Ow. Everything hurts.'),
        travel(INFIRMARY, *BESIDE_BED)], both(flag(VEGETA_GONE), unset(MET_BRIEF)))


def meet_nappa(field):
    """Goku arrives, and Nappa fights him."""
    arriving = unset(FOUND_SAIYANS)
    field.person(NAPPA, RIVAL, when=until(FOUND_SAIYANS))
    field.scene([
        walk(PLAYER, 72, 456) + walk(PLAYER, 160, 400) + face(YOUNG_GOHAN, DOWN),
        say(YOUNG_GOHAN, 'DADDY!'),
        say(KRILLIN, "Goku! They're monsters. Piccolo stepped in front of Gohan, and..."),
        say(GOKU, "I know. You both did great. I'll take it from here."),
        walk(PLAYER, *START) + face(PLAYER, RIGHT) + face(NAPPA, LEFT) + face(VEGETA, DOWN),
        say(VEGETA, 'So this is Kakarot. Nappa, what does the scouter say?'),
        say(NAPPA, "Who cares? I'll pull off his arms and we'll count what's left!"),
        say(GOKU, 'You hurt my friends. I hope you can take it as well as you give it.'),
        raise_flag(FOUND_SAIYANS) + travel(BATTLEFIELD, *START)], arriving)
    fighting = both(flag(FOUND_SAIYANS), unset(NAPPA_BEATEN))
    field.scene([play_music(BRAWL)], fighting)
    field.enemy(NAPPA_TYPE, NAPPA, RIVAL, fighting,
                defeated=raise_flag(NAPPA_BEATEN) + wait(60) + travel(BATTLEFIELD, *START))


def lose_nappa(field):
    beaten = both(flag(NAPPA_BEATEN), unset(NAPPA_DEAD))
    field.person(FALLEN_NAPPA, RIVAL, when=beaten)
    field.scene([
        face(PLAYER, RIGHT) + wait(30),
        say(NAPPA, "Vegeta... I can't move... Help me up..."),
        walk(VEGETA, 336, 264) + face(VEGETA, DOWN),
        say(VEGETA, 'A Saiyan who cannot fight is of no use to me. Goodbye, Nappa.'),
        say(NAPPA, 'Vegeta! NO!'),
        blast(wait(40)),
        raise_flag(NAPPA_DEAD) + travel(BATTLEFIELD, *START)], beaten)


def fight_vegeta(field):
    waiting = both(flag(NAPPA_DEAD), unset(CHALLENGED))
    field.person(VEGETA, RIVAL, when=waiting, steps=[
        say(VEGETA, 'I am the prince of all Saiyans.'),
        say(VEGETA, 'You should kneel while you still can.\n'
                    "- Let's settle this.\n- Not yet."),
        When(first_choice(),
             say(KRILLIN, "Goku, catch! It's the last bean Korin gave us!"),
             heal(),
             say(GOKU, "Thanks! Vegeta, I'm just a guy from Earth. And you can't have it."),
             raise_flag(CHALLENGED) + travel(BATTLEFIELD, *START)),
        When(unset(CHALLENGED), say(VEGETA, 'Take your time. It will not help you.'))])
    fighting = both(flag(CHALLENGED), unset(VEGETA_BEATEN))
    field.scene([play_music(DUEL)], fighting)
    field.enemy(VEGETA_TYPE, VEGETA, RIVAL, fighting,
                defeated=raise_flag(VEGETA_BEATEN) + wait(60) + travel(BATTLEFIELD, *START))


def show(beams):
    return b''.join(pose(half, beams) for half in CLASH)


def push(beams, times):
    """Show the beams in one of their poses while Goku and Vegeta fire again and again."""
    return show(beams) + times*(
        pose(PLAYER, BLAST) + pose(VEGETA, BLAST) + wait(20))


def meet_beams(field):
    """Vegeta would rather blow up the planet than lose, and Goku pushes his attack back."""
    # Older saves may be past this scene without its flag.
    firing = both(flag(VEGETA_BEATEN), unset(BEAMS_MET), unset(APE_BEATEN))
    field.person(VEGETA, RIVAL, when=firing)
    for half, spot in zip(CLASH, CLASH_AT):
        field.person(half, spot, when=firing)
    field.scene([
        play_music(DANGER) + face(PLAYER, RIGHT) + face(VEGETA, LEFT),
        say(VEGETA, "Fine then! If I can't have this world, nobody will!"),
        walk(VEGETA, *VEGETA_FIRES) + face(VEGETA, LEFT),
        say(GOKU, "You'd blow up a whole planet because you're losing? Not THIS one!"),
        walk(PLAYER, *GOKU_FIRES) + face(PLAYER, RIGHT),
        say(VEGETA, 'Try to stop this! GALLICK GUN!'),
        pose(VEGETA, BLAST) + play_sound(ROAR) + wait(10)
        + show(FIRED) + wait(12)
        + show(NEAR) + wait(10) + push(AT_GOKU, 3),
        say(GOKU, 'KA... ME... HA... ME... HAAAA!'),
        push(MIDDLE, 3) + push(AT_GOKU, 3),
        say(VEGETA, 'You cannot win, Kakarot! Give up!'),
        say(GOKU, 'Kaio-ken... TIMES FOUR!'),
        push(MIDDLE, 2) + push(AT_VEGETA, 3) + stop_sound(ROAR) + play_sound(ROAR_END)
        + raise_flag(BEAMS_MET) + travel(BATTLEFIELD, *START)], firing)


def fight_ape(field):
    """Vegeta changes the moment he is beaten, and the fight goes straight on."""
    changed = both(flag(BEAMS_MET), unset(APE_BEATEN))
    field.talk_first(APE_TYPE, GREAT_APE, RIVAL, changed, APE_TALKED, [
        play_music(DANGER) + face(PLAYER, RIGHT) + face(GREAT_APE, LEFT),
        say(VEGETA, 'Beaten by a low-class clown? NO! You lost your tail, Kakarot. You never saw a '
                    'true Saiyan!'),
        say(VEGETA, 'Only the light of a full moon brings it out, and I can make my own. Watch and '
                    'learn!'),
        say(GREAT_APE, 'NOW YOU SEE WHAT A SAIYAN PRINCE REALLY IS!'),
        say(GOKU, "He's as big as a house... So that's what killed Grandpa."),
        say(KING_KAI, "Goku! It's King Kai. The whole planet is lending you its strength! "
                       'Use the Spirit Bomb!'),
        heal()], (BATTLEFIELD, *START), MONSTER,
        defeated=raise_flag(APE_BEATEN) + wait(60) + travel(BATTLEFIELD, *START))


def cut_tail(field):
    falling = both(flag(APE_BEATEN), unset(TAIL_CUT))
    field.person(GREAT_APE, RIVAL, when=falling)
    # Yajirobe's art has no walk, so he is already behind the ape.
    field.person(YAJIROBE, (360, 300), when=once(APE_BEATEN), steps=[
        say(YAJIROBE, "I'm not greedy. Just tell everybody I saved the world.")])
    field.scene([
        face(PLAYER, RIGHT) + face(GREAT_APE, LEFT),
        say(GREAT_APE, 'GRAAAH! I WILL CRUSH THIS WHOLE PLANET!'),
        face(YAJIROBE, LEFT),
        say(YAJIROBE, "Nobody's looking behind you, ugly! There goes the tail!"),
        play_sound(HEAVY_BLOW) + wait(30),
        say(GREAT_APE, 'MY TAIL! NOOO!'),
        raise_flag(TAIL_CUT) + travel(BATTLEFIELD, *START)], falling)


def change_gohan(field):
    """The light that changed Vegeta reaches Gohan too, and Vegeta has no strength left."""
    changing = both(flag(TAIL_CUT), unset(GOHAN_CHANGED), unset(SPARED))
    raging = both(flag(GOHAN_CHANGED), unset(GOHAN_BACK))
    field.person(VEGETA, RIVAL, when=both(flag(TAIL_CUT), unset(GOHAN_BACK), unset(SPARED)))
    field.scene([
        face(PLAYER, RIGHT) + face(VEGETA, LEFT),
        say(VEGETA, 'No... I am a prince... How can this happen to ME?'),
        face(KRILLIN, RIGHT) + face(YOUNG_GOHAN, LEFT) + face(PLAYER, UP),
        say(KRILLIN, "Yajirobe, you're a genius! No tail, no ape! He's stuck like this!"),
        say(YOUNG_GOHAN, 'Daddy... That light up there... I feel... GRRR...'),
        say(KRILLIN, 'Gohan...? Oh no! He still has HIS tail!'),
        raise_flag(GOHAN_CHANGED) + travel(BATTLEFIELD, *START)], changing)
    field.person(GOHAN_APE, (280, 292), when=raging)
    field.scene([
        play_music(DANGER) + face(PLAYER, UP) + face(VEGETA, LEFT) + face(KRILLIN, RIGHT)
        + face(GOHAN_APE, DOWN) + wait(30),
        say(GOHAN_APE, 'GRAAAAAH!'),
        walk(GOHAN_APE, *APE_HITS) + face(GOHAN_APE, RIGHT) + face(PLAYER, RIGHT),
        say(VEGETA, 'Stay back, you little brat! I am your PRINCE!'),
        (walk(GOHAN_APE, 310, 296, 300) + play_sound(HEAVY_BLOW)
         + walk(GOHAN_APE, *APE_HITS) + face(GOHAN_APE, RIGHT) + wait(12))*3,
        say(GOKU, 'Krillin, his tail! Quick, before he comes for us!'),
        say(KRILLIN, 'Sorry about this, Gohan!'),
        play_sound(HEAVY_BLOW) + wait(30),
        raise_flag(GOHAN_BACK) + travel(BATTLEFIELD, *START)], raging)


def spare_vegeta(field):
    ending = both(flag(GOHAN_BACK), unset(SPARED))
    field.person(FALLEN_VEGETA, RIVAL, when=ending)
    field.scene([
        face(PLAYER, RIGHT) + walk(KRILLIN, 304, 304, 200) + face(KRILLIN, RIGHT)
        + face(YOUNG_GOHAN, DOWN),
        say(KRILLIN, "Gohan flattened him! Vegeta can't even stand. Now, this is for Piccolo, "
                     'Tien, Yamcha and Chiaotzu!'),
        say(GOKU, 'Krillin, wait... Let him go.'),
        say(KRILLIN, 'WHAT?! Goku, he tried to kill us all!'),
        say(GOKU, "He's lost already. And... I want to fight him again. Fair and square."),
        face(KRILLIN, LEFT) + wait(40),
        say(KRILLIN, "You're crazy. But all right. I trust you."),
        say(VEGETA, 'You will regret this, Kakarot. The Dragon Balls of Namek will give me '
                    'eternal life. Then I will be back for every one of you!'),
        raise_flag(SPARED) + travel(BATTLEFIELD, *START)], ending)
    field.scene([
        walk(YOUNG_GOHAN, 284, 308, 200) + face(YOUNG_GOHAN, LEFT) + face(KRILLIN, DOWN)
        + face(PLAYER, RIGHT),
        say(GOKU, 'Gohan! Does anything hurt?'),
        say(YOUNG_GOHAN, "I'm okay, Daddy. I don't remember much. Can we bring Mr. Piccolo back?"),
        say(KRILLIN, "Without him, Earth's Dragon Balls are gone. But you heard Vegeta. There "
                     "are more on Namek. That's where Kami came from!"),
        say(GOKU, 'More Dragon Balls... Then we know where to go next.'),
        say(KRILLIN, "WE do. You're going to a hospital! Bulma, Gohan and I will fly ahead, and "
                     'you catch up when you can stand.'),
        raise_flag(VEGETA_GONE) + travel(INFIRMARY, *BESIDE_BED)], both(flag(SPARED), unset(VEGETA_GONE)))


def fill_field(image, text, alge):
    field = open_place(image, text, BATTLEFIELD)
    replace_map(image, field, read_map(alge, ORIGINALS[BATTLEFIELD]), [
        door((0, 432, 12, 488), LEFT, CAMP, (104, 36))])
    field.person(VEGETA, (384, 176), when=until(NAPPA_DEAD))
    for friend, spot, when in (
            *((friend, spot, until(TAIL_CUT)) for friend, spot in FRIENDS.items()),
            (KRILLIN, KRILLIN_CLOSE, once(TAIL_CUT)),
            (YOUNG_GOHAN, GOHAN_CLOSE, both(flag(TAIL_CUT), unset(GOHAN_CHANGED))),
            (YOUNG_GOHAN, GOHAN_CLOSE, once(GOHAN_BACK))):
        nappa, vegeta, home = HINTS[friend]
        field.person(friend, spot, when=when, steps=[
            When(unset(NAPPA_BEATEN), say(friend, nappa)),
            When(both(flag(NAPPA_DEAD), unset(VEGETA_BEATEN)), say(friend, vegeta)),
            When(flag(SPARED), say(friend, home))])
    meet_nappa(field)
    lose_nappa(field)
    fight_vegeta(field)
    meet_beams(field)
    fight_ape(field)
    cut_tail(field)
    change_gohan(field)
    spare_vegeta(field)
    catch_up(field)
    field.save()
    keep_in_reach(image, field)


def add_saiyans(image, text, alge):
    set_enemies(image)
    fill_path(image, text)
    fill_field(image, text, alge)
