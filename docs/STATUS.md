# Status
VERIFIED on main at the bootstrap handoff commit (resolve exact HEAD with git rev-parse HEAD, see local/handoff.txt for recorded snapshot). Initial ignore commit fcefd60. No remote configured.
VERIFIED locked SDK build, existing checkout setup rerun and selected tests via smoke.ps1. 387 passed, 12 skipped for absent canonical image, 6.19 s pytest run. Initial equivalent SDK log in local/tests.log. Synthetic 28-byte record only. Two processes produced build/fixture.bps SHA256 937f3707bf6dc1585d0c8500f306fe7e2c54be42486a418b2e9aac94d04209c0 and rejected the wrong source.
UNVERIFIED fresh clone branch of setup, full suite, GUI, actual content and hardware behavior.
BLOCKED no owner-selected ROM or emulator path. No observed base hash, boot, save, gameplay, game patch or captures.
