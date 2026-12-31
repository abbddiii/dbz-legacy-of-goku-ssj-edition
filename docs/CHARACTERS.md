# Character reference by story period

Use local/catalog/index.html to search sprite records by name or #number. Portrait, sprite, NPC donor and appearance numbers are distinct. NPC donors are map / slot pairs. Frame counts describe SDK groups without inferred timing. Compare hair, costume, scale, transformations, portrait and facing frames for each period before promotion.

| Period | Character | Observed options | Decision |
|---|---|---|---|
| First island visit | Bulma | BG3E 31, portrait 17, three animation groups. Short blue hair, yellow top, red skirt. Compare local/ALGE-5700.png against local/cast-9450.png. | Placeholder. Original has a different outfit. One named native sprite, alternate unlabelled art not ruled out. |
| Namek | Bulma | No verified reference for this scene yet. | Check the requested short hairstyle, outfit and portrait separately before adapting. |
| Island and early battles | Krillin | BG3E 156 and portrait 90 have hair. ALFE definition 0x082E94B4, first frame in local/krillin2.png, bald with orange gi. | Prefer ALFE for early orange gi scenes. Check each later costume separately. Need matching portrait and import test. |
| Island | Master Roshi | BG3E 176 / 97, wandering donor 113 / 0. | Candidate, verify costume and portrait. |
| Island | Goku | BG3E 105 and 107 share portrait 57. Test player still has halo. | Verify living player state independently from graphic choice. |
| Island | Gohan | BG3E 97 through 104 have no clear match for the child with hat in the original opening. | Seek original art or an adapted sheet. |
| Early battles | Piccolo and Raditz | Piccolo 212 / 112. No named native Raditz match. | Inspect unlabelled candidates and original references. |

VERIFIED refers to decoded assets and observed playback only. Historical fit and owner art approval remain UNVERIFIED.

## Standing report format
Apply the AGENTS.md character rule to every appearance change. Include scene, source and IDs, visual differences, approval state, evidence for extraction, conversion, rendering and animation, then remaining work. Keep an entry for each distinct look.

### Early Krillin, first island visit
Candidate selected for the early orange gi. Owner supports this source. Final in-game appearance awaits review. ALFE definition 0x082E94B4 via krillin-art46.json, slots 0 and 1. BG3E new sprite 297 (runtime ID 307), wandering NPC model map 35 slot 6. Separate --krillin build only. Native cast build retains the later placeholder.
- VERIFIED extraction and conversion. Bald, orange gi, shorter than Goku. Compare local/ALGE-5700.png and local/krillin-10276.png. Centered 16 or 32 pixel wide pieces on 32px sheets. Six of 17 opaque palette entries use nearest native RGB.
- VERIFIED rendering and animation in mGBA. All 16 walk cells and eight idle cells matched opaque pixels at five bits per channel. Rear idle cells match the same image. UNVERIFIED exact timing parity with ALFE. See local/krillin-check.txt.
- UNVERIFIED dialogue and period portrait. Requested portrait 0 to avoid the later hair. Check conversation before use. No combat or other outfit claim. The existing Bulma and Roshi remain provisional.

### Early Krillin portrait and second-ID test
- VERIFIED extraction, conversion and playback for the first island conversation. ALFE portrait at file offset 0x6C018C, entry 65 counting from the observed run at 0x3EC9F4, visually identified as bald Krillin in orange. BG3E appended portrait 163. Three of 21 opaque donor indices remapped. Candidate pending owner review. No claim for later costumes. Compare local/krillin-talk-9600.png and local/portrait-talk-9600.png. The new portrait supersedes the missing portrait only in build/portrait.gba. All 24 NPC cells matched again on this build.
- Diagnostic only on the island. BG3E runtime sprite 308 was tested with cloned headers for native Bulma 31 and Piccolo 212. VERIFIED rendering alongside early Krillin 307. Shared animation art, no new artwork or alternate portrait imported for 308. UNVERIFIED animation coverage for 308. Piccolo temporarily occupies Bulma’s test spot and inherits her dialogue. Neither variant is a story decision. Bulma still needs the opening outfit.

### First island visit — roster build
VERIFIED extraction, conversion, rendering and four-direction idle and walk animation for each candidate below. The three conversations were triggered individually. All lines are placeholders. Compare local/ALGE-5700.png with local/roster-9450.png and local/roster-12600.png. Owner art review and exact source cadence remain UNVERIFIED. These choices apply to the first meeting only, with no transformations.
- Bulma from ALGE art 6 (0x085C140C), runtime ID 308. Blue bob and orange outfit from the original opening replace the later yellow and red outfit. Eleven of 15 opaque indices approximated, including three hair shades explicitly kept blue. Text only until a period portrait is verified.
- Child Gohan from ALGE art 29 (0x085C1800), runtime ID 309. Small stature, red hat and yellow outfit from the original opening. Ten of 15 opaque indices approximated. Text only pending portrait.
- Krillin from ALFE 0x082E94B4, runtime ID 307, portrait 163. Same bald orange-gi candidate as the previous proof. Six of 17 visible sprite indices and three of 21 opaque portrait indices approximated. Verified again alongside both ALGE actors.
- Native Roshi 176 / 97 remains provisional. The player retains Buu’s Fury opening state including the halo. No new verification for their period fit.

### First island visit — faces build
VERIFIED extraction, 2x nearest-neighbor conversion and in-game dialogue playback. Bulma ALGE portrait index 11 at file 0x53BA40 to BG3E 164, blue hair with original pink background. Child Gohan ALGE index 49 at 0x53DF0C to 165, red hat and white background. Each required 13 of 14 visible palette colors approximated. Both are candidates pending owner review of colors, cropping and different portrait scale from ALFE Krillin. No new transformations or animated portrait behavior. Native 0..162 and Krillin 163 preserved. All 72 previously imported NPC poses rechecked. These changes apply only to faces.gba. Roster remains the text-only control for this pair.

### Player Goku, first island visit (start build)
Candidate pending owner review. Scene is the opening outside Kame House, before Raditz. Source is BG3E appearance 0, runtime sprite 115 (art 105), in place of the default appearance 2, sprite 117 (art 107), which has the halo. Native art, so no extraction or conversion was needed.
- VERIFIED rendering without the halo, standing, walking and firing Kamehameha in mGBA. See local/start-slot1.png and local/start-status.png. The status portrait has no halo.
- UNVERIFIED period match. This is Buu's Fury art of an older Goku. Hair, gi and body proportions have not been compared with the LOG1 opening, and no LOG1 player art was imported. No transformation is available from the selectable attacks.

### First island visit, remade portraits
VERIFIED conversion and in-game dialogue playback in build/start.gba. See local/start-bulma.png, local/start-gohan.png and local/start-krillin.png. These replace the doubled 32px portraits above. Sprites are unchanged. No other outfit or period is covered.
- Bulma, portrait 164, owner-approved for this scene. Her native Buu's Fury head from portrait 17, unchanged, with the yellow top of ALGE portrait 11 instead of the scarf. The shoulders and collar are invented, because the original shows only a sliver. Her hair stays Buu's Fury teal.
- Child Gohan, portrait 165, candidate pending owner review. The face starts from native portrait 63 (Goten) with new eyes, mouth and side hair. The hat, trim, ball and collar are redrawn after ALGE portrait 49. The background is Buu's Fury green instead of white.
- Krillin, portrait 163, candidate pending owner review. The same ALFE portrait 65 with Buu's Fury's gold frame and blue glow in place of the gray frame.

### Raditz chapter
VERIFIED extraction, conversion, rendering and animation in build/start.gba, reviewed in the captures of tools/check_story.py (local/story-*.png). All are candidates pending owner review and apply to this chapter only. No transformations.
- Raditz, sprites 310 (fighting) and 312 (fallen), portrait 166. Sprites from ALGE art 65: standing, walking, punching, kicking, energy attack (shown whenever he fires), hurt and collapsed, with the hurt pose reused for blocking. The portrait's face starts from native portrait 147 (Vegeta) with a long black mane and a green scouter after ALGE portrait 84. Its shoulder armor and red background are additions, because the original shows bare shoulders on black.
- Chi-Chi, sprite 311, portrait 167. Sprite from ALGE art 10. The portrait is native portrait 20 with long side locks after ALGE portrait 15 and her black, red and white top after art 10. Her mouth is calm, while the original's is open.
- The Special Beam Cannon, sprite 313, is new art drawn by tools/cast.py: a bright yellow core with a purple ribbon spinning around it. VERIFIED rendering and animation.
- Piccolo, native sprite 222 and portrait 112, with cape and turban. Not compared closely with the original's art 42, which only stands.
- King Yemma, portrait 88, and his staff, as Buu's Fury places them in the office.
- Goku with a halo, native appearance 2, sprite 117, from his death to the end of the chapter. This is the retail opening's look. Before that he keeps the living look above.
- Woods enemies keep their Buu's Fury art.

### Other World chapter
VERIFIED extraction, conversion and rendering in build/start.gba, reviewed in the captures of tools/check_otherworld.py (local/otherworld-*.png). All are candidates pending owner review and apply to this chapter only. The Kaio-ken is the only transformation.
- Mez, sprite 314, portrait 168. Sprite from ALGE art 20. The portrait is native portrait 126 recolored, with hair and horns after ALGE portrait 31. The original's sprite wears glasses and its portrait does not, and both are kept that way. Walking animation is converted but UNVERIFIED, because he stands still.
- Goz, sprite 315, portrait 169. Sprite from ALGE art 19. The portrait is native portrait 160 recolored, with hair and horns after ALGE portrait 30. Walking animation is UNVERIFIED for the same reason.
- Kami, sprite 316, portrait 170. Sprite from ALGE art 42, which only stands. The portrait is ALFE portrait 61 in Buu's Fury's frame, with colors matched by eye to ALGE portrait 57. He also meets Goku in King Yemma's office.
- King Kai, native sprite 161 and portrait 87. The same design as ALGE portrait 58. The sprite was not compared with ALGE art 43.
- Bubbles and Gregory, native sprites 40 and 135, text only. Not compared with the original.
- Goku has the halo (sprite 117) until he leaves King Kai, then the living look (sprite 115).
- Goku with the Kaio-ken, the last sprite added. It is his living sprite 115 with every color turned toward red, and every animation of the original. Look row 5, which was Super Saiyan 3, holds it. His portrait and field icon stay the same. The aura is red while he gathers power for it, and stays yellow for the Super Saiyan. Retail turns him blond before either change is done, and here he keeps his black hair until then.
- Zombies, native sprite 170.
- Raditz in the grove, sprites 310 and 312, portrait 166, as in the Raditz chapter. He has no halo.

### Saiyan chapter
VERIFIED extraction, conversion, rendering and animation in build/start.gba, reviewed in the captures of tools/check_saiyans.py (local/saiyans-*.png). All are candidates pending owner review and apply to this chapter only.
- Vegeta on his arrival, sprites 319 (fighting) and 320 (beaten), portrait 172. Sprites from ALGE art 80, in Saiyan armor with shoulder pads: standing, walking, punching, kicking, energy attack and collapsed. The first frame of collapsing stands for pain and blocking. The portrait is native portrait 144 with its brown hair, and armor after art 80 instead of the shirt. The sprite's hair is black.
- Nappa, sprites 317 (fighting) and 318 (beaten), portrait 171. Sprites from ALGE art 56, used like Vegeta's. The portrait is native portrait 160 recolored, with brows, mustache and armor after ALGE portrait 73 and art 56.
- Vegeta as a Great Ape, sprite 321, portrait 173. Sprite from ALGE art 60, which stands and walks. Its blows, pain and energy attacks move those frames forward or back. The portrait is new, drawn after art 60.
- Gohan as an ape, sprite 376. Sprite from ALGE art 59, which stands and walks. It shares Vegeta's ape portrait, 173, for one roar.
- The Kamehameha against the Gallick Gun, sprites 377 and 378, the left and right half. A new drawing by tools/cast.py. No portrait and no shadow.
- Saibamen, sprite 322, no portrait. A new drawing without a source in the games.
- Gohan at five in his gi, sprite 323, portrait 174. Sprite from ALGE art 30. The portrait is redrawn from a Legacy II portrait.
- Krillin, sprite 307 and portrait 163, as on the island.
- Three soldiers of the Northern army, sprites 379 to 381, from ALGE art 0 to 2: in a helmet, bald and in a cap. They only stand. No portraits, because none of the original's shows them. Which of them says what was judged by the order of the original's lists.
- Yajirobe, native sprite 299 and portrait 157. The native sprite only stands. Not compared with ALGE art 83.
- King Kai speaks without being seen, native portrait 87. Goku keeps the living look (sprite 115).

### Side quests
VERIFIED rendering in build/start.gba, reviewed in captures of each place. All are candidates pending owner review. Korin, Mr. Popo, Princess Snake, the attendant, and the spirits appear in the chapter after Raditz, the people of Pepper Town in the Saiyan chapter, the others in the Raditz chapter. No transformations.
- Tien, native sprite 264 and portrait 135, and Chiaotzu, native sprite 65 and portrait 19. Not compared with period references.
- Yamcha, native sprite 302 and portrait 159, and Puar, native sprite 233 and portrait 118. Buu's Fury draws Yamcha for a later saga, so his hair and clothes need checking against this one.
- Neko the cat, sprite 325, portrait 175. Sprite from ALGE art 44. The portrait is ALGE portrait 60 doubled, so it is coarser than the others. Walking animation is converted but UNVERIFIED, because he sits still.
- The old man of the forest, sprite 326, portrait 176. Sprite from ALGE art 81, which only stands. The portrait is ALGE portrait 75 doubled. Which art the original uses for him was judged by eye.
- Roshi's magazine, sprite 324, new art drawn by tools/cast.py.
- Healing herb, sprite 329, new art drawn by tools/cast.py. The same herb also grows in the wastelands of the Saiyan chapter.
- Small herb, sprite 382, new art drawn by tools/cast.py. It grows where Goku finds a herb for his bag, and its picture there is the same drawing.
- Princess Snake, sprite 327, portrait 177. Sprite from ALGE art 64 with her standing, walking, hurt and punching poses, portrait from ALGE 91. She fights with blows alone.
- The HFIL attendant, sprite 328, portrait 178. Sprite from ALGE art 77, which only stands, and portrait from ALGE 4.
- The barrier around King Yemma's tree in HFIL, sprite 390, is a new drawing by tools/cast.py: a net of light with sparks running up. No portrait.
- The big fish in the lake at home, sprite 391, is a new drawing by tools/cast.py: a blue back with a white belly and foam around it. No portrait.
- Lost spirits, native sprite 249 and portrait 124.
- Korin, native sprite 165 and portrait 89, and Mr. Popo, native sprite 193 and portrait 99.
- Bank robbers, sprite 330, portrait 179. Sprite from ALGE art 67, portrait from ALGE 86, not shown because they do not speak.
- Police of Pepper Town, sprite 331, portrait 180. Sprite from ALGE art 16, which only stands, and portrait from ALGE 24.
- The nurse of Pepper Town, sprite 383, portrait 201, from ALGE art 57 and portrait 74, the original's own nurse. She only stands. The portrait is the original's, doubled.
- Townspeople, native sprites 36, 37, 69 and 101 with portraits 14, 15, 21 and 33. Buu's Fury uses them for its own towns.
- The boy on the ledge, sprite 343, portrait 182, from ALGE art 3 and portrait 7. His mother, sprite 344, portrait 183, from ALGE art 49 and portrait 64. Both only stand. Which art the original uses for them was judged by eye.
- The inventor who collects capsules, native sprite 19 with portrait 120. Not compared with the original's townsman.
- The capsule, sprite 362, is a new drawing in white and blue, after the look of Buu's Fury's own capsule in the bag. No portrait.
- Wolves, sprite 345, from ALGE art 82 with its standing, walking, hurt and biting poses. No portrait. They also appear on the cliffs north of the forest village.
- Sue, sprite 363, portrait 193, from ALGE art 28 and portrait 47. Forest village, Raditz chapter. She only stands. Portraits of the village are the original's, doubled.
- Cory, sprite 364, portrait 194, from ALGE art 74 and portrait 9. He only stands. The original gives him portrait 8, which is almost the same as his little brother's, so another boy's look was chosen to tell them apart.
- Cory's little brother has the look of the boy on the ledge, sprite 343 and portrait 182. The original's text also gives both portrait 7.
- Sue's father, sprite 365, portrait 195, from ALGE art 22 and portrait 33. Her mother has the look of the boy's mother in Pepper Town, sprite 344 and portrait 183.
- The brothers' mother, sprite 366, portrait 196, from ALGE art 50 and portrait 65. She only stands.
- The flowers, sprite 367, the toy boat, sprite 368, and the stepping stones, sprite 369, are new drawings by tools/cast.py. No portrait.
- The mother pterodactyl and the egg thief, sprite 370, portrait 197, from ALGE art 62 and portrait 80, with its standing, walking, hurt and biting poses. They share one look, as in the original. The portrait is the original's, doubled.
- The egg, sprite 371, and the nest, sprite 372, are new drawings by tools/cast.py. No portrait.
- The old man across the river has the look of Neko's owner, sprite 326 and portrait 176. The original gives both the same portrait. Here they are brothers, because both can be met in the same game.

### Namek chapter
VERIFIED extraction, conversion and rendering in build/start.gba, reviewed in the captures of tools/check_namek.py (local/namek-*.png). All are candidates pending owner review and apply to this chapter only. No transformations.
- Dr. Brief, native sprite 80 and portrait 26. Not compared with the original.
- After the end, the old Namekian and a young one are guests in Dr. Brief's lab, and Gohan in his gi (sprite 323) is at Goku's house instead of on the island. Chi-Chi, Kami, Tien, Chiaotzu, Yamcha and Dr. Brief have new lines, with the looks they had.
- The keeper of the temple looks like the villager, with the same sprite 332 and portrait 181.
- Namekian villager and gardener, sprites 332 and 333, portraits 181 and 200. Sprites from ALGE art 52 and 53, which only stand. The villager's portrait is ALFE portrait 77 in Buu's Fury's frame and colors. The gardener's is ALFE portrait 38, Dende as a child, made the same way.
- Old Namekian and elder, sprites 334 and 335. Sprites from ALGE art 54 and 55, which only stand. Both use native portrait 101, which has a purple scarf.
- Young Namekians, sprite 336. Sprite from ALGE art 18. Both use portrait 200, like the gardener. A third one waits on an island only flying reaches, and his brother has the villager's looks, sprite 332 and portrait 181.
- Bag of Senzu Beans lying on the ground, sprite 392, a new drawing by tools/cast.py. No portrait.
- Frieza's soldiers, sprites 337 to 339. One of them talks, outside the temple, with portrait 199, a remake of ALGE portrait 38. Sprites from ALGE art 35 to 37: standing, walking, punching, kicking, energy attack and pain. The first frame of pain stands for blocking.
- Officers of Frieza's army, sprites 384 to 386, and 387 to 389 where they lie beaten: a squad leader, a war general and the commander. Sprites from ALGE art 38 to 40, used like the soldiers'. The leader shares the soldiers' portrait, 199. The general's, 202, and the commander's, 203, are remakes of ALGE portraits 44 and 45, built on native portraits 160 and 126. In the original the commander's face is tan on the map and blue in his portrait, so here it is blue in both. Reviewed in local/ship-officer-*.png.
- King Kai speaks without being seen, native portrait 87. Goku keeps the living look (sprite 115).
- The three artifacts, sprites 340 to 342, are new drawings: a round jewel in a gold ring, in red, green and blue.
- The saplings, sprites 373 and 374, and a planted tree, sprite 375, are new drawings by tools/cast.py, in the colors of a green tree. No portrait. The two saplings look the same, because the game finds people on a map by their sprite.
- Vegeta on Namek, sprite 346, portrait 184. Sprite from ALGE art 79, in armor without shoulder pads. The portrait is native portrait 144 with the armor of art 79.
- The Ginyu Squad: Recoome, sprite 349 and portrait 185, Burter, 350 and 186, Jeice, 351 and 187, and Captain Ginyu, 352 and 188. Sprites 353 to 356 show them beaten. Sprites from ALGE art 66, 7, 41 and 27, used like Vegeta's in the Saiyan chapter. The portraits of Burter and Ginyu are new drawings after the show. Those of Recoome and Jeice start from Legacy II portraits. Reviewed in local/ginyu-*.png.
- Krillin in his gi and Gohan at five, sprites 307 and 323, stand in the valley before they change into armor.
- Frieza's four forms, sprites 357 to 360 and portraits 189 to 192. Sprite 361 shows the last one beaten. Sprites from ALGE art 23 to 26, used like Vegeta's in the Saiyan chapter. The second form is 42 pixels tall. The portraits of the first two start from Legacy II portraits, and the third is a new drawing after the show. The last one's is remade after ALGE portrait 37. Reviewed in local/frieza-*.png.
- Super Saiyan Goku, sprite 119 and portrait 60, which is native sprite 118. Only used for the last fight. The skill he learns at the end shows sprite 118 itself.
- Krillin and Gohan in Saiyan armor, sprites 347 and 348. Sprites from ALGE art 47 and 31. Krillin's armored portrait, 204, is made for this look, and the one in his gi stays 163. Gohan's armored portrait, 198, is redrawn from a Legacy II portrait.
