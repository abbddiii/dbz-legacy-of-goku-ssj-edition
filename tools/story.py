"""The story from Roshi's Island, following The Legacy of Goku."""
from cast import BULMA, GOHAN, KRILLIN, ROSHI
from opening import ISLAND
from places import Place
from script import say


def fill_island(image, text):
    island = Place(image, text, ISLAND)
    island.people = []
    island.person(KRILLIN, (448, 368), wander=(416, 344, 480, 408), steps=[
        say(KRILLIN, 'Ready for a little sparring?')])
    island.person(ROSHI, (328, 408), wander=(224, 392, 376, 480), steps=[
        say(ROSHI, 'Save the training for the beach!')])
    island.person(BULMA, (344, 368), wander=(312, 344, 368, 392), steps=[
        say(BULMA, 'Goku! Is that your son?')])
    island.person(GOHAN, (392, 416), wander=(368, 392, 424, 440), steps=[
        say(GOHAN, 'Dad, can I go see the turtle?')])
    island.save()


def add_story(image, text):
    fill_island(image, text)
