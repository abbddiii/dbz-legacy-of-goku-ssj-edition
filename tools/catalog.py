"""Build a private static reference catalog from the verified native ROM."""
from html import escape
from pathlib import Path
import json
from tools.creator.model import library as lib
from tools.webfoot import donor_resources, map_objects, map_view
from tools.webfoot.graphics import load_actor_sprites
from tools.webfoot.sprite_identity import SPRITE_ID_FLOOR
from tools.postboy.session import Session

root = Path(__file__).resolve().parents[1]
rom = root / 'local/base.gba'
image, _ = donor_resources.load_donor(rom)
session = Session()
session.open_rom(rom)
sprites = load_actor_sprites(image, session.identification)
table = map_view.rgba_table(sprites.palette.rgb)
definitions = donor_resources.appearance_records(image)

placed = map_objects.census(image, session.profile)
out = root / 'local/catalog'
out.mkdir(exist_ok=True)
rows = []
cards = []
for char in sprites.characters():
    i = char.identity.index
    sid = i + SPRITE_ID_FLOOR
    users = [d for d in definitions if d.sprite_id == sid]
    names = sorted({d.name for d in users if d.name})
    portraits = sorted({d.portrait_slot for d in users if d.portrait_slot})
    donors = [(m, o.slot) for m, objects in placed.items() for o in objects
              if o.family == map_objects.NPC and o.sprite_id == sid]
    animations = {a.index: len(a.frames) for a in sprites.get_actor_animations(char.identity)}
    rows.append(dict(sprite=i, names=names, portraits=portraits, npc_map_slot=donors,
                     frames_by_animation=animations))
    pictures = ''
    if char.graphics:
        (out / f's{i}.png').write_bytes(lib._sprite_picture(sprites, char, table))
        pictures += f'<img src="s{i}.png" title="Sprite {i}">'
    for slot in portraits:
        (out / f'p{slot}.png').write_bytes(lib._portrait_picture(image, slot, table))
        pictures += f'<img src="p{slot}.png" title="Portrait {slot}">'
    name = escape(', '.join(names) or 'Unlabelled')
    cards.append(f"""<article><h3>{name} <small>#{i}</small></h3><div>{pictures}</div>
    <p>{len(animations)} animation groups · Portraits {', '.join(map(str, portraits)) or '—'}</p>
    <details><summary>Frame counts and NPC sources</summary>
    <p>Group / frames {animations}</p><p>Map / slot {donors or '—'}</p></details></article>""")

(out / 'actors.json').write_text(json.dumps(rows, indent=2), encoding='utf8')
page = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width">
<title>Character reference</title><style>
body{background:#111925;color:#e4edf5;font:16px system-ui;margin:4%}main{display:grid;
grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:16px}article{padding:16px;
background:#1c293a;border-radius:10px}small,summary{color:#86d9d1}summary{cursor:pointer}
img{image-rendering:pixelated;height:96px;vertical-align:bottom;margin:5px}
input{padding:12px;font:inherit;width:min(90%,480px);margin-bottom:20px}
div{background:#617589;border-radius:6px}h3{margin-top:0}</style>
<h1>Buu’s Fury · Character reference</h1>
<p>Native graphics and associated portraits. Check the story period before choosing a look.
First decoded graphic only. Animation timing is unknown.</p>
<input type=search aria-label="Filter sprites" placeholder="Search by name or #sprite">
<main>""" + ''.join(cards) + """</main><script>
document.querySelector('input').oninput=e=>{
 const q=e.target.value.trim().toLowerCase()
 document.querySelectorAll('article').forEach(a=>a.hidden=!a.querySelector('h3').textContent.toLowerCase().includes(q))
}</script>"""
(out / 'index.html').write_text(page, encoding='utf8')
print(len(rows), 'native sprite records', out)
