"""Keep a module's list of numbers free of doubles, such as flags.py, enemies.py and atlas.py."""


def by_number(module, *others, single=int):
    """The name of each number that a module's constants stand for, but for `others`.

    A constant can also stand for several. `single` is the type of one.
    """
    names = {}
    for name, value in module.items():
        if not name.isupper() or name in others:
            continue
        for number in [value] if isinstance(value, single) else value:
            if number in names:
                raise ValueError(f'{number} is both {names[number]} and {name}')
            names[number] = name
    return names
