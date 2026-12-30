"""Reject game data and Claude attribution anywhere in a revision's history.

Usage: python tools/check_repo.py [REVISION]   (default HEAD)
"""
from pathlib import PurePosixPath
import re
import subprocess
import sys

BLOCKED_DIRS = {'roms', 'local', 'build', 'vendor'}
BLOCKED_TYPES = {'.gba', '.agb', '.zip', '.7z', '.rar', '.sav', '.srm', '.ips', '.bps', '.ups', '.bin', '.ss0'}
IMAGES = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'}
SIGNATURES = {b'PK\x03\x04': 'ZIP archive', b'7z\xbc\xaf': '7z archive',
              b'BPS1': 'BPS patch', b'UPS1': 'UPS patch', b'PATCH': 'IPS patch'}
GBA_LOGO = bytes.fromhex('24ffae51699aa221')  # Header bytes 4 to 11 of every GBA cartridge.
MAX_BYTES = 1_000_000
CREDIT = re.compile(r'^\s*(co-authored-by:.*(claude|anthropic)|claude-session:|.*generated with.*claude code)',
                    re.I | re.M)


def git(*args, stdin=None):
    return subprocess.run(['git', *args], input=stdin, stdout=subprocess.PIPE, check=True).stdout


def file_problem(path, data):
    p = PurePosixPath(path)
    if p.parts[0].lower() in BLOCKED_DIRS:
        return 'belongs in an ignored folder'
    if p.suffix.lower() in BLOCKED_TYPES:
        return 'blocked file type'
    if len(data) > MAX_BYTES:
        return 'larger than 1 MB'
    if data[4:12] == GBA_LOGO:
        return 'GBA ROM header'
    for magic, name in SIGNATURES.items():
        if data.startswith(magic):
            return name
    allowed_image = p.suffix.lower() in IMAGES and p.parts[:2] == ('docs', 'assets')
    if p.suffix.lower() in IMAGES and not allowed_image:
        return 'image outside docs/assets (screenshots and game art stay in local/)'
    if b'\0' in data and not allowed_image:
        return 'unexpected binary file'


def main(revision):
    problems = []
    log = git('log', '--format=%H%x1f%an <%ae>%x1f%cn <%ce>%x1f%B%x1e', revision).decode('utf-8', 'replace')
    for entry in filter(str.strip, log.split('\x1e')):
        sha, author, committer, body = entry.strip('\n').split('\x1f')
        if 'noreply@anthropic.com' in (author + committer).lower() or CREDIT.search(body):
            problems.append(f'commit {sha[:9]}: Claude attribution')
    # Every path of every commit, so a file deleted later is still checked.
    seen = set()
    for sha in git('rev-list', revision).decode().split():
        for row in git('ls-tree', '-rz', sha).decode('utf-8', 'surrogateescape').split('\0'):
            if row:
                meta, path = row.split('\t', 1)
                kind, blob = meta.split()[1:3]
                if kind == 'commit':
                    problems.append(f'{path}: submodules are not used here')
                else:
                    seen.add((path, blob))
    for path, blob in sorted(seen):
        reason = file_problem(path, git('cat-file', 'blob', blob))
        if reason:
            problems.append(f'{path} ({blob[:9]}): {reason}')
    if problems:
        print('Repository check failed:', *sorted(set(problems)), sep='\n  ', file=sys.stderr)
        return 1
    print(f'Repository check passed: {len(seen)} file versions, no game data or Claude attribution')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else 'HEAD'))
