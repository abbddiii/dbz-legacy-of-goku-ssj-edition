"""Let a map load while the one before it still fades in.

The script command that takes Goku to another map fades it in for 64 frames, and then lets the Goku
it loaded move again. When an enemy falls in that time and his defeat takes Goku elsewhere, that
Goku is gone, and the game crashed. Now the command looks up the Goku of the moment.
"""
KEEP_WHOM, WAKE_WHOM = 0x2362, 0x237E


def add_arrival(image):
    # Keep the address of the word that names him instead of him: ldr r4, =0x03001C34.
    image.swap(KEEP_WHOM, '041c', '334c')
    image.swap(WAKE_WHOM, '2168 201c', '2068 0168')  # ldr r0, [r4] and ldr r1, [r0]
