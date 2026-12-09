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
1. **Voice**: after the user approves the script, generate the narration with ElevenLabs `creative_generate_speech` (voice above, `generations_count:1`; estimate first if the script is long). Pick the voice to fit the topic (e.g. *Logan - Cinematic Documentary Narrator* `fXpOD56ByhVaodJgM2Ls` for geopolitics/finance). Short runs sometimes list **word timings** (`words[]`) in `creative_get_flow_run_status`; if they are missing (long scripts), run `creative_transcribe_audio` (model `eleven_scribe_v1`, `connect_from` = the speech node, ~0 credits) and read `transcripts[0].words`. Save as `words.json` (`{"word","start","end"}`) and check the words match `script.txt`.
2. **Backgrounds**: one AI image per `photo` scene with `creative_generate_image` (model `gpt-image-2.5-sunburst`, `generations_count:1`, ~190 credits each). Prompt template:
   `Vertical 9:16 photorealistic background plate, eye-level camera at about 1.6 m: <place, era, time of day, key era-correct details>. Large empty open ground in the lower half of the frame where small cartoon characters will be added later. No people, no animals, no text, no watermark. Natural light, cinematic documentary look.`
   **The image tool defaults to 16:9 whatever the prompt says.** For 9:16 set the node first: `creative_update_node` with `model_parameters {"aspect_ratio":"9:16","resolution":"2K","quality":"high","background":"auto"}` (2K = 1152x2048, ~275 credits), then `creative_run_flow_nodes` (`generations_count:1`). Check the framing with `creative_get_generations` (preview images, no credits).
   Save as `workspace/<slug>/bg/<name>.png`. Plan 3-6 backgrounds per minute of video, reuse them across beats (camera push/pan differs). Until the real files arrive, `bg/_preview_<name>.png` (upscaled preview) can stand in for layout checks; `make_scenes.py` picks the real file automatically once it exists.
3. **Downloading the generated files**: they are served from `elevenlabsusercontent.com`. If this machine's network blocks it, tell the user in one line and ask them to either allow that host for the environment, or download the voice (mp3) and images from the ElevenLabs flow link and upload them into the chat. Never fake a background or voice with something else without saying so.
4. Build maps (`build_plate.py`), characters (`make_sprites.js` with `"style":"flat"`), then `make_scenes.py` -> `scenes.json` with the keys below, check frames, preview, final render - unchanged.

## 3. scenes.json keys (v3)
* top level `"captions": {"words":"words.json", "y":.715, "size":42, "stroke":3, "max_words":3, "max_chars":22, "italic":[[t0,t1],...], "off":false}` - `stroke` (px at 1080 wide, dark outline, `stroke_color`) keeps the small white captions readable on bright photo backgrounds (marble floors, sunlit docks, gold vaults); use 3 in every Short
* final render `--ssaa 2.0`: `bigtext`/`ticker` glows are padded (no clipped "tile" edges) and `pictos`/`text`/`counter` scale with the supersampling factor; still compare one 1.0 vs 2.0 frame per new layer type before the full render
* shot key `"caption_y": .60` (per shot caption height)
* **photo shot**: `{"type":"photo","t0","t1","image":"bg/fort.png","camera":{"push":[1.0,1.08],"pan":[x0,y0,x1,y1]},"caption_y":.6,
  "characters":[{"id","at":[x,y] (feet, frame fractions),"h":.24,"flip":true,"enter":{"from":[x,y],"t0","t1"},"script":[{"t","state"},{"t","move_to":[x,y],"dur"},{"t","jump":.1,"dur":.4},{"t","shake":.6}],"exit":{"to":[x,y],"t0","t1"}}],"layers":[screen layers]}`
* map layers: `face` {region|lonlat, fit (.3-.5 of the visible region) | size, max_size, dx, dy, look:[[t,[dx,dy]]], mouth:[[t,"flat|smile|frown|o|grin|wavy|none"]], brow:[[t,"none|angry|worried|up"]]} | `tag` {lonlat|region, text, color, size, angle, dx, dy} | `target` {lonlat|region, size, color} | `fflag` {lonlat|region, design, size}
* map layer `fly` {from:[lon,lat], to:[lon,lat], t0, dur, file:'@coin:¥:#d23c3c', size, arc, count, every} - coins/sprites flying along an arc (trade, money flows)
* screen layers: `bigtext` {text, pos, size, color, glow, stroke, strike:t, t0, t1} | `ticker` {label, prefix, suffix, from, to, decimals, sep:false, count_s, pos, size, color, strike}
  | `sprite` {file:'@dollar' | '@coin:<symbol>:<hex>' | 'assets/x.png', pos, size (frac W), move:[[t,[x,y]]], linear, scale_keys:[[t,k]], shake:[[t0,t1]], bob, rot, face:{look,mouth,brow,sweat}}
  | `sface` {pos, size, look, mouth, brow, sweat} (googly face anywhere on screen) | `sflag` {design, pos, size} | `panel` {box:[x0,y0,x1,y1], color, alpha, radius} (dark backing for stickers/numbers)
* zonefill `exclude`: [lon/lat rings] cut out of a fill (e.g. Crimea from Russia - internationally recognised as Ukraine). Region names match exactly first ("India" no longer picks up "Indian Ocean Ter."), and rings crossing the 180th meridian are unwrapped (no stray band for Russia).
* flag designs: uk ar sc ie is dk fo su pl + **es us mx fr it de nl ru id ua jp cn in pk pt tr br za eg et ir ae**, and custom stripes `"h3:#aa0000,#ffffff,#0000aa"` / `"v3:..."` / `"h2:..."`.
* Sub-national areas (Florida, Texas, Louisiana Purchase...) are lon/lat polygons in `make_scenes.py` (`zonefill` clips them to the coastline).

## 4. Checklist before the final render (in addition to QUALITY-CHECKLIST)
- [ ] captions readable on every shot, never over a face or a key sticker (`caption_y`)
- [ ] every named country/area gets its flat colour fill on the spoken word, same colour all video
- [ ] at least one cartoon sticker gag per 6-8 s on map shots; faces never cover the place being discussed
- [ ] every photo background LOOKED at: era-correct, empty ground, no text/watermark/people
- [ ] characters stand on the ground (feet line), not floating, not cut by the frame edge
- [ ] voice is a stock AI voice or the user's own recording - never a copy of another creator's voice
- [ ] numbers on screen are real data points only (no interpolated "in-between" years); disputed land is not coloured as one side's (exclude it)
- [ ] screen stickers stay clear of characters' heads at the END of the push-in (characters scale with the push, screen layers do not)
