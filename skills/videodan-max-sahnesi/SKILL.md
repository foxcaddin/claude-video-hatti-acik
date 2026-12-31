---
name: videodan-max-sahnesi
description: >-
  Rebuilds a real room, flat or office from a phone video or photos as a measured, textured 3ds Max + Corona scene: frames without ffmpeg,
  contact sheets, camera poses and room sizes solved together, scripted rooms, library models, light and exposure matched per camera,
  frame/render comparison in rounds, checked delivery. Windows, 3ds Max with Corona, no other programs needed.
  Use it when the user has a video or photos of a real place and wants it in 3ds Max, wants sizes or a plan measured from pictures,
  or wants a render that matches a photo. Not for modelling from imagination or from CAD drawings.
  Triggers: "videodaki odayı 3ds Max'te yap", "bu videodan sahne kur", "ofisi videodan modelle", "fotoğraftan ölçü çıkar", "videodan plan çıkar",
  "kamerayı fotoğrafa eşle", "rebuild this room from a video", "model this place from my phone video", "camera match", "measure from photos".
  Needs the skill max-otomasyon beside it.
---

# From a phone video to a 3ds Max + Corona scene

Learned in one long project (a phone video of 3.5 minutes, 478x850, about 1400 objects) and tested again on a small synthetic flat with known sizes. The result there came from **measuring**, not from looking: solve cameras and sizes together, draw model lines over the frames, compare numbers, patch in rounds.

Own files are named relative to `${CLAUDE_SKILL_DIR}`. The workers for 3ds Max come from the neighbour skill: `${CLAUDE_SKILL_DIR}/../max-otomasyon`. **Read its SKILL.md first** (start of a job, `max_is.ps1`, traps of PowerShell and MAXScript).

```powershell
$a = "${CLAUDE_SKILL_DIR}/araclar"; $m = "${CLAUDE_SKILL_DIR}/../max-otomasyon/araclar/max_is.ps1"
& "$a/sinama.ps1" -Kok D:\is\sinama      # once per computer, under a minute: all measuring tools against a known truth, last line SINAMA TAMAM
```

## First message to the user (one message, then start)

1. The original video file (not a copy that a messenger shrank). Search the disk yourself first: `*.mp4, *.mov, *.mkv, *.webm` of the last days in Downloads, Desktop, Documents, Videos.
2. **One measured length**, for example the longest wall or a door leaf. It fixes the scale of everything. Without it the scale rests on standard product sizes.
3. Which texture sites, libraries and folders may be used, in which order, and where they are signed in. Never create an account or sign in for them.
4. Which 3ds Max version they will open the scene with.
5. If they mention walking through it: in the Max viewport (viewport shading) or in rendered quality in a browser (skill `corona-web-gezinti`, a day or more of machine time)?

Do not wait for the answers: frames, contact sheets and the camera solve need none of them. Say what you assume.

## Order of work

| Step | Do | Tool | Read |
|---|---|---|---|
| 1 | Work folder on a big drive, start one Max worker now | `max_is.ps1` | max-otomasyon |
| 2 | Frames every 0.5 s; contact sheets of the **whole** video | `kare_cikar.ps1`, `kontak.ps1` | `referans/01` |
| 3 | Per room: list **every** second in which any part of it is seen; object list with "seen at / size known / size guessed"; plan sketch with axes | `kontak.ps1 -No ...` | `referans/01` |
| 4 | Sharpest frame of each stretch; read corner pixels from enlarged ruler crops | `keskinlik.ps1`, `cetvel.ps1` | `referans/01`, `02` |
| 5 | **Solve all cameras and all sizes in one system**, also frames that show two rooms through a door | `demet.ps1 -Tara -Yaz` | `referans/02` |
| 6 | Draw the solved lines over frames that were not used for them. Only when they fit, model | `ustbin.ps1`, `izdus.ps1` | `referans/02` |
| 7 | Scene folder, one script per room, sizes by name (`OL_xDogu`), first build | `sahne_kur.ps1`, `kamera_ms.ps1`, `derle_ciz.ms` | `referans/03` |
| 8 | Render from the solved cameras, lay over the frames; correct the shell before any furniture | `yan.ps1` | `referans/03` |
| 9 | Window light, then exposure per camera by number | `olcum.ps1 -Yaz` | `referans/05` |
| 10 | Large furniture, floors, real textures, then small things, glowing things last | `model_hazirla.ms`, `corona_kutuphane.ms`, `ustten.ps1`, `duzle.ps1` | `referans/04` |
| 11 | Rounds: list all differences with two numbers each, one patch, rebuild, render only affected cameras | `yan.ps1`, `renk.ps1`, `olcum.ps1` | `referans/06` |
| 12 | Presentation cameras and plan small and early; reviewer; delivery check in another process | `kontrol.ms` | `referans/06` |

Small example that runs through steps 5 to 9 and 12: `sinama.ps1`, then `sahne_kur.ps1 -Ornek`, `kamera_ms.ps1`, `derle_ciz.ms`. Look into its files before you write your own.

## Fixed conventions

- cm; x east, y north, z up; yaw 0 = north, + = east; pitch + = up. The solver, the projection tools and `coCam` in 3ds Max use the same formulas; a Max render of the example lay on the projected picture with 0.0 px median shift. Never convert poses by hand.
- One id everywhere: frame `kareler\f_0855.jpg` (second 85.5) = camera `0855` = Max camera `Video_0855` = render `Video_0855.png`.
- `<Kok>\video.json` holds image size, focal length, camera poses, exposure and solved sizes. Tools read and write it; `kamera_ms.ps1` turns it into a scene script. Nothing is typed twice.
- Work folder: `video.json`, `kareler\`, `olcum\` (pick lists, sheets, measurements), `sahne\` (this is delivered: `build.ms`, `scripts\`, `maps\`, `modeller\`), `render\r1, r2 ...` (a new folder per round), `max\` (workers).

## Decisions

| Question | Answer |
|---|---|
| How many frames for a solve? | The more shared corners the better: 7 frames gave 10 to 60 cm uncertainty, 22 frames with 157 picks 2 to 20 cm. Count only frames that see the same corners |
| One frame does not fit | Sharper neighbour frame; then doubt the **model** (wrong number of doors, wrong thickness), not the camera |
| Solve one frame alone? | Only as a start value. Single-frame poses were 10 to 30 cm off and hid wrong room sizes |
| Library model or own geometry? | Library model when the enlarged frame shows the same thing; compare several candidates, measure the size, scale on load. Own boxes for built-in furniture |
| Texture from where? | The surface itself (rectified frame) when it is unique; Corona's own library, Poly Haven (CC0, no login), the user's folders; sites with a login only if the user is signed in |
| Render more passes? | Not against grain in glossy floors (that is the bump map) and not against fine speckle (that is a denoiser setting) |
| Colour looks wrong | Measure the same patch in 2 to 3 frames. One frame that disagrees is the phone's white balance |
| Ask a second AI? | For structure, object lists and a differences list of at most five points. Never for sizes or counts. Check each remark in the frame |

## Costliest traps

| Trap | What it cost | Rule |
|---|---|---|
| Rooms modelled before all cameras were solved together | rooms 22 to 44 cm wrong, found in round 26 of 39 | step 5 before step 7 |
| Judging side by side | a counter 6 cm too low survived four rounds | third row of `yan.ps1` and lines with `ustbin.ps1`, enlarged |
| Not looking at all frames of a room first | "a bench" was an L-shaped sofa, 3 shelves were 5; rebuilt at the end | step 3 |
| Guessed standard sizes (60x60 tiles, 3 doors) | textures and cabinets made twice | `ustten.ps1` and counting in an enlarged crop before modelling |
| Different 3ds Max version | the same scene half a stop darker and too saturated: Max 2025 starts in OCIO colour mode, 2024 in gamma mode | `build.ms` sets gamma mode; check the mode when you render foreign scenes |
| Bump map on glossy floors | 4 rounds, 30 to 45 min; happened with three materials | joints and variation into the roughness map |
| Lights tuned by eye while exposure still moved | outside picture changed 4 times | lights, then EV by number, then glowing things |
| Build works in the old session only | would have failed on the user's computer | `build.ms` declares all names; build once in a fresh worker (`-Dur`, then again) |
| Texture overwritten while a worker renders | three sessions died within a minute (believed cause) | new file name |
| Images fill the conversation | context full about every 20 to 30 min, values lost | sheets instead of single pictures, crops instead of frames, every value into a file at once |

## Tools in `araclar/`

The comment at the top of each file explains it; read it before the first use. All take `-Kok <work folder>` (or `$env:SAHNE3D_KOK`).

| File | Use |
|---|---|
| `kare_cikar.ps1` | frames from the video, no ffmpeg; writes `video.json` |
| `kontak.ps1`, `keskinlik.ps1`, `cetvel.ps1` | contact sheets, sharpness, ruler crops in original pixels |
| `demet.ps1` | cameras and sizes in one solve, with uncertainties and worst picks |
| `izdus.ps1`, `ustbin.ps1` | pixel to world and back, triangulation; lines and boxes drawn over frames or renders |
| `ustten.ps1`, `duzle.ps1` | floor or wall seen straight on with cm grid; four-corner picture rectified |
| `yan.ps1`, `olcum.ps1`, `renk.ps1` | frame/render/blend sheet; exposure, colour ratio, speckle; colour of patches |
| `kamera_ms.ps1`, `sahne_kur.ps1` | solved cameras as scene script; scene folder with or without the example |
| `sahne_lib.ms`, `build.ms` | building functions (header = list) and the build itself; both are copied into the scene |
| `derle_ciz.ms`, `kontrol.ms` | worker jobs: build and render cameras; delivery check |
| `model_hazirla.ms`, `corona_kutuphane.ms` | worker jobs: downloaded model to clean mesh; search Corona's installed material library |
| `sinama.ps1`, `sinama_lib.ms`, `ornek\` | self tests and the two-room example |

One round, as commands:

```powershell
& "$a/kamera_ms.ps1" -Kok D:\is
& $m -Kok D:\is -K A -Job "$a/derle_ciz.ms" -Sec 560 -Log D:\is\render\r7\A.txt -Deger @{
  SN_SAHNE='D:\is\sahne\build.ms'; SN_KAMERA=@('Video_0855','Video_1040','Plan_*'); SN_KLASOR='D:\is\render\r7\'; SN_GECIS=12; SN_OLCEK=0.7 }
& "$a/yan.ps1" -Kok D:\is -Cizim render\r7 -Out olcum\y7.png      # open it and look; last line of A.txt before the renders must be SONUC: TEMIZ
& "$a/olcum.ps1" -Kok D:\is -Cizim render\r7
```

## When to open which reference

- `referans/01-video-ve-kareler.md`: before touching the video; codec trouble; what to note per room; second AI and chat pages.
- `referans/02-kamera-ve-olcu.md`: before the first pick; when a solve does not fit; reading uncertainties; scale; limits (lens distortion).
- `referans/03-sahne-betikleri.md`: before writing the first room script; naming, build log, how to measure and model repeated shapes.
- `referans/04-malzeme-doku-varlik.md`: before the first material, texture, model or download; table of values that matched.
- `referans/05-isik-pozlama-render.md`: before placing a light; exposure loop; grain, glare, blown-out rooms; render settings and times.
- `referans/06-tur-ve-teslim.md`: before the first correction round, before asking a reviewer, before delivery.

## What to tell the user at the end

Open points in plain words: parts seen only through glass or from far (give the uncertainty in cm), hidden sides that were invented, screens and texts that are only symbolic, blurred pictures. Which file overwrites their manual work: `build.ms` rebuilds the scene (the old file is kept as `..._onceki.max`, only one generation). Which materials could be replaced if they sign in somewhere.

## Not verified

Photos instead of a video (the tools only need frames named `f_NNNN.jpg` and a `video.json`; one focal length per photo with `f=`, not tried on real photos). Wide-angle lenses: the camera model has no lens distortion. Renderers other than Corona. 3ds Max 2023 (the scene was saved in 2023 format, but built and opened only in 2024 and 2025).
