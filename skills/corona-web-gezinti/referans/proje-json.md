# `proje.json`: the only scene-specific file

Open this file when you start a new scene, when a stage complains about `proje.json`, or when you want to know what a `<Kok>` folder contains.

One work folder `<Kok>` per scene, on a drive with space (not C:). Everything a tool must know about the scene stands in `<Kok>\proje.json`. If you feel the need to edit a tool for a scene, a field is missing here: tell the user instead of hard-coding.

Working example: `${CLAUDE_SKILL_DIR}/ornek/proje.json` with `ornek_sahne.ms` (two rooms, built by a script).

Units: cm, Max axes (x east, y north, z up). Names: object patterns use `*` and `?`, upper and lower case are equal. Save as UTF-8. Relative paths start at `<Kok>`; write `/` or `\\`.

## 1. Minimum

```json
{ "sahne": "D:/is/ev.max",
  "odalar": [ { "no": 1, "ad": "Salon", "dikdortgenler": [[0,0,500,400]], "zAlt": 0, "zUst": 270, "ev": 1.0 } ] }
```

This runs through all stages. Then add what the scene needs.

## 2. Fields for export, tone and bake

| Field | Meaning | Missing |
|---|---|---|
| `sahne` | the `.max` file; opened, never saved | error |
| `max` | 3ds Max folder. Set it when several versions are installed: the scene must open in it and Corona must exist for it | newest installed version |
| `referans` | folder of the finished pictures (same names as the cameras) | "" (not used by export and bake) |
| `atla` | objects and lights that do not belong to the walk: plan covers, guides, cutaway lids | `[]` |
| `ayriGrup` | `[{ "ad": "mutfak", "desen": ["Mutfak_*"] }]`, objects named in the include / exclude list of a light; section 3 | `[]` |
| `bitki` | plants: leaves get light per vertex instead of thousands of tiny charts | `[]` |
| `disari` | what is seen through windows: not a wall, not a floor, no room | `[]` |
| `gecilir` | objects the walker may pass through (curtain, open door leaf); affects only the collision map | `[]` |
| `kameralar` | name pattern of the presentation cameras: references and comparison use them | `Sunum_*` |
| `kameraBoyut` | `[width, height]` of their pictures in pixels | `[1280, 720]` |
| `odalar` | rooms, see below | error |
| `pisirme` | bake settings, see below | defaults |

### `odalar[]`

| Field | Meaning | Missing |
|---|---|---|
| `no`, `ad` | number (key in the app) and unique name, any letters | order, `Oda n` |
| `dikdortgenler` | `[[x1,y1,x2,y2], ...]`, x2 > x1, y2 > y1. Split at the middle of shared walls and in door openings; an L-shaped room has two | error |
| `zAlt`, `zUst` | floor and ceiling height | 0, 270 |
| `ev` | exposure of the room's Corona camera. **Bake and tone depend on it**; read it from the camera, do not guess | 0 with a warning |
| `baslangic` | `[x, y, yaw]`, start point (yaw 0 = north, + to the east). Also the seed of the walkable area | largest free area |

- Rooms with the same `ev` are baked together. Fewer different values = fewer pictures = less time. Between a camera and a bake that differ by 0.3-0.5 EV the light differed by about 10 % (median).
- Check the rectangles against a section of the walls at about 120 cm, not against the drawing.

### `pisirme`

| Field | Meaning | Default |
|---|---|---|
| `sayfa` | side of a light page: 512, 1024, 2048, 4096 | 2048 |
| `sayfaSay` | number of pages, 1-6 (limit of the viewer). 0 = as many as the wanted density needs | 0 |
| `yogunluk` | density. 1 = floors 0.6, table tops 0.7, walls 1.0, ceilings 1.5 cm per texel, small parts finer; 2 = twice as fine | 1.0 |
| `gecisDeneme` | passes of the trial run | 8 |
| `gecisSon` | passes of the final, shared by all its runs | 40 |
| `kosu` | runs of the final. 2 lets you measure noise; more runs only repeat the scene setup | 2 |
| `isciler` | letters of the 3ds Max workers, one session each | `["P","Q"]` |

Page size: a full scene with 7 rooms and 1.1 M triangles used 4 pages of 2048; the example (two rooms, 32 m2) uses 4 pages of 1024. One 2048 page costs 5.25 MB of BC6H and 3 MB of direction map in the app.
Workers: each keeps the whole scene in memory. Two were used on 56 threads; other combinations were not measured.

## 3. `ayriGrup`: lights with include or exclude lists

The bake merges all objects of one exposure into one mesh. A light list can only name whole meshes, so every object that appears in a list must stay in a group of its own.

1. Run `aktar.ps1`. It prints each listed object that is in no group (`UYARI IZINLI LISTEDE AMA AYRIGRUPTA DEGIL`) and each list that holds only a part of a group.
2. Make one entry per set of objects that all lights treat alike. Light A excludes the kitchen units, light B lights only a picture: two groups. Zero groups is fine.
3. `ad`: ASCII letters, digits, `_`; it becomes part of file names. An object belongs to the first group that matches.

Without the groups the bake lights objects with lamps that never touch them in the scene. The tools only warn; the picture looks plausible and is wrong in these places.

## 4. Fields for the viewer

`baslik`, `duzlemler` (planar mirrors), `sondalar` (reflection probes), `gezinti.*` and some more fields inside `odalar[]`: see `goruntuleyici.md`, section 2.

`duzlemler[].d` is the distance along the normal: a point p lies on the plane when `dot(p, normal) = d`. Example: a mirror on the north wall looks south, its glass lies at y = 398.1: `"normal": [0,-1,0], "d": -398.1`. `veri_hazirla.ps1` prints ready lines for surfaces that probably need one (`duzlem onerisi`). `malzeme` holds material names as in `ham\sahne.json` (the second material of an equal name is called `Name#2`).

## 5. What lies in `<Kok>`

| Folder | Content | Can be deleted |
|---|---|---|
| `proje.json` | this file | no |
| `ham\` | exported scene, stage 1 (`aktarim.md`) | only to export again |
| `ref\` | linear reference pictures (`ton.md`) | after the last comparison |
| `veri\engel_haritasi.bin` | collision map (`aktarim.md`) | no, the viewer needs it |
| `veri\atlas\` | frozen layout, files of the bake scene | not before the last bake |
| `veri\pisme\` | baked pictures `<set>_r<run>.exr` + `.gecis.txt` | not before the last `isle.ps1` |
| `veri\pisir\`, `veri\*.log` | queues, logs | yes |
| `isik\` | light data for the viewer (`pisirme.md`) | no |
| `olcum\` | check results and pictures | yes |
| `max\` | workers `w<letter>`, `pisirme.max`, compiled helpers `derleme\` | after the last bake |
| `uygulama\` | the finished app | no: this is the delivery |

## 6. Order of the stages

```powershell
$s = "${CLAUDE_SKILL_DIR}\araclar"
& $s\aktar\aktar.ps1 -Kok D:\is              # scene -> ham, checked; collision map
& $s\ton\ton_dogrula.ps1 -Kok D:\is          # does the tone formula fit this Corona version and these cameras
& $s\ton\referans.ps1 -Kok D:\is             # linear references
& $s\pisir\pisir_hazirla.ps1 -Kok D:\is      # layout, bake scene
& $s\pisir\pisir.ps1 -Kok D:\is -Deneme      # trial bake
& $s\pisir\isle.ps1 -Kok D:\is               # light files + checks; look at the pictures, build the viewer with it
& $s\pisir\pisir.ps1 -Kok D:\is              # final bake, same layout
& $s\pisir\isle.ps1 -Kok D:\is
& $s\goruntu\veri_hazirla.ps1 -Kok D:\is     # app
```

What must be repeated after a change:

| Changed | Repeat |
|---|---|
| object moved, material, light, `atla`, `ayriGrup`, room rectangles | everything from `aktar.ps1`; `pisir_hazirla.ps1 -Yeniden` |
| `ev` of a room, `sayfa`, `sayfaSay`, `yogunluk`, `bitki` | from `pisir_hazirla.ps1 -Yeniden` |
| number of passes | `pisir.ps1`, `isle.ps1` |
| `gecilir`, `baslangic` | `aktar.ps1 -YalnizHarita`, viewer data |
| `duzlemler`, `sondalar`, `gezinti`, `baslik` | viewer data only |

The bake tools refuse to go on when geometry, page size, room `ev` or `ayriGrup` no longer fit the frozen layout. A changed **light or material colour is not noticed**: repeat the stages yourself.

A stage script started as a child process with its output captured (`powershell -File ... | ...`) does not return while a 3ds Max worker that it started is still open, because the worker inherits the pipe. By default every stage closes its worker; do not combine such a call with `-MaxAcikKalsin` or `pisir.ps1 -Sure`.

## 7. Try the chain on the example first

On a new computer this shows within about 30 minutes whether 3ds Max, Corona and the tools work together, before the real scene is touched.

```powershell
$k = 'D:\is_ornek'; New-Item -ItemType Directory -Force $k; Copy-Item "${CLAUDE_SKILL_DIR}\ornek\proje.json" $k
$m = "${CLAUDE_SKILL_DIR}\..\max-otomasyon\araclar\max_is.ps1"
& $m -Kok $k -K A -Job "${CLAUDE_SKILL_DIR}\ornek\ornek_sahne.ms" -Deger @{ OS_GECIS = 40 } -Sec 540 -Log "$k\ornek_sahne.log"   # "A suruyor": call again without -Job
& $m -Kok $k -K A -Dur
```

Then the stages of section 6 and the page tests (`goruntuleyici.md`, section 6). The whole chain was run from an empty folder, with the three skill folders copied alone to a path with a space and Turkish letters:

| Stage, seconds with the start of 3ds Max | 3ds Max 2025 | 3ds Max 2024 |
|---|---|---|
| example scene with three pictures, 40 passes | 203 | 208 |
| export and check | 52 | 55 |
| tone check / references | 62 / 153 | 66 / 157 |
| layout and bake scene | 67 | 67 |
| trial bake / post and checks | 232 / 60 | 237 / 60 |
| final bake / post and checks | 578 / 63 | 580 / 65 |
| app | 37 | 35 |
| mean difference to the three Corona pictures, 0-255 | 3.1, 4.05, 3.0 | 3.0, 4.1, 2.9 |

56 threads, nothing else running, Corona 13.2. With a foreign render on the same machine the bake took three times as long.
Expected: `DENETIM GECTI`, `TON DOGRULAMASI GECTI`, medians between 0.97 and 1.01 for the three cameras, `butun denetimler gecti`.

The example contains on purpose what broke the tools before: one light with an exclude list and one with an include list, a mirrored object, a renderable spline, open sheets lit from behind, an opacity map, a normal map, a multi-material, a ray switch material, a colour map with gamma 1.0, two exposures. `atla` hides one object `Plan_*`.
