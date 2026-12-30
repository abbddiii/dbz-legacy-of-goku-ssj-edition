# Status
VERIFIED main, see local/handoff.txt for exact commit and status. No remote. Bootstrap commits fcefd60, 648a71e, a38c29d. Original synthetic run 387 passed, 12 skipped without ROM. ROM-backed follow-up 27 passed including those 12 (local/rom-retest.log). Initial sandbox failures in local/rom-tests.log.
VERIFIED all three owner-selected ZIP game payloads match SDK USA revision 0 profiles. Only BG3E was staged, SHA256 940ad5f01db4465b8877dfe739510cbf34f4ea3d390f3df13519808bc36f059e before and after. Archives unchanged.
VERIFIED two independent Postboy builds and BPS round trips produced identical SHA256 values
- build/trial.gba 251cdebc2edac0d8586e3eb4180a2cbcfe54c1d3f8c432489e0be97cd7fb85b5
- build/trial.bps bc5773b23da5efa9083c170decf9a8cec243823efa263e5dd8a712458bfcc867

VERIFIED mGBA baseline and trial boot, movement, room entry, dialogue, enemy encounter and return. See local/base-9000.png, local/trial-9400.png (room), trial-9480.png and trial-9560.png (both lines), trial-9950.png (fade), trial-10000.png (back), trial-combat-10000.png (enemy) under local/. Repeated dialogue and return frame hashes matched.
UNVERIFIED save persistence (8192 bytes exposed, no save written), isolated collision wall behavior, combat balance, full suite, GUI and clean clone setup. BLOCKED campaign gate pending those gameplay checks and owner feedback.
