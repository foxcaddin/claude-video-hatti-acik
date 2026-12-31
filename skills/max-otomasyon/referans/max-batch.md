# 3ds Max in batch mode, and Corona from a script

Numbers: 3ds Max 2024 + Corona 13.2 unless noted, two 14-core Xeons (56 threads), 128 GB, Radeon card. "Measured" = by us; "believed" = fits all signs, cause not proven.

Contents: 1 workers · 2 reading the answer · 3 rules for jobs · 4 saving a Corona render · 5 linear and HDR · 6 denoiser · 7 exposure · 8 finding causes, saving time · 9 saving and checking the scene · 10 C# inside Max · 11 foreign files and Corona's library

## 1. Workers

`3dsmaxbatch.exe` starts a complete 3ds Max for one script and ends. `max_is.ps1` starts it once per letter with `worker.ms`, an endless loop that waits for a job file.

| What | Time |
|---|---|
| Start of a session | 45 to 51 s on a free machine, 80 s busy, 151 s two at once on a busy machine |
| Small job in a running session | 0.02 to 4 s |
| Scripted scene, 1000 to 1460 objects, about 1.1 M faces, build and save | 10 to 20 s |
| Same camera alone / with three workers busy | 17 s / 38 to 50 s |
| 27 final pictures (1600x900 and similar, 16 passes) on three workers | 29 min |

- Files under `<Kok>\max\w<K>`: `hazir.txt` ready line, `running.ms` the job that runs, `bitti.txt` result, `yer.txt` place of the error, `out.txt` complete output of 3ds Max (UTF-16 without BOM), `pid.txt` process ids with start times. The job is written under another name and renamed, so a half-written job is never read.
- Values: `-Deger @{ AD=value }` arrive as MAXScript globals. Names of the previous call that are missing now are set to `undefined`. All OTHER globals of earlier jobs stay (section 3).
- Globals for every job: `WK_KOK` (work folder WITH a trailing backslash: `WK_KOK + "sahne\\x.max"`), `WK_LOG` (path from `-Log`), `WK_JOB`.
- A `messageBox` in batch mode returns at once and does not block (measured).
- Default is the newest installed 3ds Max. A scene saved by a newer version cannot be opened by an older one: choose the user's version with `-Max "C:\Program Files\Autodesk\3ds Max 2024"` or save with `saveAsVersion:2023`.
- Restart workers before final renders and after a day of use. One session crashed inside Corona (`0xc0000005` in `Corona_Release.dll`) after dozens of builds; the same job ran in a fresh one.

## 2. Reading the answer of `max_is.ps1`

| First line | Meaning, next step |
|---|---|
| `A bitti: OK` | the script ran to its end. Errors that the job caught itself are in the log: look for `HATA` |
| `A bitti: HATA ...` + `YER: file satir n` | uncaught error or syntax error with file, line and source text. Run-time errors show two lines, the fault is in one of them |
| `A suruyor` | still working; next lines give seconds and processor seconds. No processor time for 15 s or more = probably hanging |
| `ISCI COKTU` | 3ds Max is gone; newest minidump is listed. Give the job again, a new session starts by itself |
| `ISCI ACILMADI` | not ready within `-Acilis` seconds (default 240); look at `out.txt`. On a new computer: licence or first-start question |
| `DISK DAR` | the system drive has fewer than `-EnAzDisk` GB free (default 3); the job was not given. Look every 2 minutes, start no other 3ds Max meanwhile, tell the user what fills the drive (`uzun-isler.md`, section 5) |
| `MAX DIYOR (3x): ...` | new warnings and errors from Max's own output. **Read them.** Missing textures, denoisers that do not work and memory problems appear only here |
| `(log ESKI ...)` | the log is older than the job: the job never reached its first line |

A session that dies takes the job with it. Pictures written by an earlier, orphaned process look like new ones: compare file times with the start of the job.

## 3. Rules for jobs

- Start from `is_iskeleti.ms`: everything in functions, the last line starts them. MAXScript compiles top-level code piece by piece, so a syntax error below a slow render shows only after the render.
- First statement writes a log line. Put the least tested part first, or in its own `try`; a typo at the end cost a 309 s job.
- `if X == undefined do X = 5` keeps the value of the previous job. Set values explicitly or pass them with `-Deger`.
- Functions called before their file is loaded work in an old session and fail in a new one. First lines of the first file: `global` with all function and material names. Then build in a fresh session and compare object counts.
- Fixed random seed (`seed 4711`) at the start of a build, otherwise two workers produce different scenes.
- `with undo off ( with redraw off ( ... ) )` around a build.
- Cameras and lights belong in the scene script, not in a job file; the scene is rebuilt from zero every time.
- Each worker saves its own test scene file. Shared result files: write under a temporary name, then rename.
- Never overwrite a texture that a rendering session may use. Three sessions died within a minute after that, with "Failed to allocate filter tables for this bitmap. Not enough memory" and 112 GB free (believed cause). Use a new file name and point the material to it.

## 4. Saving a Corona render

```maxscript
-- no outputfile: -- with Corona in batch mode it writes an empty picture (measured: 320x240, 710 bytes, transparent black)
local bm = render camera:c outputwidth:w outputheight:h vfb:false quiet:true outputHDRbitmap:(uz == "exr")
bm.filename = yol; save bm; close bm
```
- Check more than existence: file size and the spread of pixel values. A picture of one single colour = camera inside an object, no light, or wrong clip planes.
- Reading Corona's frame buffer in batch (`vfb:true`, then the VFB image) gives an empty 64x64 picture.
- There must be a limit. `progressive_passLimit = 0` with no time and no noise limit never ends; that is also the default of a new `Corona()`.
- Names of a new `Corona()` in 13.2: `shading_primarySolver` 1, `shading_secondarySolver` 2 (1 = path tracing, 2 = 4K cache), `shading_maxSampleIntensity` 20, `progressive_passLimit` 0, `denoise_filterType` 0, `denoise_blendAmount` 0.65, `denoise_sensitivity` 1.0, `image_prefilter_type` 7, `colorMap_enabled` true. Light visibility: `visibleDirectly`, `visibleRefl`, `visibleRefr`. Remembered names were wrong five times in one session: use `incele.ms`.
- Test with `isProperty obj #name` before setting; `render_listesi.ms` refuses unknown names in `RL_AYAR`.

### Colour mode of 3ds Max 2025

`ColorPipelineMgr.Mode` (3ds Max 2024 and later, wrap it in `try`) is `#OCIO_Default` in every new scene of 2025 and after every `resetMaxFile`, `#Gamma` in 2024. It is stored in the `.max` file; a file from 2024 opens in gamma mode in 2025. All tools of this package assume gamma 2.2; `render_listesi.ms` renders a scene in the mode it was saved with.

| Measured with the two-room example, Corona 13.2 | Result |
|---|---|
| same build script, 2025 in OCIO mode against 2024 | textures written by the script differ; pictures 18 to 20 of 255 off, 0.27 EV darker |
| same build script, 2025 in gamma mode against 2024 | 0.2 to 0.4 of 255 (that is noise) |
| one file, OCIO against gamma mode | 63 of 255, 1.8 EV |

- Building a scene: directly after `resetMaxFile` write `try ( if ColorPipelineMgr.Mode != #Gamma do ColorPipelineMgr.Mode = #Gamma ) catch ()`.
- Switching a loaded OCIO scene: the switch alone is not enough. Maps opened with `gamma:1.0` (normal, roughness) still say 1.0 but are read as 2.2 (value 127 came back as 55; in OCIO mode itself it was 64). Release and reopen them in the same job:

```maxscript
fn gamaKipi = (
  ColorPipelineMgr.Mode = #Gamma
  local acik = for b in (getClassInstances Bitmaptexture) where b.bitmap != undefined and (doesFileExist b.filename) collect #(b, b.filename, b.bitmap.gamma)
  for q in acik do q[1].bitmap = undefined
  freeSceneBitmaps(); gc light:true
  for q in acik do q[1].bitmap = openBitMap q[2] gamma:q[3] )
```
  After that the pictures agreed with a scene that was built in gamma mode (0.4 to 0.6 of 255). A copy saved afterwards opens correctly in a fresh session. `CoronaBitmap` maps are not covered.

## 5. Linear light and HDR files

Needed for every measurement, bake and comparison of light. A tone-mapped picture looks plausible and is wrong: light 0.85 / 8.5 / 85 / 850 gave 0.073 / 0.722 / 0.986 / 1.000 instead of 0.141 / 1.412 / 14.13 / 141.3.

1. `renderers.current.colorMap_enabled = false`, **and**
2. on every camera with a Corona camera modifier `colorMappingOverride = false`; that modifier wins over the renderer.
3. `outputHDRbitmap:true` in the render call. Without it Max renders into a 16 bit integer buffer that ends at 1.0.
4. Save as `.exr`. Max writes half float, tiled and zipped.
5. Proof: multiply one light by 10; the value must rise by 10 and pass 1.0. `exr_bak.ps1` prints the maximum; a maximum of exactly 1.0 means not HDR.

`render_listesi.ms` does 1 to 4 with `RL_UZANTI='exr'; RL_DOGRUSAL=$true` and puts both switches back afterwards.

Render elements stay clamped at 1.0 with `render camera:`. HDR elements only this way:
```maxscript
local re = maxOps.GetCurRenderElementMgr()
re.SetRenderElementFilename 0 "D:\\is\\lin\\diffuse.exr"
rendOutputFilename = "D:\\is\\lin\\beauty.exr"; rendSaveFile = true; rendShowVFB = false; max quick render
```
Baking (exposure of the room, clamping of indirect light) belongs to `corona-web-gezinti`.

EXR from Max is not readable for simple readers. `exr_bak.ps1` converts with `oiiotool a.exr --scanline --compression none -d float -o b.exr`. More with `oiiotool` (in the folder of Max 2024 and 2025, not 2023): JPG/PNG preview needs `--ch 0,1,2`; `--cut 20x20+100+40 -o t.exr` and `--stats t.exr` in two calls, together they print nothing.

## 6. Denoiser in the saved file

Test on one bright and one dark area of the FIRST saved picture. Measured with Corona 13.2, 640x360, 6 passes, `denoise_blendAmount` 1.0; "grain" is a fine-detail number, lower is smoother:

| `denoise_filterType` | `image_prefilter_type` | Grain | Remark |
|---|---|---|---|
| 0 off | 7 (default, high quality) | 20.6 | |
| 0 off | 1 | 32.7 | |
| **2** Corona High Quality | 7 | 0.25 | works with the default filter: the safe choice |
| 2 | 1 | 0.33 | |
| 4 NVIDIA | 7 | 20.4 | no effect without an NVIDIA card: "Failed to initialize NVIDIA AI denoiser", nvcuda.dll missing |
| 5, 6 (AI) | 7 | 3.5 to 3.6 | warning "Using high quality pixel filtering with AI denoising or upscaling is not supported" |
| 5, 6 (AI) | 1 or 2 | 0.24 to 0.25 | no warning |

- `denoise_blendAmount` 0.65 (default) leaves noise in; 0.95 to 1.0 for finished pictures.
- Fine speckle that survives on dark flat areas: `denoise_sensitivity = 3.0` removed it in 39 s, 48 instead of 12 passes needed 110 s. Whether 3.0 removes wanted fine texture elsewhere was not examined.
- Single bright pixels: `shading_maxSampleIntensity` 6 instead of 20 (it also clamps strong indirect light).
- Speckle in every picture is general sampling noise. Do not hunt for a guilty lamp, glass or plant before the denoiser has been proven to work.

## 7. Exposure per camera

```maxscript
-- m = the CoronaCameraMod of the camera, ev = exposure in stops
m.colorMappingOverride = true
local p = m.colorMappingPipeline
while p != undefined do (
  if isProperty p #colorMappingOperator_simpleExposure do p.colorMappingOperator_simpleExposure = ev
  p = (try ( p.colorMappingOperator_nextOperator ) catch ( undefined )) )
```
A renderer-wide setting that "does nothing" is usually overridden by this modifier. Get `ev` from numbers: `karsilastir.ps1` prints the median offset (column EV); one measured correction usually lands within 0.1 to 0.25.

## 8. Finding causes and saving machine time

- One camera, small, one change per picture. Decide what each result would mean before rendering.
- Unknown value: build once and render three values in a loop inside one job (142 s for three at half size) instead of one round per guess.
- Which lamp causes it: switch lamps on one at a time at 0.4 size and 6 passes (about 10 s each).
- Before more passes ask what they cost; before writing an own noise filter ask how many passes the machine delivers in the same time.
- Two renders of the same camera differ by about 0.5 of 255 (mean): that is the floor below which a comparison says nothing.

## 9. Saving and checking the scene

- `saveMaxFile f saveAsVersion:2023 quiet:true` when the user has an older version; `loadMaxFile f quiet:true useFileUnits:true`; set `units.SystemType = #centimeters; units.SystemScale = 1.0` at the start of a build.
- A session that built the scene cannot prove that the file is complete. Open it in ANOTHER worker and print missing files, files outside the project folder, objects without material, empty objects, cameras, lights that are on, renderer, unit. Ready-made job: `../../videodan-max-sahnesi/araclar/kontrol.ms` (`KN_SAHNE`).
- Render again every picture whose file time is older than the `.max` file.
- The build script overwrites manual work of the user in the same file: save rebuilt scenes under a new name, or say it clearly in the hand-over and at the top of the script.
- Paths of textures inside the `.max` are absolute. After moving the folder keep a junction at the old place (`klasor_tasi.ps1`) or rewrite the paths.

## 10. C# inside 3ds Max

- `dotNet.loadAssembly` locks the DLL until 3ds Max ends, and an old version stays active. Name the DLL after a hash of its source, pass the path as a value, restart the worker when it changed.
- Compile first, check the exit code, stop on failure. Otherwise the test runs with the old DLL and misleads.
- Catch everything in the entry point and return `ex.ToString()` as text; MAXScript shows only "Known system exception".
- Create nodes in MAXScript and fill them from C#: `o = Editable_Mesh()`, pass `o.inode.handle`, in C# `GetINodeByHandle(h).ObjectRef as ITriObject`. Nodes created in C# crashed later in `light.excludeList` (access violation). 490,000 vertices filled in 1.5 s with `Marshal.Copy`.

## 11. Foreign `.max` files, Corona's own library

- Downloaded `.max` files can carry scripts. Search the raw bytes for `CRP_`, `ALC`, `ADSL_BScript`, `PropertyParametersLocal`, `vrdematclean`, `DOSCommand`, `fileIn`, `execute`. A short word can be chance; prefer another format of the model then.
- Open them in a separate worker, take `snapshotAsMesh`, bring it to the wanted origin, flip the normals if the matrix is mirrored, number material ids, save a one-object file. The source stays untouched.
- Corona installs a material library (`materials` folder inside its program folder, with `library.mat` and textures). It needs no login and is a good second source for wood, stone and fabric.

## Not established

Why `outputfile:` writes an empty picture; why one worker died while starting; the cause of the crash in the old session; behaviour with other renderers.
