# Light, exposure, clean renders

`$a` = `${CLAUDE_SKILL_DIR}/araclar`. Corona 13.2. General rules for batch renders, denoiser table and EXR: `${CLAUDE_SKILL_DIR}/../max-otomasyon/referans/max-batch.md`.

## 1. Check the colour mode first

3ds Max 2025 starts in OCIO colour mode, 2024 in gamma mode (measured: `ColorPipelineMgr.Mode` = `#OCIO_Default` and `#Gamma`). The same script then gives another picture: a white wall 202 instead of 241 of 255 (0.56 EV darker in linear light), wood and blue strongly over-saturated. With gamma mode set, both versions gave the same numbers in every measured patch.

`build.ms` sets it. When you render a scene that was not built here, look before you compare: `ColorPipelineMgr.Mode as string` (3ds Max 2023 has no such manager). `kontrol.ms` prints it.

## 2. Order

1. Shell with plain materials, window lights, one weak fill per dark room.
2. Exposure per camera by number (section 4). One correction usually lands within 0.1 to 0.25 EV.
3. Materials. Then exposure again.
4. Glowing things (screens, LEDs, picture outside the window) **last**, in one pass: they depend on the exposure. An LED that is too strong turns white and loses its colour; four rounds of back and forth in the project.

After every moved light or wall: measure again.

## 3. Placing lights

```maxscript
coRectLight [1, 190, 155] 140 130 [1,0,0] 25 "Gun_Pencere" yansir:true      -- centre, width, height, direction it shines, power
coDiscLight [250, 200, 268] 5 8 "Spot_1"                                      -- centre, radius, power; down, yukari:true shines up
```

- **Window light on the INNER face of the opening**, facing in, invisible to the camera. A light 36 cm outside lit frame, bars and reveal far too bright, and three wrong guesses (material, colour) were tried first. After the move nothing blocked it any more: power halved.
- **Which lamp causes it?** One job that switches lamps on one at a time, 0.4 size, 6 passes: about 10 s per picture. Do this before touching a material.
- **Glare of the window on the floor** comes from the light being visible in reflections (`yansir:true`), not from a glossier material and not from a sky picture (both tried, no effect).
- **Glare where the video has none** (glossy cabinets shaded by the person filming): `light.excludeList = nodes`. That removes ALL light of this lamp from them, so add a second lamp at the same place only for them: `g.excludeList = nodes; g.excludeIncludeMod = true`, `visibleRefl = false`.
- **Oval highlights on doors** were the reflection of the window light, although the mesh normals were blamed twice.
- **A neighbour room that is too bright** spoils the first room too. Measure one patch in frame and render, divide the lamp power by the linear ratio (here about 3) instead of nudging.
- **Unknown value:** build once, render three values in one job (142 s for three at half size). The sweep also showed that a lamp pointed the wrong way.

## 4. Exposure per camera

A phone changes its exposure all the time: camera values in one scene ended between -3.3 and +2.3 EV. One global exposure can never match.

```powershell
& "$a/olcum.ps1" -Kok D:\is -Cizim render\r3 -Yaz      # measures and adds the difference to "ev" in video.json
& "$a/kamera_ms.ps1" -Kok D:\is                         # into the scene script; build and render again
```

The number is the median of log2(frame / render) over 24 x 42 cells, linearised, black and blown-out cells ignored. Positive = render too dark.

- Example flat: ten cameras between -0.41 and +0.77 EV, after one round all within 0.12.
- Read `p20` and `p80` too: far apart = a lamp or a surface is wrong, not the exposure. A window or a person filling the picture shifts the median.
- Colour ratios per camera show white balance. Never let one frame decide a material.
- Stop at about 0.25 EV; the video itself is not more constant.
- `coCam` puts a `CoronaCameraMod` with its own exposure on every camera; a renderer-wide exposure then "does nothing".

## 5. Grain: three different causes

| Looks like | Cause | Cure |
|---|---|---|
| speckle everywhere in the saved picture | the denoiser does not reach the file | `denoise_filterType = 2`, `denoise_blendAmount = 0.95` (fine grain 2.4 to 0.7) |
| fine grain on dark flat areas that survives the denoiser | taken for texture | `denoise_sensitivity = 3.0`: gone in 39 s; 48 instead of 12 passes: less, 110 s |
| sandy reflection on glossy floors | fine bump map | no bump, see `04-malzeme-doku-varlik.md` |

`coRender` sets the values of the first two rows and `shading_maxSampleIntensity = 6`. Test on ONE camera with ONE change per picture and compare with `olcum.ps1 -Resim a.png,b.png`. Whether sensitivity 3 removes wanted fine texture elsewhere was not examined.

## 6. Presentation cameras and plan

- Render them small as soon as the rooms stand. The first one was black: the camera stood inside an object. Every one needs its own `ev:`.
- `coCam "Sunum_Salon" [455, 40, 150] -48 -8 0 640 wpx:1280 ev:0.5`: focal length in pixels of a 1280 wide picture (640 = 90 degrees).
- `coPlan zk` cuts the scene just under the ceiling, adds dark caps on the walls and a fill light. For `Plan_*` cameras `derle_ciz.ms` switches this light on and all others off, and restores them afterwards.

## 7. Settings and times

| Purpose | Size | Passes | Time (CPU, two Xeons) |
|---|---|---|---|
| lamp or bump test | 0.4 | 6 | about 10 s |
| correction round | 0.7 of the frame size | 12 | 17 s alone, 35 to 65 s with three workers |
| final video camera | 1.667 | 16 | 45 to 154 s with three workers |
| final presentation 1600x900 | 1.0 | 16 | 200 to 460 s with three workers |

Always a new folder per round. A picture under 4 KB is reported as fault; one of a single colour means camera inside an object, no light, or wrong clip planes.
