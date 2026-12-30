"""Send a build to your own phone over Tailscale's private file transfer.

Usage: python tools/to_phone.py [ROM] [--wait MINUTES] [--device NAME] [--again]

ROM defaults to build/start.gba. Tailscale must be connected on the phone when the file goes
out, so the script waits for it. Nothing is uploaded to a website or a shared folder.
Local notes about what was sent stay in the ignored build folder.
"""
import argparse
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

GBA_LOGO = bytes.fromhex('24ffae51699aa221')  # Header bytes 4 to 11 of every GBA cartridge.
PHONES = {'ios', 'android'}
WINDOWS_APP = Path('C:/Program Files/Tailscale/tailscale.exe')


def pick_phone(status, name=None):
    """Return the one phone on this Tailscale account. Devices other people share never match."""
    owner = status['Self']['UserID']
    phones = [p for p in (status.get('Peer') or {}).values()
              if p['UserID'] == owner and p['OS'].lower() in PHONES
              and (name is None or label(p) == name.lower())]
    if len(phones) != 1:
        found = ', '.join(sorted(map(label, phones))) or 'none'
        raise SystemExit(f'Expected one phone on your Tailscale account, found: {found}. Use --device NAME.')
    return phones[0]


def label(peer):
    return peer['DNSName'].split('.')[0].lower()


def phone_name(rom, digest):
    """Name each build by its build time and hash, so two builds never look alike on the phone."""
    built = datetime.fromtimestamp(rom.stat().st_mtime)
    return f'DBZ {rom.stem} {built:%Y-%m-%d %H%M} {digest[:6]}.gba'


def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('rom', nargs='?', type=Path, default=root / 'build/start.gba')
    parser.add_argument('--wait', type=float, default=0, metavar='MINUTES', help='keep trying this long')
    parser.add_argument('--device', help='phone name in Tailscale, if you have more than one')
    parser.add_argument('--again', action='store_true', help='send a build that was already sent')
    args = parser.parse_args()

    raw = args.rom.read_bytes()
    if raw[4:12] != GBA_LOGO:
        raise SystemExit(f'{args.rom} is not a GBA build')
    digest = sha256(raw).hexdigest()
    app = shutil.which('tailscale') or str(WINDOWS_APP)

    def read_status():
        return json.loads(subprocess.run([app, 'status', '--json'], capture_output=True, check=True).stdout)

    phone = pick_phone(read_status(), args.device)
    log = args.rom.resolve().parent / 'phone-sent.txt'
    entry = f'{digest} {label(phone)}'
    if not args.again and log.exists() and entry in log.read_text().splitlines():
        print(f'{args.rom.name} already went to {label(phone)}. Use --again to resend.')
        return 0

    name = phone_name(args.rom, digest)
    deadline = time.monotonic() + args.wait * 60
    print(f'Sending "{name}" to {label(phone)}', flush=True)
    while True:
        phone = pick_phone(read_status(), label(phone))
        reason = 'the phone is not connected to Tailscale'
        if phone['Online']:
            address = phone['TailscaleIPs'][0]
            try:
                sent = subprocess.run([app, 'file', 'cp', '--update-interval=0', f'--name={name}', '-', f'{address}:'],
                                      input=raw, capture_output=True, timeout=300)
                if sent.returncode == 0:
                    with log.open('a') as out:
                        out.write(entry + '\n')
                    print('Sent. Tap the Tailscale notification on the phone to find it in Files.')
                    return 0
                reason = sent.stderr.decode('utf-8', 'replace').strip() or 'the transfer failed'
            except subprocess.TimeoutExpired:
                reason = 'the transfer timed out'
        if time.monotonic() >= deadline:
            print(f'NOT SENT: {reason}. Open Tailscale on the phone, connect, and run this again.', file=sys.stderr)
            return 1
        time.sleep(15)


if __name__ == '__main__':
    raise SystemExit(main())
