# Exposure and tone: getting linear light out of Corona and the finished look into the browser

Open this file before the first bake or measurement of any kind, when the browser picture is "a bit too dark / grey / contrasty", when the scene uses another Corona version, or when you need reference pictures.

## 1. The one mistake that spoils everything: measuring light through the tone curve

With colour mapping on (the normal state of a finished scene, and also of a fresh `Corona()` renderer), Corona writes its light elements **after** the tone curve and cuts them at 1.0.

| Light on a white plane | 0.85 | 8.5 | 85 | 850 |
|---|---|---|---|---|
| `Corona_Diffuse`, colour mapping on | 0.073 | 0.722 | 0.986 | 1.000 |
| `Corona_Diffuse`, correct | 0.141 | 1.412 | 14.13 | 141.3 |

The wrong picture looks plausible. `Corona_DiffuseColor` is not touched, so dividing one by the other hides the fault too. Simply switching colour mapping off is the second mistake: Corona limits each bounced sample (`shading_maxSampleIntensity = 6`) on `radiance * 2^ev`, so **the amount of bounced light depends on the exposure**. Finished picture against a bake at ev 0: 0.78-0.79 in rooms shot at ev 1.3 and 2.2, about 0.91 at ev 1.0, 1.10 at ev -1.35.

Recipe (all tools here use it, function `akDogrusal` in `araclar/aktar/sahne_ortak.ms`):

```maxscript
cr = renderers.current; cr.colorMap_enabled = true; p = cr.colorMap_pipeline
while p != undefined do (
    if isProperty p #colorMappingOperator_simpleExposure then p.colorMappingOperator_simpleExposure = evOfTheRoom
    else if isProperty p #colorMappingOperator_enabled do p.colorMappingOperator_enabled = false   -- every operator, not only ACES
    p = try (p.colorMappingOperator_nextOperator) catch (undefined) )
-- render or bake, then divide the light elements by 2^evOfTheRoom (never the colour elements)
```

- There must be exactly one exposure operator in the chain; the tools stop or warn otherwise.
- A scene camera with `CoronaCameraMod.colorMappingOverride = true` ignores the renderer. Change the pipeline of the camera modifier for camera renders. "The setting has no effect" almost always means this.
- Prove it once: light x 10 gives element x 10 and passes 1.0; the same light gives the same number at every ev.
- One baked room has one ev. Another camera in the room with an ev 0.3-0.5 higher or lower shows bounced light that is up to about 10 % different in Corona. That is a property of the pictures, not a bake fault: do not chase it.

## 2. HDR files out of 3ds Max

| Wanted | Way |
|---|---|
| render elements, unclamped | `(maxOps.GetCurRenderElementMgr()).SetRenderElementFilename i path`, `rendOutputFilename = path; rendSaveFile = true; rendShowVFB = false; max quick render` |
| only the picture, HDR | `render camera:c outputHDRbitmap:true ...`; its elements still end at 1.0 |
| PNG without the switch | passes a 16-bit linear integer buffer: up to 1.65 steps of 255 wrong near black, and the 8-bit conversion of 3ds Max is up to 1.5 steps off. Never fit a curve to it |
| read EXR yourself | `oiiotool in.exr --scanline --compression none -d float -o out.exr` (in the 3ds Max folder); Max writes tiled, compressed half float |

## 3. The curve

`displayed = pow(clamp(ACES_OT(radiance * 2^ev), 0, 1), 1/2.2)`; code in `araclar/ton/ton.glsl` (`coronaTon`, with dithering `coronaTonKum`, clamp of glossy reflections `coronaYansimaKirp`). Needs `highp`. 0.39 ms per frame at 1920x1080 on a Radeon RX 580.

Not the same thing, although both look close:

| Shortcut | Error |
|---|---|
| three.js `ACESFilmicToneMapping` | same fit, but divides the input by 0.6 |
| sRGB output instead of pure 1/2.2 | up to 8.5 steps darker in the shadows, 1 step brighter in the middle |
| 64^3 lookup table | up to 10.4 steps, and slower than the formula |

So: `renderer.toneMapping = NoToneMapping`, no colour space chunk, the result goes straight to the canvas.

**Which scenes it fits.** Simple exposure + ACES OT with the other operators neutral (white balance 6500 K, tint 0, contrast 1, saturation 0). Corona has more operators (tone curve, LUT, filmic, highlight compression, photographic exposure, lift/gamma/gain, vignette, other ACES types). `aktar.ps1` prints `UYARI RENK ESLEMESI <camera>` when one is active and not neutral.

### Scenes in OCIO colour mode (3ds Max 2025)

3ds Max 2025 creates every new scene in OCIO mode and stores the mode in the file. The picture then has other texture colours and another display transform (example scene: 63 of 255 and 1.8 EV away from gamma mode). Everything here works in gamma 2.2, so the stages switch the opened copy, reopen its bitmaps and print `UYARI RENK YONETIMI`. `ton_dogrula.ps1` passes in both modes, because it compares before the display gamma: it is no test for this.

Consequence: pictures that were rendered in OCIO mode are **not** a reference for the walk. Ask the user which look counts.

1. Gamma look accepted: save a gamma copy, make it the `sahne` of `proje.json`, look through its textures, set the lights if needed, render the finished pictures again from it.
2. The OCIO look must stay: not supported. The curve and the reading of the textures would both have to be rebuilt.

```maxscript
-- job for max_is.ps1; -Deger @{ PR_SAHNE='D:/is/ev.max'; YENI='D:/is/sahne/ev_gama.max'; ORTAK='<skill folder>/araclar/aktar/sahne_ortak.ms' }
global PR_SAHNE, YENI, ORTAK
fileIn ORTAK; akYukle(); saveMaxFile YENI useNewFile:false quiet:true
```

### Another Corona version or another look

```powershell
& "${CLAUDE_SKILL_DIR}\araclar\ton\ton_dogrula.ps1" -Kok D:\is      # about a minute, result in olcum\ton\ton_dogrula.txt
```

It opens the scene, renders 192 self-lit patches (2^-9 to 2^7, random colours) in front of up to three cameras once linear and once with the camera's own chain, and compares the formula with the second picture. The scene is not saved.

| Result | What to do |
|---|---|
| `GECTI` (largest difference at most 0.25 of an 8-bit step) | nothing |
| `KALDI`, the line `boru hatti` shows an active extra operator | ask the user which look counts. Either neutralise the operator in the scene and render the pictures again, or add this operator to `ton.glsl` in the same order as the chain and to `Get-Ton` in `ton_dogrula.ps1`, then run again |
| `KALDI` with neutral operators | the curve of this version differs. The log `veri\ton_dogrula.log` holds pairs (linear in, picture out before gamma): test first a gamma or a scale, one channel on grey patches, then the matrices. Do not tune lights before this passes |

A new operator is one function between exposure and `coronaAcesOt`; the operator order in the log runs from the last to the first applied. Check it with patches of saturated colours, not with grey only.

## 4. Linear reference pictures

```powershell
& "${CLAUDE_SKILL_DIR}\araclar\ton\referans.ps1" -Kok D:\is [-Gecis 24] [-Olcek 0.75] [-Kamera "Sunum_0*"]
```

Writes per camera, half float, exposure divided out: `ref\lin_` everything, `dif_` diffuse, `yan_` reflection, `kir_` refraction, `gec_` translucency, `isi_` emission, `alb_` source colour. `lin = dif + yan + kir + gec + isi` (measured to 0.2-0.5 %).

Why they are worth the render time: the comparison against the finished picture says only "too bright". The parts say which half of the renderer is wrong: light (`dif / alb`), reflection, glass or tone. Make them before the viewer exists, and compare baked light only with `dif_`.

Measure the noise floor of the method too: the same camera rendered twice differed by 0.53 of 255, tone-mapped references against the finished PNGs by 1.13 of 255 (mean of nine cameras). No viewer can score better.

## 5. Tested

| Test | Result |
|---|---|
| formula against 786,432 colour channels, input 2^-13 to 2^12 (Corona 13 Hotfix 2) | mean difference 0.00001, largest 0.019 of an 8-bit step |
| `ton_dogrula.ps1`, example scene, 3 cameras with ev 1.0 and 1.8 | largest difference 0.000, `GECTI` |
| `referans.ps1`, example scene, 800x450, 24 passes | 7 parts for 3 cameras |
| both tools in 3ds Max 2025 | same results |
| OCIO scene switched by the stages against the scene built in gamma mode, 3 cameras | 0.4-0.7 of 255, also for the saved gamma copy opened again |

To compare finished pictures (viewer against the Corona PNG: mean difference, exposure offset, SSIM, sheet with the worst places) use `${CLAUDE_SKILL_DIR}/../max-otomasyon/araclar/karsilastir.ps1`.

Not tested: other Corona versions; scenes with a non-neutral extra operator (the warning was tested, an extended curve was not); the reflection clamp for light seen through glass.
