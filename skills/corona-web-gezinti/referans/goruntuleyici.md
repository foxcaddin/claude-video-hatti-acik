# The viewer: packing, settings, renderer, checks

Open this file when you pack the app, set `proje.json` fields for the picture, change `uygulama/kod/goruntu.js`, or judge the result. Walking, keys and the interface are in `yuruyus.md`. Baking and the light files are the job of the bake stage; tone curve and comparison with Corona have their own file.

What it is: three.js r188 as a classic script, WebGL2, one folder, opened by double click from `file://`, no network. Light is baked by Corona; the page adds only what depends on the eye: reflections, glare, glass, exposure.

Conditions of every number here unless noted: Windows 10, Radeon RX 580, 1920x1080 at 60 Hz, hidden Edge or Chrome on the real card. "Large scene" = 1.09 M triangles, 7 rooms, 24 mirror planes, 42 probes, 51 textures. "Small scene" = two-room example, 35 k triangles.

## 1. Use

```powershell
$g = "${CLAUDE_SKILL_DIR}\araclar\goruntu"
& $g\veri_hazirla.ps1 -Kok D:\is                      # proje.json + ham + isik + collision map -> D:\is\uygulama
& $g\veri_hazirla.ps1 -Kok D:\is -Yalniz isik         # only the light was baked again (same layout)
& $g\veri_hazirla.ps1 -Kok D:\is -Yalniz yerler       # only title, room names, start points, cameras
& $g\test\dene.ps1 -Kok D:\is -Is kamera              # pictures of the scene cameras; also: oda, perf, yuru, arayuz, hareket, js
```

| Step | Large scene | Small scene |
|---|---|---|
| everything, 1.2 M rays per cell, CPU also used by others | 265 s | 39 s |
| only light | not measured again | 4 s |
| only rooms and title | not measured again | 1 s |

- Needed before: `ham\` and `veri\engel_haritasi.bin` (export stage), `isik\` (bake stage). Without the map the tool stops at once; without it the app does not open.
- The visibility table is cached with a signature. It is computed again when geometry, planes, rooms, lights, the map or `hazirla.cs` change. Use `-Isin 60000` for trials, the default 1200000 for the delivery (fewer rays: a small far part can vanish for a moment).
- **`duzlem onerisi:`** lists smooth, flat, large surfaces that have no mirror plane, with a line ready for `proje.json` (area, roughness, normal and `d` from the triangles). Look at the surface in the Corona picture; when it mirrors something, add the line and pack again.
- Read every `UYARI` line and the `sonda:`, `yansiyan isik gruplari:`, `opaklik dokulu malzeme:` lines. They show what was decided for you.

## 2. Fields in `proje.json` that the viewer reads

Required: `odalar[].dikdortgenler`. Everything else has a fallback. Units cm, Max axes, yaw 0 = north (+Y), + to the east.

| Field | Meaning | Missing |
|---|---|---|
| `baslik` | title of page and start screen | "Gezinti" |
| `odalar[].no`, `ad` | number = key 1-9, name in the interface | order, "Oda n" |
| `odalar[].baslangic` | `[x, y, yaw]` | most open place, longest free view |
| `odalar[].ev` | exposure of that room's Corona render | median `ev` of the `kameralar` in the room; without cameras measured in the page |
| `odalar[].acik` | numbers of rooms that share the space without a wall: they share probes | `[]` |
| `odalar[].olcumFark` | correction of the light meter for this room, EV | 0 |
| `odalar[].bolge` | rectangles including wall thickness, only for "which room am I in" | `dikdortgenler` |
| `odalar[].yazi` | `[x, y]` place of the name on the plan | middle |
| `kameralar` | name pattern of the presentation cameras | `Sunum_*` |
| `sondalar[]` | `konum`, `oda`, `sabit` (true = do not move it to a free spot) | placed automatically |
| `duzlemler[]` | `no`, `ad`, `normal`, `d`, `tol`, `malzeme[]`, `kutu`, `agirlik`, `keskin` | no planar mirrors |
| `gezinti.ilk` | number of the room to start in | first |
| `gezinti.metin`, `dosyaAdi` | sentence on the start screen; name of saved pictures | none; title |
| `gezinti.gok` | sky colour, linear `[r,g,b]`, seen where nothing was hit | soft blue-white scaled to the mean room exposure |
| `gezinti.pozlama` | `{a, b, az, en}`, see section 5 | fitted constants; limits from the lowest and highest room `ev` |
| `gezinti.doku` | `{"name pattern": {"katman": 4096, "boy": [w,h]}}`; `boy: 0` = do not shrink | by source size |
| `gezinti.isikGrup` | `[["Spot_Banyo_*"], ...]` lights that are reflected as one group | each light, nearest ones merged |
| `gezinti.film`, `kesik` | materials with an opacity map to be blended / cut out | by the map: more than 25 % middle values = blended |

Patterns: `*` and `?`, upper and lower case equal.

| Limit | Value |
|---|---|
| mirror planes / slots drawn per frame | 31 / 4 (high), 3 (medium), 2 (low) |
| probes | 128, automatic placement uses at most 64 |
| reflected light groups | 7, with up to 12 lights each; the weakest are dropped with a warning |
| light pages | 1-6 |
| materials, textures per size class | 8192, 255 |
| rooms by key | 9; more rooms work through menu and plan |
| floors | one level, floor at z = 0; visibility is valid for eye heights 0.9-2.15 m |

Tested cases: 7 rooms with everything given; the same scene with rooms only (no planes, probes, exposures, starts); two rooms; one unnamed room without lights and cameras; ten rooms with one probe.

## 3. Rules that save the most time

1. **Set mirror planes for real mirrors, glossy floors, smooth counters (roughness up to about 0.25) and large glass.** Without a plane the probe answers: blurred, bent close to the mirror, jagged at a flat angle. A black counter in the example (roughness 0.12) lost the reflection of the tiles behind it; its plane lowered the difference of that picture from 4.7 to 4.05 of 255 and cost no measurable time. That is the one thing automatic mode cannot replace. Take normal and `d` from the exported triangles (good to about 1e-4), not from the design; `tol` 0.3 cm.
2. **No plane for ribbed or slatted panels.** The ribs hide each other; a flat mirror there is far too bright, even at low weight.
3. **Give every room its render `ev`.** Measured instead of given, 5 of 7 rooms came within 0.55 EV of the render, the two others were off by 1.1 and 1.2 EV (one with a large window, one open to a bigger room).
4. **Judge rooms, not only presentation cameras.** `-Is oda` shows four directions per room. Stains, dark rooms and missing faces sat where no camera looked.
5. **Test exposure in free walking.** A named camera uses its own `ev` and hides every fault of the automatic rule.
6. **Load time and frame time belong into every round from the first day**, not at the end.
7. **Name the object before you call it a fault**: same pixels in both pictures, mean colour of both, material name by a ray. A "too bright door" was a mirror-like plate that is white in Corona too.
8. **Stop global tuning after three rounds with less than 0.1 (of 255) gain.** Then a short list of visible defects.

## 4. How the picture is made

| Part | How | Trap |
|---|---|---|
| diffuse | albedo x baked light; dense meshes carry light per vertex (page 254), 255 = none | no ambient or fill light: it hides bake faults |
| back faces | culled | a single sheet seen from behind is invisible. The bake stage adds a reversed copy with its own light; do not switch to `DoubleSide`, the copies would flicker |
| specular | GGX, alpha about roughness squared, exact Fresnel | |
| planar mirrors | chosen by area really visible last frame x `agirlik`, faded in and out | see below |
| probes | captured at start from the lit scene, sharp layer with distance + blurred layers | |
| window and lamp glare | area lights (LTC) x baked visibility, never more than the baked light allows | without the limit, slats inside a grille shine |
| thin glass | neutral: `T = 0.93 * pow(1 - F, 1.25)`, 0.89 straight, 0.63 grazing | Corona ignores the base colour here; tinting makes everything behind it green |
| lights with an include / exclude list | a light is left out on planes and in rooms where its list hides it (a room counts when it holds 30 % of the listed area) | |
| tone | the scene's Corona curve, bloom only far above white, fixed dithering per pixel | |

Recipes that were found the hard way:

- **Compile time.** D3D11 inlines and unrolls everything. One material took 46 s to compile, page load 41 s; after the rewrite 2 s with the same picture. One ray-march loop, one sample loop, a single `return` at the end, loop counts from a uniform, few `textureLod` call sites, debug modes compiled only when used.
- **Load order.** Start `createImageBitmap` for all textures before parsing geometry; `renderer.compileAsync` for all programs at once; `renderer.debug.checkShaderErrors = false` and check `LINK_STATUS` yourself; one hidden frame per room at the end so that nothing uploads during the walk. 14-17 s became 6-8 s.
- **Integer uniform arrays** as one flat `Int32Array`. r188 uploads zeros for an array of `Vector2` on an `ivec2[]`, without an error.
- **`centroid`** for light UV, page number and vertex light when MSAA is on, and `textureLod(..., 0.)` on thin parts. Otherwise edges read the neighbouring island.
- **Planar mirrors**: store validity in alpha, blur premultiplied, fill the rest from the probe; keep the render margin next to the slot; draw light shapes only where a neighbouring cluster is visible from the cell. Look at the raw reflection buffer before tuning materials.
- **Probes**: weight between the sharp and first blurred level `(r/r0)^4` (linear puts a white veil on polished metal); search the hit point on the blurred distance for rough lobes; drop probes that cannot see the point. A small shiny object that matters gets its own probe with `sabit: true`.
- **Thin chrome tubes**: 4 normals per pixel over the pixel's range, not a wider lobe. Still about twice too bright.
- **GPU timer**: end the query before the pass to the canvas, or it counts the wait for the display and the resolution drops for nothing. Lower resolution only if 8 of the last 45 frames took over 22.5 ms AND the GPU median is above 13.5 ms.
- **Read-back buffer** with `gl.DYNAMIC_COPY`; with `STREAM_READ` Chrome fills the console with warnings until real errors are no longer shown.
- **16 fragment textures** is the limit, and all are in use. New data goes into an existing texture (the probe grid sits in the material texture).
- In dense one-line code insert `/* */`, never `//`: it swallowed the rest of the line twice.

## 5. Exposure

```
meter = a + b * log2(centre-weighted mean) + olcumFark
d     = meter - room ev
ev    = room ev + (d > 0 ? 0.5*d : d^3/(d^2 + 3)),   limited to az..en,   eased with 1-exp(-2.5*dt)
```
Reason: a rule on brightness alone darkens the room as soon as a window is in view (0.9-1.3 EV), while a render is exposed for the room and lets the window burn out. With the room as anchor the error on the presentation cameras fell from 0.64 to 0.18 EV RMS. Fit `a`, `b`, `olcumFark` only on presentation cameras; views matched to a phone video carry the phone's exposure. The shipped `a` = -1.146 and `b` = -0.929 come from one scene; on others only the anchor was looked at, by eye.

## 6. What to run, and when it counts as done

| Command (`dene.ps1 -Is`) | Checks | Good |
|---|---|---|
| `kamera` + `fark.ps1` | did a change of code or data alter the picture? | same code and data: 0 difference, Edge and Chrome alike |
| `oda` | every room, four directions, one sheet | looked at by eye |
| `perf` | frame time per room, full turn | median below 13 ms |
| `yuru` | walk through all rooms in the display loop | few or no frames over 25 ms |
| `arayuz` | 36 checks: keys, mouse lock, menu, settings, plan, touch, gamepad | all `GECTI` |
| `hareket` | collision, frame-rate independence, 40 simulated minutes, room to room | all `GECTI` |

- The first output line names the graphics card. "SwiftShader" or "Basic Render" makes all speed numbers worthless.
- Other programs falsify speed. The same room gave 17.4 and 6.7 ms. `${CLAUDE_SKILL_DIR}/../max-otomasyon/araclar/sayfa_dene.ps1 -Yuk` prints their load.
- Repeat from a copy in a folder with a space and Turkish letters (`-Uygulama <folder>`), in both browsers.
- `fark.ps1` needs the same picture size. Up to 2 steps of 255 is rounding after a shader change; a few single pixels at 6-19 on thin bright edges are the same thing. Areas are not.
- Tests may use only the interface of section 7. A test that read a helper of the stub failed when the real renderer came.

Order that worked: any complete frame, then diffuse only, then a linear table per material against Corona's render elements (rank by pixel share x error), then reflections, then the list of visible defects. Keep a numbered copy of each working state; old versions must be timed again when speed is lost. To find what costs time, switch one part off at a time with "all on" first and last.

## 7. Interface between shell and renderer

`?taslak=1` loads `kod/goruntu_taslak.js`, a flat stand-in that needs only rooms and map. Use it to test walking and interface before any light exists. A new renderer must provide `window.GezintiGoruntu = { kur({tuval, THREE}) }` returning:

| Member | Meaning |
|---|---|
| `async yukle({veri, kalite, kamera, boyut, harita, odalar, kameralar, THREE, ilerleme})` | load and compile; resolve when the first frame draws without a hitch |
| `boyut(w, h, dpr)`, `ciz(dt, kamera)` | resize; one frame |
| `ev(v, fark)` | number = fixed, `null` = automatic with the user's offset |
| `kalite(ad)`, `bilgi()` | `dusuk`/`orta`/`yuksek`; numbers for tests |
| `evSimdi`, `resim`, `bekle`, `veriler`, `kaliteler`, `kaliteVarsayilan` | optional |

`kamera`: `konum` in metres (X = x/100, Y = z/100, Z = -y/100), `yaw`, `pitch`, `roll` in degrees, `fovY`, `yakin`, `uzak` (0 = own), `kesildi` (true after a jump: drop history, set exposure at once). For three.js: order `YXZ`, `rotation.set(pitch, -yaw, roll)` in radians.

Tests use `window.__gezinti`: `hazir`, `kamera(name)`, `serbest({konum, yaw, pitch, fovY, ev})`, `ev(v)`, `olc(n)`, `bilgi()`, `durum()`, `ic`. URL: `?kam=<name>&arayuz=0&kalite=yuksek&taslak=1`.

Data: `veri\*.js`, each `GEZINTI_VERI("name", "<base64>")`, gzip or image, cut into 6 MB parts, listed in `liste.js`; `ayar.js` sets `window.GEZINTI_AYAR`. Reason: from `file://` neither modules nor `fetch` work. `paketle.ps1 -Suz 4` (float) or `2` (half) sorts bytes by plane before gzip: 117 to 87 MB on smooth data; never on images. `paketle.ps1` has a lock, so several jobs may pack at once. Never replace data while a page is still loading it.

Changed `goruntu.js` in one app folder? Copy it back to the skill, or the next `veri_hazirla.ps1` overwrites it.

## 8. Numbers

| What | Value |
|---|---|
| load, double click to walking, large scene | 6.2-7.9 s on a free machine; 7-14 s while other jobs ran |
| load, small scene | 3-5 s |
| frame per room, large scene, Chrome | median 7-11 ms, p95 10-16 ms, GPU 5-7 ms, 23-79 draw calls |
| walk through 7 rooms, 2113 frames | 0 missed on a free machine; 15 (Edge) and 26 (Chrome) over 25 ms while other jobs ran |
| app size, large scene | 98 MB, 760 MB on the card |
| mean difference to the Corona pictures, 0-255 | 9.0 first run, 5.7 after an hour, 5.3 final (8 cameras; the ninth was caught during the fade-in in the first run and is left out here, 5.2 final with it); noise floor of the method 1.1 |
| same, example, 3 cameras | 3.1, 4.05, 3.0 (mean 3.4), SSIM 0.973-0.986 |
| same views, generalised tools against the delivered app | mean 0.000-0.002, at most 0.002 % of pixels above 2 |

## 9. Known limits

- Ribbed panels, zebra blinds (20-28 % too bright from some cameras), rough black plastic (1.3-1.9x too much reflection), thin chrome (about 2x too bright), thin bright lines dashed in half-size reflections.
- Faint single-pixel dots along the front edge of a dark surface with a mirror plane, seen from the side.
- Half-rough flat surfaces without a plane (a table top, roughness 0.42): the broad reflection of a bright doorway is missing and faint jagged borders remain where the probe changes from near to far objects.
- The limit that keeps reflections from being brighter than the baked light (`uAyar.y` = 1.4) was tried at 3 and 100: slightly worse on the large scene (5.2 to 5.3 of 255), so it stays.
- Automatic probes stand at about 135 cm and, where the limit allows, at 48 cm. Good for furniture; not for a small mirror-like object.
- Steps, several storeys and moving objects are not supported.
- Edge once missed 36 of 1121 frames while Chrome missed none; the cause is unknown. That is why `Chrome_ile_Ac.cmd` lies next to the page. The .cmd itself was never run in a test.
- Not tested: other graphics cards, integrated graphics, Firefox, telephones. Touch and gamepad were tested with simulated events only.

Third-party parts: `kod/three.klasik.js` (three.js r188, MIT, text beside it) and `ltc.f16` (tables for area lights from three.js, MIT); see `LISANSLAR.md` in this skill's folder.
