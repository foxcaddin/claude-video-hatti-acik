---
name: corona-web-gezinti
description: >-
  Turns a finished 3ds Max + Corona interior into a walk that looks like the Corona render and opens offline by double click in Edge or Chrome:
  export, Corona's own light baked into textures, the exact Corona tone curve, a ready three.js viewer with collision, reflections and rooms,
  numeric comparison with the renders. No ray-tracing card, no Unreal, no install, no internet. Also a keyboard walk tool for the 3ds Max viewport.
  Use it when a finished Corona scene exists and somebody wants to move inside it. Not for modelling and not for small hand-made web scenes.
  Triggers: "sahnenin içinde gezmek istiyorum", "render almış gibi içinde yürüyeyim", "Unreal'deki gibi gezilsin", "sahneyi tarayıcıda gezdir",
  "gezinti gerçekçi değil, Lumion gibi olmuş", "Max'te klavyeyle yürü", "ışığı dokuya pişir", "walk through my Corona scene", "rendered-looking walkthrough", "bake Corona light for the web",
  "walk in the Max viewport".
  Needs the skill max-otomasyon beside it.
---

# From a finished Corona scene to a walk in the browser

Principle: Corona calculates the light once (hours, unattended). The browser shows `albedo x baked light` through the same tone curve and adds only what depends on the eye: reflections, glare, glass, exposure. That is why an old graphics card is enough and why the picture can be checked against the render by number.

Learned in one long project (7 rooms, 1337 objects, 1.1 M triangles) and run again from an empty folder with the example scene in 3ds Max 2024 and 2025, Corona 13.2.

Own files are named relative to `${CLAUDE_SKILL_DIR}`. Workers, browser driver and picture comparison come from the neighbour `${CLAUDE_SKILL_DIR}/../max-otomasyon`: **read its SKILL.md first**. Tools have Turkish names; the comment at the top of each explains it.

## 1. Settle these questions first

Send them in one message, say what you assume, and start with the example (section 3) meanwhile.

| Question | Why it decides |
|---|---|
| "Walk through" **in rendered quality**, or quickly in the 3ds Max viewport to check sizes? | Viewport tool: one minute (`referans/yuruyus.md`, section 4). Rendered walk: hours to days of machine time. Once the viewport tool was built although the rendered walk was meant |
| Is the scene finished, and are its pictures accepted? | light, material and furniture changes after the bake repeat everything. Which pictures count as the reference? |
| Which 3ds Max version does the scene belong to? | the newest installed one is the default; otherwise set `max` in `proje.json` |
| Who else renders on this machine, and may it run overnight without sleep? | a foreign render made the bake three times slower |
| Where shall it be shown: this PC, another PC, telephone? | tested only on Windows PCs with Edge and Chrome; app folder 10 MB (two rooms) to 100 MB (seven rooms) |
| Which drive has space? | work folder outside C: (example 0.2 GB; large scene many GB) |

Then take stock: `& "${CLAUDE_SKILL_DIR}/../max-otomasyon/araclar/ortam.ps1" -Rapor`.

## 2. Is this the right way?

| Situation | Way |
|---|---|
| finished Corona scene, no RTX card, no Unreal, must open with a double click | **this one** |
| only some fixed views are needed | render 360 degree panoramas from a few points: far less work. Offer it before you start a bake |
| light, doors or furniture must move, day and night | a real-time engine (Unreal, Unity, Blender Eevee). Baked light cannot do it |
| RTX card and a real-time viewer for Corona scenes already installed | try that first |
| new scene, no Max file exists or is wanted | build it where it shall run (Blender or the engine), do not take the way through Max |
| several storeys, stairs, large gardens, heavy scatter | not supported here: one floor level, no scatter or proxies tried. Untested way for two storeys: `referans/gercekci-gorunum.md`, section 6 |
| a walk exists but "looks like a game or Lumion" | first find out whether the walk or the render is the cause: `referans/gercekci-gorunum.md` |

Only the first row was carried out in the project; the others are judgement, say so. If the user asks half way "would X be easier?": list what is done, what is left, and what of the rest X would save. Install nothing without asking.

## 3. Start with the example (about 30 minutes, almost all unattended)

It shows whether 3ds Max, Corona, tools and browser work together on this computer before the real scene is touched.

```powershell
$k = 'D:\is_ornek'; New-Item -ItemType Directory -Force $k; Copy-Item "${CLAUDE_SKILL_DIR}\ornek\proje.json" $k
$m = "${CLAUDE_SKILL_DIR}\..\max-otomasyon\araclar\max_is.ps1"
& $m -Kok $k -K A -Job "${CLAUDE_SKILL_DIR}\ornek\ornek_sahne.ms" -Deger @{ OS_GECIS = 40 } -Sec 540 -Log "$k\ornek_sahne.log"   # builds and renders the scene; "A suruyor": call again without -Job
& $m -Kok $k -K A -Dur
```

Then the stages of section 4 with `-Kok $k`. Expected: `DENETIM GECTI`, `TON DOGRULAMASI GECTI`, `butun denetimler gecti`, and a mean difference to the three Corona pictures near 3 to 4 of 255.

## 4. Order of work

Never open the user's scene for writing. The stages open the `.max` file and do not save it.

**Prepare `proje.json`** (fields: `referans/proje-json.md`): copy the example's file, set `sahne`, `referans`, `max`, `kameralar`, `kameraBoyut`, `atla`, `disari`; room rectangles in cm from a cut through the walls at 120 cm; `ev` of each room **from its camera**. Run the export once with rooms only: it prints what is missing (light lists without a group, unknown materials, open outer walls).

```powershell
$s = "${CLAUDE_SKILL_DIR}\araclar"; $k = 'D:\is'
& $s\aktar\aktar.ps1 -Kok $k               # 1 export + independent check + collision map. LOOK at olcum\aktarim\engel_haritasi.png, read every line under OKUYUN
& $s\aktar\aov.ps1 -Kok $k -Nesne Ad_01    # 1b normals and uv against Corona's own, for the cameras and for doubtful objects
& $s\ton\ton_dogrula.ps1 -Kok $k           # 2 does the tone curve fit this scene and Corona version
& $s\ton\referans.ps1 -Kok $k              # 3 linear references of the cameras
& $s\pisir\pisir_hazirla.ps1 -Kok $k       # 4 light map layout + merged bake scene (frozen afterwards)
& $s\pisir\pisir.ps1 -Kok $k -Deneme       # 5 trial bake, few passes
& $s\pisir\isle.ps1 -Kok $k                # 6 light files + all checks. LOOK at olcum\pisirme\kiyas\*.png
& $s\goruntu\veri_hazirla.ps1 -Kok $k      # 7 app folder; read "duzlem onerisi" and every UYARI
& $s\goruntu\test\dene.ps1 -Kok $k -Is kamera
& "${CLAUDE_SKILL_DIR}\..\max-otomasyon\araclar\karsilastir.ps1" -Goruntu "$k\olcum\kamera" -Ref <folder of the Corona pictures>   # 8 table + levha.png: OPEN it
& $s\goruntu\test\dene.ps1 -Kok $k -Is oda                                                                                        # 8b all rooms, four directions
#   repair, repeat 1-8 until only noise is left, then:
& $s\pisir\pisir.ps1 -Kok $k; & $s\pisir\isle.ps1 -Kok $k; & $s\goruntu\veri_hazirla.ps1 -Kok $k     # 9 final bake, same layout
foreach ($t in 'perf','yuru','arayuz','hareket') { & $s\goruntu\test\dene.ps1 -Kok $k -Is $t }       # 10 speed, walk, interface, collision; also -Tarayici chrome
```

- A tool call ends after 10 minutes. Start bakes in the background, or use `pisir.ps1 -Sure 540` and call it again; `-Durum` shows the state, `-Dur` stops. Finished pictures survive every interruption.
- Do not put `| Select-Object -First n` behind a stage: it kills the stage. Use `-Last n` or write to a file.
- In a big scene, take **one small room** from step 4 to 8 first (`-Kumeler`, `isle.ps1 -Eksik`), and only then all rooms.
- While the final bake runs, work on the viewer with the trial light: the layout stays the same.

| Stage | Example (2 rooms, 73 objects) | Large scene (7 rooms, 1337 objects) |
|---|---|---|
| export + check | 1 min | 2 min |
| tone check, references | 1 + 2.5 min | 1 min; references not timed |
| layout + bake scene | 1 min | 2-5 min |
| trial bake | 4 min | about 1 h with a foreign render beside it |
| final bake | 10 min (2 x 12 passes) | 54 min per 40 passes on a free machine; delivered with 72-128 passes |
| post + checks | 1 min | 4-7 min |
| packing | 0.6 min | 4.5 min |

56 threads. On 8 or 16 threads expect a multiple; nobody measured it. **Give the user a time only for a stage that has already run once on their machine under the same load.** "One to two hours" was promised once; it took two days, because of an export fault, a foreign render and a reboot.

## 5. Decisions that matter

| Decision | Do | Reason |
|---|---|---|
| Exposure of the bake | every room at the `ev` of its camera, tone curve off, then divided out. The tools do it | Corona clamps bounced light by exposure: a bake at ev 0 was up to 28 % off |
| Objects named in include / exclude lists | own group in `ayriGrup` | merging loses the list; the result looks plausible and is wrong |
| Tone | the exact Corona curve in the shader, no other tone mapping | three.js ACES and sRGB output are visibly different |
| Mirror planes | real mirrors, glossy floors, smooth counters and table tops, large glass. `veri_hazirla.ps1` prints ready lines | without a plane the reflection is blurred and jagged. In the example a black counter had no visible reflection of the tiles until its plane was given |
| No plane | ribbed or slatted panels | far too bright |
| Density | default; raise `yogunluk` only when a shadow edge looks coarse beside the render | pages are limited to 6 |
| Exposure while walking | anchored on the room `ev`; the light meter only pulls | a meter alone darkens a room when a window comes into view |
| When to stop | three rounds with less than 0.1 of 255 gain: stop tuning, make a list of visible faults | 1.5 hours were lost to invisible gains |

## 6. Costliest traps

| Trap | How it shows | Rule |
|---|---|---|
| light elements measured through the tone curve | values never above 1.0, bake looks fine | `akDogrusal` in every own test job; prove once: light x 10 gives element x 10 |
| scene saved with OCIO colour management (every new scene of 3ds Max 2025) | the same scene renders 0.3 to 1.8 stops darker with other colours, or normal and roughness maps are misread | the tools switch a loaded scene to gamma 2.2 and print `UYARI RENK YONETIMI`; then the old finished pictures are no reference: `referans/ton.md`, section 3 |
| data map saved from MAXScript with gamma 2.2 | tiles or floor lit from the wrong side | `UYARI NORMAL DOKU`; `save b gamma:1.0` |
| pictures rendered from an open session | a texture sits elsewhere than in the walk | render references from the saved and reopened file |
| all rooms baked before one was looked at | a layout fault cost every bake | trial of one room, look, then freeze |
| only the presentation cameras checked | dark rooms, missing back faces, stains elsewhere | `-Is oda`, and walk |
| exposure tested with named cameras only | rooms 1 EV too dark in the real walk | look at free views too |
| worker disappears without a message | page file cannot grow because C: is full | `pisir.ps1` prints the free memory; one worker instead of two |
| own shader multiplies the baked light by `(1 - F)` | matte walls right, lacquer and polished things too dark | that loss is already in the bake: `referans/pisirme.md`, section 6 |
| start point inside furniture | walker stuck, area 0 | both tools move it; look at the map |
| light or material colour changed after the layout | nothing warns | repeat from step 1, `pisir_hazirla.ps1 -Yeniden` |
| tests on SwiftShader | speed numbers worthless | first line of `dene.ps1` names the card |

## 7. When is it good?

| Measure | Good | Reached |
|---|---|---|
| `olcum\aktarim\denetim.txt` | `DENETIM GECTI` | example 426 of 426 random triangles, large scene 7878 of 7878 |
| `ton_dogrula.ps1` | largest difference at most 0.25 of an 8-bit step | 0.000 |
| baked light against Corona's diffuse pass | median 0.94-1.06 per camera, mean difference under 0.35 EV | 0.98-1.00 and 0.04-0.09 EV (example) |
| finished picture, mean difference, 0-255 | under 6; two Corona renders of one camera differ by 0.5 | 3.0-4.1 (example), 3.0-7.3, mean 5.2 (large scene) |
| SSIM | over 0.93 | 0.97-0.99; 0.94 |
| frame time, 1920x1080 | median under 13 ms, few frames over 25 ms while walking | 5-8 ms (example), 7-11 ms (large scene), Radeon RX 580 |
| start, double click to walking | under 10 s | 3-4 s; 6-8 s |
| interface and movement tests | all `GECTI` | 36 of 36, all movement checks |

Numbers find faults, eyes accept: open the sheet, every room picture and the enlarged worst tiles beside the render. Before you call something a fault, ask what lies under the pixel (`referans/pisirme.md`, section 5): twice it was right in Corona too.

Faults that remain and are known: soft or slightly jagged reflections on half-rough surfaces without a plane (table tops), surfaces seen at under 10 degrees up to 30-40 % too bright, ribbed panels, zebra blinds, thin chrome, rough black plastic.

## 8. Delivery

1. Copy `<Kok>\uygulama` to its final place, for example beside the `.max` file. It is self-contained. Do not rename files inside it.
2. Repeat from **there**, in both browsers: `dene.ps1 -Uygulama <folder> -Is perf`, `-Is arayuz`, `-Is hareket`, `-Is kamera`. Once from a path with a space and a Turkish letter.
3. The user opens `Gezinti.html` with a double click, or `Chrome_ile_Ac.cmd` when Edge stutters.
4. Keep `proje.json`, `ham`, `isik`, `veri\engel_haritasi.bin`, `veri\atlas`, `veri\pisme` as long as changes are possible; the rest can go (`referans/proje-json.md`, section 5).

Tell the user, in their language and without internal names:

- first sentence: ready or not ready. Then keys (W A S D or arrows, mouse, Shift run, C crouch, 1-9 rooms, F full screen, P picture, Esc menu; all of them stand in the menu under "Tuşlar").
- which rooms and pictures you compared, with the mean difference, and **which visible differences remain**, by name and place.
- what no test could show: the feel of a real mouse and mouse lock, other graphics cards, telephones. Ask for one minute of trying.
- the light is baked: moved furniture or changed lamps need a new bake; how long that took.

## 9. Files

| Folder in `araclar/` | Content |
|---|---|
| `ortak.ps1` | reads `proje.json`, calls workers, compiles helpers; shared by all stages |
| `aktar/` | export, independent check, collision map, comparison with Corona's normals |
| `ton/` | tone curve (`ton.glsl`), its check, linear references |
| `pisir/` | layout, bake scene, queue, post-processing, checks (`pisir.exe` is compiled from the sources on first use) |
| `goruntu/` | packing for the app; `test/` page tests; `test/fark.ps1` tells whether two sets of pictures are identical (`karsilastir.ps1` tells how close they are) |
| `max_yuruyus/` | walk tool for the 3ds Max viewport and its test |

`uygulama/` is the app itself, `ornek/` the example scene.

| Open | When |
|---|---|
| `referans/proje-json.md` | before you write `proje.json`; what to repeat after a change |
| `referans/aktarim.md` | before the export; at any `UYARI`, `BILINMEYEN`, `TASINMAYAN` |
| `referans/ton.md` | before any light measurement; "too grey, too dark"; other Corona version; OCIO |
| `referans/pisirme.md` | before the bake; stains, seams, dark rims; estimates of time |
| `referans/goruntuleyici.md` | planes, probes, exposure, renderer, speed |
| `referans/gercekci-gorunum.md` | "not realistic", "like Lumion": which gap it is, signs and causes, Gemini textures, splatting, two storeys |
| `referans/yuruyus.md` | movement, keys, collision, viewport tool |
| `referans/buyuk-sahne.md` | **large scene, library furniture, legacy materials, 3ds Max 2023**: too many textures, black glass, reversed faces, curtains, landscape behind windows; helpers in `araclar/buyuk/` |

## 10. Not verified

- Other computers: everything ran on one Windows 10 PC (56 threads, 128 GB, Radeon RX 580, Turkish Windows). NVIDIA and integrated graphics, Windows 11, fewer cores: open.
- 3ds Max 2026 and later (2023 worked once, with the changes in `referans/buyuk-sahne.md`); Corona other than 13; V-Ray and other renderers.
- The generalised bake tools on a large scene: only their forerunners baked the large one; the generalised exporter and packer data were compared with them (`referans`).
- Sun and sky, scatter, proxies, displacement, Physical Camera, several storeys, procedural maps.
- Firefox, telephones, real touch and gamepad.
