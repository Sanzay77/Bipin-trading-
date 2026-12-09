# CARTOON SHORTS LOOK (v3) - the user's chosen style. It OVERRIDES the STYLE-BIBLE where they disagree.

Reference: a 90 s 9:16 Short ("How the US got Florida"). Funny, fast, explainer-cartoon tone told over real maps.
Everything else in STYLE-BIBLE / DIRECTION still applies (a visual event every ~2 s, area highlights on the spoken word, physics, safety, accuracy).

## 1. What changes vs. the STYLE-BIBLE
| Topic | Cartoon Shorts rule |
|---|---|
| Captions | **ON.** Small white word captions, 1-3 words, bottom-centre (`captions` key, y ~ .715). In photo scenes raise them above the characters (`caption_y` ~ .60). Dialogue lines spoken "in character" go in `captions.italic` ranges. |
| Map colour | **Flat bold fills are the look**: each power gets ONE solid colour for the whole video (e.g. USA teal `[70,196,200]`, Spain orange `[236,142,40]`, Britain red, France blue...). `zonefill` with `fill_a` .7-.9, thin rim (`rim` 4, `rim_gain` .5), `sweep:false`. Satellite map underneath, camera mostly top-down (pitch .05-.2), smooth zooms between areas. |
| Map jokes | Cartoon stickers carry the humour: googly-eye `face` on a country (looks around, reacts), `tag` price tags (`$15M`, `$0`), `target` crosshair on what is about to be attacked/claimed, flat `fflag` stickers on territories, `bigtext` year stamps ("1819"), `ticker` money counters ("DEBT: $5,000,000", strike-through when cancelled). One joke per beat, never cluttered. |
| Scenes with people | **`photo` shots**: an AI-generated photorealistic background (era-correct place, empty ground in the lower half) + flat chibi characters (`characters.json` `"style":"flat"`). Characters stand on the ground line (feet y .84-.92, height .2-.28 of the frame), walk in, point, react (`shock`, `worried`, `smile`). Gentle push-in (1.0 -> 1.08). |
| Characters | Flat chibi peg-dolls (`"style":"flat"`): matte colours, thin dark outline, dot eyes, blush, tiny nose. **Historical figures (dead, pre-1950) may appear as respectful cartoons** named by role or name (e.g. "an American general", "the Spanish envoy"). Never living politicians, never mocking ethnicity, religion or culture; outfits accurate and respectful. |
| Voice | **Stock AI narrator** (ElevenLabs), never a clone of a real creator's voice. Default voice: *Liam - Friendly US Storyteller* `VWoZS7XxvCTNUPpiPuUJ`, model `eleven_v4`. The user may instead send their own recording. |
| Tone | Casual, witty storytelling ("Spain basically handed it over for free"), short sentences, a hook in the first 2 s, a punchline ending. Still only VERIFIED facts. Jokes target situations and decisions, never peoples or groups. |
| Text | Big bold text is allowed ONLY as `bigtext` (years, 1-3 word punchlines) and `ticker` numbers; everything else stays in captions. |
| Sound | Same as before: voice first, quiet on-event SFX (pop on stickers, ding on tags, whoosh on transitions), no music bed unless the user asks. |

## 2. Production workflow changes (Stage 6)
1. **Voice**: after the user approves the script, generate the narration with ElevenLabs `creative_generate_speech` (voice above, `generations_count:1`; estimate first if the script is long). The result lists **word timings** (`words[]` with start/end) - save them directly as `words.json` (`{"word","start","end"}`); no alignment step needed.
2. **Backgrounds**: one AI image per `photo` scene with `creative_generate_image` (model `gpt-image-2.5-sunburst`, `generations_count:1`, ~190 credits each). Prompt template:
   `Vertical 9:16 photorealistic background plate, eye-level camera at about 1.6 m: <place, era, time of day, key era-correct details>. Large empty open ground in the lower half of the frame where small cartoon characters will be added later. No people, no animals, no text, no watermark. Natural light, cinematic documentary look.`
   Save as `workspace/<slug>/bg/<name>.png`. Plan 3-6 backgrounds per minute of video, reuse them across beats (camera push/pan differs).
3. **Downloading the generated files**: they are served from `elevenlabsusercontent.com`. If this machine's network blocks it, tell the user in one line and ask them to either allow that host for the environment, or download the voice (mp3) and images from the ElevenLabs flow link and upload them into the chat. Never fake a background or voice with something else without saying so.
4. Build maps (`build_plate.py`), characters (`make_sprites.js` with `"style":"flat"`), then `make_scenes.py` -> `scenes.json` with the keys below, check frames, preview, final render - unchanged.

## 3. scenes.json keys (v3)
* top level `"captions": {"words":"words.json", "y":.715, "size":40, "max_words":3, "max_chars":22, "italic":[[t0,t1],...], "off":false}`
* shot key `"caption_y": .60` (per shot caption height)
* **photo shot**: `{"type":"photo","t0","t1","image":"bg/fort.png","camera":{"push":[1.0,1.08],"pan":[x0,y0,x1,y1]},"caption_y":.6,
  "characters":[{"id","at":[x,y] (feet, frame fractions),"h":.24,"flip":true,"enter":{"from":[x,y],"t0","t1"},"script":[{"t","state"},{"t","move_to":[x,y],"dur"},{"t","jump":.1,"dur":.4},{"t","shake":.6}],"exit":{"to":[x,y],"t0","t1"}}],"layers":[screen layers]}`
* map layers: `face` {region|lonlat, fit (.3-.5 of the visible region) | size, max_size, dx, dy, look:[[t,[dx,dy]]], mouth:[[t,"flat|smile|frown|o|grin|wavy|none"]], brow:[[t,"none|angry|worried|up"]]} | `tag` {lonlat|region, text, color, size, angle, dx, dy} | `target` {lonlat|region, size, color} | `fflag` {lonlat|region, design, size}
* screen layers: `bigtext` {text, pos, size, color, glow, t0, t1} | `ticker` {label, prefix, suffix, from, to, decimals, count_s, pos, size, color, strike}
* flag designs: uk ar sc ie is dk fo su pl + **es us mx fr it de nl ru id ua jp cn in pk pt tr**, and custom stripes `"h3:#aa0000,#ffffff,#0000aa"` / `"v3:..."` / `"h2:..."`.
* Sub-national areas (Florida, Texas, Louisiana Purchase...) are lon/lat polygons in `make_scenes.py` (`zonefill` clips them to the coastline).

## 4. Checklist before the final render (in addition to QUALITY-CHECKLIST)
- [ ] captions readable on every shot, never over a face or a key sticker (`caption_y`)
- [ ] every named country/area gets its flat colour fill on the spoken word, same colour all video
- [ ] at least one cartoon sticker gag per 6-8 s on map shots; faces never cover the place being discussed
- [ ] every photo background LOOKED at: era-correct, empty ground, no text/watermark/people
- [ ] characters stand on the ground (feet line), not floating, not cut by the frame edge
- [ ] voice is a stock AI voice or the user's own recording - never a copy of another creator's voice
