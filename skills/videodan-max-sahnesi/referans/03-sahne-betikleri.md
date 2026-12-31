# The scene as scripts

`$a` = `${CLAUDE_SKILL_DIR}/araclar`, `$m` = `${CLAUDE_SKILL_DIR}/../max-otomasyon/araclar/max_is.ps1`.

## 1. Why scripts

The whole scene is rebuilt from zero in every round (15 to 20 s for 1100 to 1460 objects and about 1.1 million faces, 3ds Max 2024). Nothing is corrected by hand in the `.max`, so nothing gets lost and every size stays traceable.

```powershell
& "$a/sahne_kur.ps1" -Kok D:\is            # empty start; -Ornek copies the two-room example instead
& "$a/kamera_ms.ps1" -Kok D:\is            # after every solve and every exposure round
```

| File in `sahne\` | Content |
|---|---|
| `build.ms` | generic, never edited |
| `scripts\00_sahne_lib.ms` | library, never edited; new helpers go into an own file `05_yardimci.ms` |
| `scripts\10_malzeme.ms` | all materials, `M_...` |
| `scripts\20_salon.ms`, `30_mutfak.ms` ... | one file per room, one `fn` per room or large thing |
| `scripts\70_isik.ms` | lights, presentation cameras |
| `scripts\80_kameralar.ms` | written by `kamera_ms.ps1`: solved cameras, sizes as `OL_<name>` |
| `scripts\99_adimlar.ms` | `fn coAdimlar`: one `coRun "Name" function` per step, in order |
| `maps\`, `modeller\` | only files that the scene uses |

## 2. What `build.ms` takes care of (all tested in 3ds Max 2024 and 2025)

- Collects every top-level `fn` name and every `M_...` / `OL_...` name of all files and declares them global first. Without this, a function that is used in one file and defined in a later one works in a long-lived session and fails on the user's computer (1334 instead of 1419 objects in the project). Other shared globals of your own: declare them at the top of the file that uses them.
- Stops at the first file that does not compile: `DERLEME HATASI 30_mutfak.ms | satir 6 | Syntax error ...`, then `SONUC: KURULMADI`. Everything after a syntax error is only a consequence of it.
- A step that crashes costs only itself: `HATA Salon | Unknown property ... | 20_salon.ms satir 12`.
- Counters at the end: `BOS NESNE`, `MALZEMESIZ`, `TANIMSIZ MALZEME ADI`, `EKSIK MODEL`, `EKSIK DOKU`, `EKSIK DOSYA`; last line `SONUC: TEMIZ` or the number of faults. **Read this line before any picture.**
- Sets cm, a fixed random seed and gamma colour management (see `05-isik-pozlama-render.md`, section 1).
- Keeps an existing output file once as `..._onceki.max`. It resets the open scene; in a normal 3ds Max window it asks first when there are unsaved changes (that question was never seen by a person).

## 3. First hour of modelling

1. Shell only: floor, ceiling, walls with openings, one plain material, one weak area light per room, all video cameras. Build, render 4 to 6 cameras small, `yan.ps1`.
2. The third row of the sheet (both pictures blended) must show single edges. Correct the solve or the shell now; every piece of furniture inherits the error.
3. Then large built-in things, then furniture, then small things.
4. Plan view from the first day: `coPlan (OL_zTavan - 5) kapak:#("*Duvar*")`, camera `Plan_Ustten`. It shows faults no room camera sees, for example a floor that sticks out beyond the outer wall.

## 4. Writing room scripts

```maxscript
fn coSalon = (
	coLayer "20_Salon"
	wx 0 OL_xDogu OL_yKuzey OL_duvarK 0 OL_zTavan "Salon_Duvar_Kuzey" M_duvar holes:#(#(OL_kapiX1, OL_kapiX2, 0, OL_kapiZ))
	local p = #(bx 0 140 0 70 (OL_masaZ - 4) OL_masaZ "p" M_ahsap r:0.3)           -- furniture: parts around the origin ...
	for a in #([2,2], [133,2], [2,63], [133,63]) do append p (bx a.x (a.x + 5) a.y (a.y + 5) 0 (OL_masaZ - 4) "p" M_metal)
	coPut (coMerge p "Salon_Masa") [OL_masaX, OL_masaY, 0] 0                         -- ... one mesh, then put in place
)
```

- The list of all building functions is the header of `sahne_lib.ms`; `sinama_lib.ms` calls each once.
- Names begin with the room (`Salon_...`, `Mutfak_...`). Later work needs patterns: light lists, plan caps, the browser walkthrough groups objects by them. `coReg` appends a number, so search with `matchPattern o.name pattern:"Salon_Masa*"`, never by the exact name.
- `coMerge` for everything that is one thing: fewer objects, one pivot. `coInst` for repeated furniture.
- Rounded edges with `r:` (cm) on things seen close; `bx` keeps their large faces flat-shaded, so glossy doors do not get bent reflections.
- Point lists in their own statement before they are passed on: a `for ... collect` inside a function argument that uses locals gives `Bad free thunk local member index` (it happened again while the tests of this skill were written).
- Real texture sizes: `uv:` in cm; wood with `coWoodUV` along the grain, with another offset for every plank.
- Test a new shape in a running worker on one object before the full build. MAXScript traps and reserved words: `${CLAUDE_SKILL_DIR}/../max-otomasyon/referans/maxscript-tuzaklari.md`.

## 5. Build and look

```powershell
& $m -Kok D:\is -K A -Job "$a/derle_ciz.ms" -Sec 560 -Log D:\is\render\r1\A.txt -Deger @{ SN_SAHNE='D:\is\sahne\build.ms'; SN_KAMERA=@('Video_*'); SN_KLASOR='D:\is\render\r1\'; SN_GECIS=8; SN_OLCEK=0.5 }
& $m -Kok D:\is -K A -Job "$a/derle_ciz.ms" -Sec 200 -Log D:\is\render\t1\A.txt -Deger @{ SN_KAMERA='Video_0855'; SN_KLASOR='D:\is\render\t1\' }     # scene still open: no rebuild
```

The build of a worker is saved into the worker's own folder. The delivered file is written only with `SN_KAYIT='D:\is\sahne\sahne.max'`; add `CO_SURUM=2023` when the user has an older 3ds Max.

| Work | Time (two Xeons, CPU rendering) |
|---|---|
| example flat, build and save | 5 to 28 s |
| project scene, build and save | 15 to 20 s |
| video camera at 0.7 size, 12 passes | about 17 s with one worker, 35 to 65 s with three |
| presentation picture 1600x900, 16 passes | 3 to 8 min with three workers |

## 6. After every new helper, and before delivery

`& $m -Kok D:\is -K A -Dur`, then the build again in the fresh session, and compare the object count with the last good one.
