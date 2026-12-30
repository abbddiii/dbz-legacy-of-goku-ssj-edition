# Contributing

Thanks for helping out. The project is early, so opening an issue before a large change saves everyone time.

## Ground rules

1. **No game data, ever.** ROMs, patches, saves, screenshots and extracted art stay in the ignored `roms/`, `local/`, `build/` and `vendor/` folders. Patches count too, because they can carry original game data.
2. **Only submit work you may share.** Write your own code, text and art. By contributing, you agree to share it under the [MIT License](LICENSE).
3. **No AI co-author lines.** You can use AI tools, but commits must not credit Claude as a co-author. The hooks below remove or reject those lines.
4. **Say what you checked.** Mark results as `VERIFIED`, `UNVERIFIED` or `BLOCKED`, with the evidence.
5. **Characters have to fit their scene.** Read [docs/CHARACTERS.md](docs/CHARACTERS.md) before changing anyone's look, and update it afterwards.

## Set up

Follow [Getting started](README.md#getting-started). `setup.ps1` turns on the Git hooks. To turn them on by hand:

```powershell
git config core.hooksPath .githooks
```

## Make a change

1. Create a branch from `main`.
2. Make the change and keep the commits small.
3. Run the checks:

   ```powershell
   python tools/check_repo.py
   pwsh -NoProfile -File smoke.ps1
   ```

4. Open a pull request and fill in the template.

`main` only changes through pull requests, and only [@abbddiii](https://github.com/abbddiii) merges them.

## Maintainer notes

The merge rules live in [.github/rulesets/main.json](.github/rulesets/main.json). They require a pull request, a code owner approval and a passing repository check. GitHub does not let authors approve their own pull requests, so the repository admin may bypass the approval, but only from inside a pull request.
