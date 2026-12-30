"""Three spirits have left their line in HFIL, and Goku leads them back one at a time.

It is a side quest of The Legacy of Goku. They hide on the side paths, and their attendant waits
where Goku lands.
"""
from cast import ATTENDANT, GOKU, SPIRIT
from flags import ASKED_FOR_SPIRITS, CAUGHT_GOZ, RETURNED_SPIRITS, SPIRITS_BACK, SPIRITS_LED
from follow import follow
from places import Place, once, until
from script import ADD, EQUAL, PUSH, When, both, flag, raise_flag, reload, say, unset
from steps import reward

IN_LINE = (120, 88), (104, 104), (120, 120)  # Where they stand, once they are back.
HIDDEN = (200, 104), (128, 112), (160, 128)  # On one path each.
# What each says once he is back in line.
WAITING = ([say(SPIRIT, "Good or evil, that's all I want to know! He keeps saying 'next "
                        "week.'"),
            say(ATTENDANT, 'Next week! Your file is under all the other files.')],
           [say(SPIRIT, "They wrote 'evil' on my form. I only stole one town! Who do I talk "
                        'to about this?')],
           [say(SPIRIT, 'I lost a few times, sure. But infinitely? Did anybody count?')])
# What each says when Goku finds him alone, and with another spirit.
LINES = (("Is it filing time already? Fine. You go ahead, I'm right behind you.",
          'With him along? I would only get lost again. Come back when you are alone.'),
         ('I was here first! ...Oh, you mean back there. All right, lead the way.',
          "I don't walk with other spirits. Take that one home first."),
         ("They called me evil! And I only bite on Mondays. I'll come if you ask nicely.",
          'Two of us at once? I might bite. Come back alone.'))
THANKS = [
    say(ATTENDANT, 'One, two, three! I can cross out my letter to King Yemma. It started '
                   "with 'Please don't be angry.'"),
    raise_flag(RETURNED_SPIRITS) + raise_flag(ASKED_FOR_SPIRITS), *reward(2),
    When(unset(CAUGHT_GOZ),
         say(GOKU, "You're welcome! All that walking made me hungry. What's for lunch around "
                   'here?'),
         say(ATTENDANT, "Lunch? Nobody here has had lunch in a thousand years! There's only "
                        "King Yemma's tree. Goz guards it, and there's a barrier of light "
                        'around it.'),
         say(ATTENDANT, "But I work the switch for that barrier. Keep Goz busy, and I'll "
                        'forget to turn it on. He never says no to a race. The orchard is '
                        'past the lake.'))]


def following(n):
    """Whether Goku is leading this spirit back."""
    return both(flag(SPIRITS_LED[n]), unset(SPIRITS_BACK[n]))


def leading(spirits=range(3)):
    """How many of these spirits Goku is leading, which is never more than one."""
    first, *more = map(following, spirits)
    return first + b''.join(check + bytes([ADD]) for check in more)


def leads_no_one(spirits=range(3)):
    return leading(spirits) + bytes([PUSH, 0, EQUAL])


def add_spirits(image, text, landing, side_paths):
    behind = follow(image, *SPIRITS_LED)
    place = Place(image, text, landing)
    add_attendant(place, landing)
    for spot, found, words in zip(IN_LINE, SPIRITS_BACK, WAITING):
        place.person(SPIRIT, spot, when=once(found), steps=words)
    for n, behavior in enumerate(behind):
        place.follower(SPIRIT, behavior, following(n))
    place.save()
    for here, (key, spot, (yes, no)) in enumerate(zip(side_paths, HIDDEN, LINES)):
        path = Place(image, text, key)
        others = [n for n in range(3) if n != here]
        path.person(SPIRIT, spot, when=until(SPIRITS_BACK[here]), behavior=behind[here], steps=[
            When(leading(others), say(SPIRIT, no)),
            When(leads_no_one(others), say(SPIRIT, yes), raise_flag(SPIRITS_LED[here]))])
        for n in others:
            path.follower(SPIRIT, behind[n], following(n))
        path.save()


def add_attendant(place, landing):
    """He helps Goku get King Yemma's fruit, until Goku has won his race with its guard."""
    back = both(*map(flag, SPIRITS_BACK))
    place.person(ATTENDANT, (160, 88), [
        When(both(flag(RETURNED_SPIRITS), unset(CAUGHT_GOZ)),
             say(ATTENDANT, "Go and race Goz, down the path on the right. Once he's out of "
                            "breath, I'll lift the barrier around King Yemma's fruit.")),
        When(both(flag(RETURNED_SPIRITS), flag(CAUGHT_GOZ)),
             say(ATTENDANT, "All spirits present. I'm never taking my eyes off them again.")),
        When(both(back, unset(RETURNED_SPIRITS)), *THANKS),  # In saves from before they followed.
        When(both(flag(ASKED_FOR_SPIRITS), unset(RETURNED_SPIRITS), leads_no_one()),
             say(ATTENDANT, 'Still missing some. Three spirits, up the path behind me.')),
        When(both(unset(ASKED_FOR_SPIRITS), leads_no_one()),
             say(ATTENDANT, "Three spirits slipped away while I did my filing. I'm so fired!"),
             say(GOKU, 'Where did they go?'),
             say(ATTENDANT, 'Up the path behind me, where the zombies are. Lead them back to me, '
                            "one at a time. They don't get along. Please!"),
             raise_flag(ASKED_FOR_SPIRITS)),
        When(leading(),
             say(ATTENDANT, 'You found one! Back in line, you, and no more walks.'),
             *(When(following(n), raise_flag(found)) for n, found in enumerate(SPIRITS_BACK)),
             When(back, *THANKS),
             raise_flag(ASKED_FOR_SPIRITS) + reload(landing))])
