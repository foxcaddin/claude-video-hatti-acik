# Scene export: Corona scene to flat files, and how to prove that they are right

Open this file when you export a scene, when the check prints `HATA` or `BILINMEYEN`, when materials look different in the browser, or when you write a program that reads `ham\`.

## 1. Use

```powershell
$s = "${CLAUDE_SKILL_DIR}\araclar"
& $s\aktar\aktar.ps1 -Kok D:\is                                  # export + independent check + collision map
& $s\aktar\aov.ps1   -Kok D:\is -Nesne Sandalye_01,Batarya_02    # comparison with Corona's own normals and uv
& $s\aktar\aktar.ps1 -Kok D:\is -YalnizHarita                    # only the collision map again
```

| Done when | Where |
|---|---|
| `DENETIM GECTI` | `olcum\aktarim\denetim.txt` |
| every line below `OKUYUN` is understood: it names what the walk will not show as Corona does | screen, `veri\aktar.log` |
| `aov.txt`: median angle under 0.1 degree, over 95 % of the pixels under 3 degrees | `olcum\aktarim\aov.txt` |
| the map picture shows free floor in every room and no leak to the outside | `olcum\aktarim\engel_haritasi.png` |

Time (3ds Max 2024, 56 threads): 1337 objects, 1.15 M triangles about 2 minutes; the example (73 objects) 55 s with the start of 3ds Max, 8 s in a worker that is already open (`-MaxAcikKalsin`). The `.max` file is opened and never saved. Do not read `ham` while an export runs: another program once read files of 0 bytes.

Order that saves full exports: checker first, then the comparison with Corona, then building on the data. In the first project the checker came last, and each defect cost one more full export.

## 2. What is exported

- All visible geometry **and renderable splines** (cables, handles, chains are often `Shape`, not `GeometryClass`; without them 131 of 1337 objects were missing). Render mesh, not viewport mesh.
- Left out: hidden objects, not renderable ones, `atla` patterns. Counted in `atlananlar`.
- Mirrored objects (negative determinant): corner order and normals are turned.
- Positions are rounded to float before zero-area and winding tests; otherwise a test passes in double and fails in the file.
- Normals are per corner, as Corona interpolates them: smoothing groups, or explicit normals of library models. Some library models store normals turned by 90 degrees against the mesh; Corona shades them wrongly too. The exporter repairs only the bad corners, or the whole object when most are bad, and counts them (`tersKose`, `normalYeniden`, `normalDonusu`). Such objects differ from the finished picture on purpose. Rebuilding all normals of a model because a few are bad made it worse.
- If one object fails, nothing is overwritten.

## 3. Files in `ham\`

| File | Content |
|---|---|
| `konum.f32` | n x 3 float, cm, Max axes (x east, y north, z up), world space |
| `normal.f32` | n x 3 float, unit length, world space |
| `uv.f32` | n x 2 float, map channel 1, v up; 0,0 when the object has none (`uvVar: false`) |
| `ucgen.u32` | m x 3 uint, global vertex numbers, counter-clockwise from outside |
| `ucgen_malzeme.u16` | m x index into `malzemeler` (multi-materials resolved) |
| `sahne.json` | `bilgi`, `nesneler`, `malzemeler`, `kameralar`, `isiklar`, `dokular`, `odalar`, `atlananlar` |
| `doku\` | used textures, original size, unchanged unless gamma or format had to be converted (section 4) |

Max to three.js in metres: `X = x/100, Y = z/100, Z = -y/100`. This is a rotation, the triangle order stays.

`sahne.json`, the fields that are not obvious:

| Part | Field | Meaning |
|---|---|---|
| nesneler | `vIlk,vSay,tIlk,tSay` | own contiguous range of vertices and triangles |
| | `grup`, `disari` | name in `ayriGrup` or null; matches `disari` |
| | `kapali`, `uvVar`, `alan` | closed mesh; has uv; cm2 |
| | `oda`, `odaPay` | room, or `genel` with the share per room |
| malzemeler | `renkLin`, `puruz`, `ior`, `metal`, `kenarRenkLin` | linear base colour, roughness, ... metal edge colour |
| | `renkDoku` ... `isimaDoku`, `doseme{slot:{u,v,uo,vo,aci,gama}}` | textures with tiling, offset, angle and gamma per slot |
| | `ince`, `gecirgenlik`, `gecirgenlikRenkLin` | thin-shell material, share and colour of the light that passes |
| | `kirilma`, `opaklik`, `isima`, `isimaRenkLin` | refraction, opacity, own light |
| | `giRenkLin, giPuruz, giIor` | only for a ray switch material: what bounced light sees |
| kameralar | `ev`, `evVar` | exposure; `evVar: false` = the camera has none of its own, the value of the renderer is given |
| | `yaw` (0 = north, + east), `pitch`, `roll`, `fpx`, `w,h`, `sag, yukari, ileri` | vertical fov = `2*atan(h/2/fpx)` |
| isiklar | `matris` | rows: local x, y, z axis, position. The light shines along local -z |
| | `sekil`, `en`, `boy`, `guc`, `renkLin` | for a disc **and a sphere** `en` is the radius |
| | `haricTip`, `haricAdlar` | `yok`, `haric` (all but the list), `dahil` (only the list) |

Two materials with one name: the second is written as `Name#2`. Programs should use the index; only `proje.json` uses names.

## 4. How Corona reads the values

Measured on small test planes with Corona 13. Repeat for a new version or material class before you guess (section 6).

| Subject | Rule | If ignored |
|---|---|---|
| Texture gamma 2.2 | pure power `pow(v, 2.2)`, **not sRGB**: value 128 = 0.2196 | dark texels too bright: value 10 is 0.0008 in Corona, 0.0030 as sRGB |
| Gamma of a file | 3ds Max gives each bitmap its own gamma: from a gAMA chunk in the PNG, 1.0 for EXR, or set by hand. In `ham\doku` colour, opacity, translucency, emission and bump maps always have 2.2, roughness and normal maps 1.0; a file that differs (or that .NET and browsers cannot read) is converted and called `name_g22.png` / `name_g10.png` | a floor came out three times too dark in the comparison although the file looked right |
| Opacity map | grey of the RGB, not alpha, also gamma 2.2: value 227 = 0.774 | film and leaves too solid |
| Roughness map | **replaces** the value | |
| Normal map | DirectX (green down) with `flipgreen = false`: negative `normalScale.y` in three.js; strength a = `normalize(mix(vec3(0,0,1), n, a))` | bumps look like dents |
| Bitmap bump | tilt = `-amount * 0.00254 * dh/ds`, s over one texture tile, white is high. Measured at amount 5, assumed proportional | |
| Thin-shell material | front = colour x (1 - f), other side = translucency colour x f; opacity 0.5 or refraction 0.5 halves the front | blinds and leaves wrong |
| Light brightness | radiance = intensity x linear colour | |
| Size of disc and sphere lights | `width` is the **radius**, height is ignored | light four times too large |
| `CoronaLight` rectangle | one side only; several in one place add up | |
| Texture in a light material or in self-illumination | replaces the colour | screens tinted twice |
| Glossy reflection of anything that is not a `CoronaLight` | clamped: `s = dot(L, vec3(0.2120,0.3922,0.3958)) * 2^ev; if (s > 5.489) L *= 5.489/s`. Not at roughness 0. Weights good to a few percent | lamps flare in the floor |

## 5. Collision map `veri\engel_haritasi.bin`

Little-endian: `double x0, double y0, double cell, int32 nx, int32 ny`, then `nx*ny` bytes, row by row (`[y*nx + x]`, y grows to the north). 1 = blocked. Cell centre = `x0 + (x+0.5)*cell`.

- Blocked = any triangle between 12 and 185 cm above the floor touches the cell (4 cm cells, 40 cm margin around the rooms). `UYARI yurunur alan odalarin disina aciliyor` = an outer wall or door is open: close it or fix the rectangles.
- Free cells that cannot be reached from the start points are closed, so the walker can never start or slip into a cavity. Without `baslangic` the largest free area is taken.
- `disari` objects and `gecilir` patterns (curtain, open door leaf) do not block. A closed door leaf blocks: open it in the scene, or list it.
- One floor level: the lowest `zAlt`. Several storeys are not supported.
- The bake uses the same map to decide what a visitor can see at all. A wrong map therefore costs light quality too. Look at the picture.

## 6. If something is reported

| Message | Meaning, what to do |
|---|---|
| `BILINMEYEN` material or map class | the format has no place for it; a plain material with the base colour is written. Convert it in a copy of the scene (bake procedural maps to a bitmap) or accept it and tell the user |
| `TASINMAYAN` ... | a property that is set but not carried (for example sheen, clearcoat, volume) |
| `UYARI IZINLI LISTEDE AMA AYRIGRUPTA DEGIL` | a light list names an object that is in no group: `proje-json.md`, section 3 |
| `UYARI NORMAL DOKU` | the mean of the normal map is not 128,128: read or written with gamma 2.2. Corona lights it from a wrong side too, so the finished pictures are affected. Load it with gamma 1.0. A data map made in MAXScript must be saved with `save b gamma:1.0`: `setPixels` takes linear values, and a plain `save b` turns 128 into 186 |
| `UYARI RENK YONETIMI` | the scene is stored in OCIO mode (3ds Max 2025). The stages work in gamma 2.2; pictures rendered in OCIO mode are no reference: `ton.md`, section 3 |
| `UYARI RENK ESLEMESI` | this camera has colour operators that the tone curve of the walk does not have: `ton.md`, section 3 |
| a texture sits differently in the walk and in the finished picture, but `aov.ps1` is content | the picture was rendered from an open session, the file holds something else (a `Uvwmap` gizmo was centred again on loading). Render references from the saved and reopened file |
| huge error that is **equal everywhere** in a comparison | the measuring tool is wrong, not the export. (An 8/16 bit picture format in between gave 54 degrees once; float TIFF gave 0.000.) |
| a comparison shows 100 % | ask what it left out. Pixels without uv, with bump, opacity or refraction are not compared |

For an unknown meaning: an empty scene, a row of small planes, one linear HDR render per question, 4 passes, no denoiser. A whole job takes 25-95 s. Keep `akDogrusal` of `sahne_ortak.ms` switched on for it (see `ton.md`, section 1): one calibration had to be repeated because the tone curve was on.

## 7. For those who change the exporter

- `IGlobal.NullView` does not exist in the .NET wrapper: `GetRenderMesh` needs a view made from zero-filled memory (`SahneAktar.cs`).
- `RNormal` has a stride of 32 bytes in 3ds Max 2024 and 2025 (normal +0, smoothing group +12). With 16 only the first normal is found and curved small parts become faceted. In another version count the normals that were not found, the tool prints it, and run `aov.ps1`.
- Return .NET exceptions as text; MAXScript shows only "Unknown system exception". If that is still all you get, it is an access violation: look at pointer arithmetic.
- `meshop.getFaceRNormals` does not return explicit normals, so it is no judge for library models. Corona's render element is.
- `CGeometry_WorldPosition` is clamped to 0..1 and useless.
- The helper DLL carries a hash of its source in the name, because an open 3ds Max locks it.

## 8. What was tested

| Test | Result |
|---|---|
| Scene with 1337 objects, 134 materials (tool before it was generalised) | 7878 of 7878 random triangles equal to an independent count; shading normals under 1 degree 99.9-100 % in normal views |
| Example scene (this version) | 426 of 426 triangles, uv and normal difference 0; Corona elements: 100 % of the face normals and at least 99.8 % of the shading normals under 1 degree, uv 100 % within 0.001, also for the mirrored object, the dense mesh and the spline. Same result in 3ds Max 2024 and 2025 |

Not tested: 3ds Max other than 2024 and 2025, scatter and proxy objects, `CoronaBitmap`, the old `CoronaMtl`, `CoronaCam`, Physical Camera, several storeys. Unknown classes are reported, not guessed.
