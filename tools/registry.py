"""Keep a module's list of numbers free of doubles. flags.py and enemies.py are such lists."""


def by_number(module, *others):
    """The name of each number that a module's constants stand for, but for `others`."""
    names = {}
    for name, value in module.items():
        if not name.isupper() or name in others:
            continue
        for number in [value] if isinstance(value, int) else value:
            if number in names:
                raise ValueError(f'{number} is both {names[number]} and {name}')
            names[number] = name
    return names
