# "It looks like a game / like Lumion": find the gap, then close it

Open this file when the walk works but the user says it is not realistic ("Lumion gibi", "oyun gibi", "gerçek görüntünün içinde gezmek istiyorum"), or when another walkthrough, not made with these tools, has to be rescued.

Marks: **[measured]** = seen in the project behind this skill. **[judgement]** = sound practice, not carried out there. **[second project]** = reported by another session with its own viewer, its own numbers. Say which one it is when you report.

## 1. First decide which gap it is (one hour, before any new bake)

Put three pictures of the **same camera** side by side: a real photo or the reference the user likes, the Corona render, the walk.

| Result | Gap | Go to |
|---|---|---|
| walk is clearly worse than the Corona render | pipeline: something was lost on the way to the browser | section 2 |
| walk equals the render, but the render itself looks computed | scene: no bake and no viewer work can help | section 3 |
| both | pipeline first, otherwise nobody can judge the scene | 2, then 3 |

The ceiling of a baked walk is the Corona render. Promise "like your render", never "like a photo", until the render itself passes as one.

By number: `${CLAUDE_SKILL_DIR}/../max-otomasyon/araclar/karsilastir.ps1 -Goruntu <walk> -Ref <render>`. In the project (8 cameras) the first complete frame had a mean difference of 9.0 of 255 with light and tone already right; 5.3 was delivered and accepted **[measured]**. A walk that starts at 11-16 therefore has a basic fault, not a lack of polish.

### Split the difference before you repair [measured]

Do the steps in this order; each one can explain the whole number alone.

1. **Is the picture finished?** A camera caught during the fade-in gave 70 of 255 and spoiled the average of its round.
2. **Same things in view?** Mask what cannot match yet (placeholder outside the window, missing curtain) and give the number with and without the mask.
3. **Shift.** `karsilastir.ps1` prints it (`kayma`). Anything but 0,0 means camera, angle or 360 turn is wrong; repair that first.
4. **Exposure.** Column `EV`. A copy that is only 0.5 EV darker differs by 21 of 255. Compare at the exposure of the reference camera. `EVceyr` large = local fault, not global. `dR dG dB` = colour cast.
5. **Light or reflection?** Render that camera once more in Corona with the diffuse and reflection elements, tone curve off (`ton.md`, section 1), and let the page draw the same parts alone. Make a table per material: linear reflection reference / ours / ratio, linear diffuse reference / ours / ratio, difference after the tone curve, share of the pixels. **Contribution = difference x share.** Repair from the top of that list.

Two rows of such a table, camera with 12.7 of 255: dark parquet, diffuse equal (0.025 / 0.026) but reflection 10.9 times too strong, contributes 3.3; clear glass contributes 2.4; everything else under 0.9 each. Without the table the floor would have been blamed on the bake.

| Round | Mean of 8 cameras | What had changed (several things per round, not separated) |
|---|---|---|
| first | 9.0 | exact tone curve, baked light, first reflections |
| 2 | 8.0 | neutral glass, holes in the mirror buffer filled from the probe, window and lamp glare |
| 4 | 6.4 | an integer array arrived in the shader as zeros (`goruntuleyici.md`, section 4), visibility for the glare |
| 6 | 6.1 | floor reflection of standing objects; one camera 8.9 to 6.8 |
| 7 | 5.7 | final bake instead of the trial, grazing-angle factor |
| 10 | 5.4 | two reflection faults; corridor 7.3 to 5.8 |
| 25 | 5.3 | fifteen more rounds, hardly a gain |

Almost all of the gain came from reflections.

### What this number does not see

A reference from the middle of a room is metres away from every surface. One view of a second project stood at 6.8 of 255, close to an accepted walk, although the user had called that walk unrealistic: blur from near and a jump of brightness at a door hardly show in it **[second project]**. Add to the cameras:

- two near views, 80-100 cm from a worktop, a cabinet front or the floor, rendered once in Corona;
- one view through an open door into the next room;
- two places that took no part in the bake or in any fit. When something was measured from the same cameras and stored, only these tell the truth.

**Only 360 degree renders exist as reference?** Cut a normal view out of them. For a pixel x, y in -1..1 with forward `f`, right `r`, up `u` (Max axes, z up): `d = normalize(f + r*x*tan(fovX/2) + u*y*tan(fovY/2))`, then `U = 0.5 + atan2(d.x, d.y)/(2*pi) + turn`, `V = 0.5 - asin(d.z)/pi` (V from the top). `turn` depends on the rotation of the 360 camera: find it once with a door edge. Take the same place in the walk with `window.__gezinti.serbest({konum, yaw, pitch, fovY, ev})`. The tone curve is already in those pictures: compare them with the finished page, never with the light files. Formula not run with this tool set **[judgement]**.

## 2. Pipeline gap: signs and causes

| What you see | Usual cause | What to do |
|---|---|---|
| floors, wood, fabric blurred or smeared from near | light **and** colour were baked into one picture per object. A 4 m wall on 1024 pixels has 4 mm per texel; the screen shows about 1 mm per pixel from 1 m away | keep each material's own texture with its own tiling, bake **only the light** into a second uv, multiply in the shader. This is the largest single step |
| flat and grey, corners not darker, furniture floats | ambient, hemisphere or fill lights beside the bake; real-time lamps on top of it; or a bake too coarse for contact shadows | baked light only, no extra light **[measured]**; look at the light alone with white materials |
| "computer" contrast, burnt or milky whites | ACES or plain sRGB of the engine instead of the curve of the render | the exact curve of the scene, `ton.md` **[measured]** |
| everything dull, like painted paper | no reflections, or reflections baked into the texture (they stand still while you walk) | probes for all, mirror planes for floors, counters, glass, mirrors: `goruntuleyici.md`, section 3 **[measured]** |
| lamps and windows have no effect on glossy surfaces | light sources are missing in the reflection | area light glare, limited by the baked light: `goruntuleyici.md`, section 4 **[measured]** |
| good at the start point, too dark or too bright elsewhere | one exposure for all rooms, or a meter alone | room `ev` as anchor, `goruntuleyici.md`, section 5 **[measured]** |
| matte walls right, but lacquer, stone and polished wood too dark | the baked light is multiplied by `(1 - F)` in the shader, although Corona's diffuse pass already contains that loss | `colour x light x V + reflection`, **no** `(1 - F)` on the diffuse part: `pisirme.md`, section 6. Glossy objects had only 0.80-0.96 of their brightness; without the factor mostly 0.98-1.00, and five views gained 1.1-3.8 of 255 **[second project]** |
| a highlight stays in its place on the worktop while you walk past | the glare was measured from some places and stored in the texture | calculate it as a rectangle light: `ltcKenar` and `isikYansi` in `uygulama/kod/goruntu.js` (plain GLSL, WebGL2), table `araclar/goruntu/ltc.f16` (first 32768 bytes, 64 x 64 RGBA half floats). Shadow without another bake: scale by `min(1, 1.1 x baked light / light of the lamp without shadow)`. Rough black plastic stays 1.3-1.9x too bright **[measured]** |
| garden, sky or lamps glare in floor and lacquer more than in the render | Corona clamps what a rough surface reflects | `aktarim.md`, section 4, last row: clamp, but not at roughness 0 and not for a `CoronaLight` **[measured]** |
| stains, seams, dark rims | bake layout or post step | `pisirme.md`, section 5 |
| the view jumps from place to place | pictures (360 or regenerated views) are shown instead of a model | one model with baked light. A user rejected projected 360 pictures with transitions and asked for a free walk instead |

## 3. Scene gap: what makes a render look like a photo [judgement]

In order of effect for the effort. Change it in the Max scene, **render one still, show it**, bake only after the still is accepted.

1. **Light with a reason.** Daylight from the windows plus the lamps that exist, each with its own colour temperature. Remove invisible fill lights. Let the window burn out a little and put a real picture outside.
2. **Materials from scans, in real size.** Colour, roughness **and** normal belong together; check the size in cm against a known object. Whites at about 0.75-0.85, blacks not under 0.03. Roughness must vary (wiped traces, wear); a constant value is what looks like Lumion.
3. **No visible repetition.** Vary tiles and boards by piece (random offset, slight tone), rotate, use larger scans.
4. **Edges and joints.** Bevels of 1-3 mm on everything near the walker, gaps round doors and drawers, skirting, silicone joints, sockets, handles.
5. **Traces of life.** Folded fabric, cables, books, a not quite straight chair; scanned objects instead of simple shapes where the eye rests.
6. **Camera.** Eye height 155-165 cm, vertical angle 50-60 degrees. Slow exposure change, a trace of bloom, vignette and grain at the end; if one notices it, it is too much.

## 4. Pictures from Gemini or another image AI [judgement]

Good for: one flat material that no library has, pictures on walls, the view outside a window, a mood reference for section 3. Ask for straight-on view, even light, no shadow, no perspective, seamless; check it tiled 3 x 3; set the size in cm; make roughness and normal to match. Scanned libraries come first: their maps belong together.

Not good for: regenerating views of the room ("make this render a photo"). Every picture invents other details, so neighbouring views do not fit and the walk jumps again. One regenerated still is useful as a **target** to copy light and materials from.

## 5. If it must be a real photograph

- **A real place exists:** 3D Gaussian splatting from a slow, sharp video (or several hundred photos) gives real photographic looks, reflections included, and free movement near the path that was filmed; it breaks down away from it, and nothing can be moved or changed. Needs a trainer and usually a strong graphics card. Not tried here; ask before installing.
- **Only a scene exists:** a few hundred small Corona renders with known cameras can train the same kind of model: render look with moving reflections and without a light bake. Much rendering time, not tried here **[judgement]**.

## 6. Two storeys

The tools know one floor level at z = 0. Untested way: one project per storey, each from its own **copy** of the scene; for the upper one move everything so that its floor lies at z = 0. Keep the other storey in the scene (its shadow and stairwell light count), but walk only on one, and link the two apps by a button "Üst kat / Alt kat". Try the stairs last; first bring one room of one storey to the quality of the render.

## 7. Order and stop

1. One room, one camera. The three pictures of section 1. Write down which gap it is and the three largest visible differences.
2. Repair the largest one, picture again. No second room, no final bake, no interface work.
3. Show the user the pair "render | walk" of that room and ask one question: is this the look you mean? Only after a yes: the other rooms.
4. Three rounds without visible gain: stop, name the limit (scene, method or machine) and offer section 3 or 5.
