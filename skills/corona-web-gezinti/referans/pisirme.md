# Light bake: Corona's own light in textures, checked against Corona

Open this file before you bake, when a check of `isle.ps1` fails, when the walk shows stains, dark rims or steps, when you must estimate time, or when you write a program that reads `isik\`.

Principle: the browser shows `albedo x E x V`. E is the light that Corona calculated at each surface point (texture pages or per vertex), V a small correction for the viewing direction. Reflections, glass and glowing surfaces are the viewer's job.

## 1. Use

```powershell
$p = "${CLAUDE_SKILL_DIR}\araclar\pisir"
& $p\pisir_hazirla.ps1 -Kok D:\is          # layout + bake scene. FROZEN as soon as pictures exist; -Yeniden starts again
& $p\pisir.ps1 -Kok D:\is -Deneme          # trial, few passes. Call again to wait on; -Durum state, -Dur stop, -Sure 540 return after 540 s
& $p\isle.ps1  -Kok D:\is                  # denoise, stitch, pack, direction map, all checks
#   look at olcum\pisirme\kiyas\*.png and sayfa_*.png, build the viewer with this light
& $p\pisir.ps1 -Kok D:\is                  # final passes, same layout; the trial is averaged in
& $p\isle.ps1  -Kok D:\is                  # then veri_hazirla.ps1 -Yalniz isik
```

Order that avoids the expensive mistakes:

1. Export check passed, `ton_dogrula.ps1` passed, linear references made (`aktarim.md`, `ton.md`).
2. Trial of **one small room** first in a big scene: `pisir.ps1 -Deneme -Kumeler g3`, then `isle.ps1 -Eksik` (missing sets are filled with grey). The names of the sets are in `veri\atlas\dugumler.txt`. In the first project all rooms were baked before anybody looked at one; a layout fault then cost everything.
3. All sets with few passes, `isle.ps1`, compare, **name the faulty stage** (section 5), repair, repeat. Only then the viewer and the final passes.
4. Final: many passes in few runs. Change nothing in the layout any more.

## 2. What the stages do, and why

| Step | What | Why |
|---|---|---|
| cut | large triangles are cut at room borders and into cells | one surface in two rooms needs two exposures |
| visibility | rays from every walkable place; what nobody can see gets no texture | on the example more than a third of the area (163 of 422 m2) is never visible |
| charts | cut at hard edges (over about 12 degrees and different shading normals), not only by angle; bevels under 0.36 cm stay with the larger neighbour | dark groove texels ran into flat door panels |
| packing | rectangle edges on texel **centres**, 2 texels between charts, 4 for large ones, 4x4 block alignment, own mips per chart, 3 levels | no bilinear sample and no BC6H block mixes two charts |
| dense meshes, plants | light per vertex (page 254) instead of thousands of tiny charts | |
| sheets | single-sided surfaces that are seen from both sides or let light through get a reversed copy with its own light (sets `_on`, `_arka`) | the viewer culls back faces |
| bake scene | merged meshes, one per exposure group x light list x kind; invisible faces stay as occluders; lights, sky and settings untouched | every bake call has a long fixed cost, so few sets |
| stand-in material | a ray switch: direct ray = plain material with the average colour (0.04-0.9), same ior and roughness, no textures; all other rays = original | dividing by a black or metal colour is useless; one uniform white surface was 5-12 % off because Corona's loss under the specular layer depends on the material |
| exposure | tone curve off, exposure = `ev` of the room (`ton.md`, section 1) | |
| post | drop covered texels, fill holes, denoise per chart with mirrored edge (the OIDN library of Corona, used in place), blend 80 cm between two exposure groups, stitch seams | |
| direction | mean light direction per texel, half size | Corona's rough diffuse is not Lambert: at a flat light angle, roughness 0.85, it is 2.06 seen from the side of the light and 0.36 from the other side |

Rules inside the post step, if you ever change it:

- **Stitch only noise.** Average across a seam only when normals agree and the step is small (fades out from 0.18, nothing above 0.36). Stitching everything pulled the light of bevels into flat panels.
- **Blend, stitch and judge only visible borders**: a border point counts when at least 8 of 24 rays travel more than 40 cm. Rooms also meet inside walls, and blending there darkened a wall to 0.81.
- **Tie the denoiser to the raw bake**: low frequencies may differ at most 10 %.
- Coincident front and back copies must never exist together while one of them is baked.

## 3. Time

| What | Value | Condition |
|---|---|---|
| layout + bake scene | 70 s; layout alone 130 s | example; 1.15 M triangles |
| fixed cost per set and run | 5-45 s; 235-280 s | example, free machine; large scene, foreign render on most of the CPU |
| per pass and million pixels | 2-3.4 s; 13-19 s | free machine; busy machine |
| example complete: 6 sets, 4.3 million pixels | trial of 4 passes 230 s; final 2 x 12 passes 580 s | free machine, one worker; the trial took 11 minutes beside a foreign render |
| 40 passes, page width 2048, height 3224 / 916 / 364 | 1976 / 531 / 305 s | free machine, two workers |
| post, direction, checks | 60-90 s together; 150-250 s, 95-115 s, then the checks | example; large scene |

All on 56 threads, 3ds Max 2024, Corona 13.

- The fixed cost decides: one run with 40 passes cost 1018 s where 4 passes cost 311 s. So 2 runs in the final (needed to measure noise), not 10.
- Measure who uses the CPU before you name a time. Workers run at low priority: a foreign render slows them several times. Do not stop programs that you did not start.
- A bake over ten minutes goes through the queue (`pisir.ps1`), never as one long call: finished pictures survive a crash, a shutdown or a closed terminal. After any interruption run `-Durum`, then the same command again.
- **A worker that vanishes without a message ran out of memory.** 3ds Max needs page file; the page file cannot grow when the system drive is full. The tool prints free memory and free space. `-Isciler P` halves the need.

How many passes: `isle.ps1` prints `bagil gurultu` per set. With two runs it is measured, with one run it is only an estimate. Large flat charts are clean after few passes because the denoiser helps; long strips, small charts and per-vertex light are not. The large scene was delivered with 72-128 passes per set; brightness did not change against 8 passes, only the noise. Machine time is cheaper than a new filter: an own noise filter was tried for 35 minutes and dropped.

## 4. Checks and limits

`isle.ps1` ends with one verdict. Each part can be run alone with `-YalnizDenetim`.

| Check | Good | If not |
|---|---|---|
| `KAPSAMA` | the baked pixels cover the layout (over 98 %) | the picture belongs to another layout, or a set is not baked |
| `BUTUNLUK` | sizes, NaN, indices, normals, winding: all 0 | program fault, do not deliver |
| `KARANLIK TARAMASI` | the cameras and random eye points in every room: each kind of fault under 0.1 % of the points | the list names objects: no light (chart missing) or only a back face is visible (sheet in the source) |
| comparison with `ref\dif_*` | median 0.94-1.06 where camera `ev` = room `ev`, mean difference under 0.35 EV | section 5 |

Reached values:

| Scene | Median per camera | Mean difference |
|---|---|---|
| large scene, 9 cameras, 72-128 passes | 0.976-1.013 with equal `ev`, else 0.91-1.10 | 0.09-0.26 EV |
| example, 4 passes | 0.999, 0.979, 0.999 | 0.04, 0.09, 0.07 EV |
| example, 28 passes | 0.997, 0.981, 0.998 | 0.04, 0.09, 0.07 EV |

Pictures in `olcum\pisirme\kiyas\`: Corona, ours, ratio (red = ours too bright, blue = too dark), and why a pixel was left out.

## 5. Which stage is wrong

Compare the same surface point three times: raw bake, finished page, reference.

```powershell
. "${CLAUDE_SKILL_DIR}\araclar\ortak.ps1"; $P = Get-Proje D:\is; $exe = Get-Pisir $P
& $exe D:\is nokta Sunum_02 280,190      # pixel of the camera picture -> object, material, chart, set, place in the raw picture, final E
& $exe D:\is kiyas Sunum_02              # one camera; prints the ratio per viewing angle and per material
```

| What you see | Cause | What to do |
|---|---|---|
| raw bake right, page wrong | post step | chart too small, wrong neighbour, stitching |
| raw bake wrong everywhere by one factor | exposure | `ev` in `proje.json` is not the `ev` of the camera |
| values never above 1, dark places too bright | tone curve was on | `ton.md`, section 1 |
| **one material** off, everything beside it right | the material, not the light | check its maps first. Two real cases: a tile wall 30 % too bright because its normal map had been saved with the wrong gamma (`aktar.ps1` prints `UYARI NORMAL DOKU`); a floor three times too dark because the PNG carried its own gamma (the export converts such files now) |
| only surfaces seen at a very flat angle off (under 10 degrees) | limit of the V formula, up to 30-40 % too bright | accept |
| one room off, others right | light list, or a blend inside the wall | log `veri\kur.log`: `isik listesi ...` |
| noise in one object while the room is clean | it belongs to another set (`nokta` prints it) | more passes for that set: `-Kumeler g1_on -Gecis 40 -Kosu 3` |
| chips missing, holes when seen from one side | mesh has a back face there | `KARANLIK TARAMASI`; early, before the layout is frozen |
| the check shows a fault that nobody can see | the check | give it the culling rules of the viewer; look at the point in a picture |

Do not add a correction factor per room. It was planned once and became unnecessary when the cause was found. Test one suspicion at a time on the smallest set; stop following it when the test says no. Tried and ruled out as causes of a constant offset: the light cache seeing the bake surface, path tracing instead of the cache, more passes.

Linearity test for a new Corona version or after a change of the bake: double **every** emitter (lights, light materials, self-illumination, sky colour), bake one small set with `ev - 1`, compare. Result once: median -0.08 %. A forgotten self-illuminated blind first gave 0.94 and looked like clamping. The comparison is `pisir.exe <Kok> esit a.exr b.exr`; the doubling itself is not part of the tools.

## 6. Files in `isik\`

n vertices, m triangles; the geometry is new (cut, back copies), so do not mix it with `ham\`.

| File | Content |
|---|---|
| `konum.f32`, `normal.f32` | n x 3 float, cm, Max axes |
| `uv.f32` | n x 2 float, material uv |
| `uv2.u16` | n x 2, light uv in the page, 0..65535, v counted from the first row of the page |
| `sayfa.u8` | n: 0-5 page, 254 light per vertex, 255 no light (glowing or never lit) |
| `tepe_isik.rgb9e5` | n: light of the vertices of page 254 |
| `ucgen.u32`, `ucgen_malzeme.u16` | m x 3, m |
| `isik.bc6h` | all pages of mip 0, then all of mip 1, then mip 2 (BC6H, unsigned) |
| `isik_mip0/1/2.rgb9e5` | the same without block compression |
| `yon.rgb8` | direction D per texel, half page size, all pages; `b/127.5 - 1`, **three.js axes** |
| `isik.json` | counts, page size, objects with ranges, bake sets, exposures |

RGB9E5: bits 0-8 r, 9-17 g, 18-26 b, 27-31 exponent; `value = mantissa * 2^(e - 24)`.

Already settled inside E, so never apply it again: the diffuse loss under the specular layer is **subtracted**, the share that passes a thin or refracting material is subtracted, the light that comes through a thin material from behind is added. Not contained: opacity, emission, reflection. So: `radiance = pow(albedo, 2.2) * E * V` for textures, and **no** `(1 - F)` on the diffuse part. A second project had that factor in its shader: everything glossy was 4-20 % too dark while matte walls were right.

View factor (N normal, W direction to the eye, D from `yon`, 0 for light per vertex):

```glsl
float q = 1. - dot(N,W), q5 = q*q*q*q*q, g = pow(rough, 1.724), dv = dot(D,W);
float sv = g*(.531 + .575*q + 1.004*q5)*dv;
float V = max(.1, (1. - .682*max(0., 1.-g/.322)*pow(q,3.445) + .232*g*q5) * (1. + sv/(1. + .479*max(0.,-sv))) + .102*g*dv*dv);
```

Measured on five lit spheres at seven light angles in one render of under 4 minutes; planes, one angle after the other, would have taken 45 minutes and hid the effect under a broad light. Mean error of the fit about 0.03. Clamp to edge, no anisotropic filter, only the three stored mips.

## 7. Limits

- One floor level; no moving objects or lights; one exposure per surface.
- Sun and sky light the bake correctly but are not in the direction map (D is then too weak). Cylinder lights are treated as rectangles there; the tool warns.
- BC6H error 2-6 % relative (rms, mip 0 to 2), part of it is bake noise.
- Light per vertex has no direction term.
- Scatter, proxies, displacement and volume materials were never tried.
- Tested: 3ds Max 2024 and 2025 with Corona 13.2; seven rooms (tool before it was generalised), two rooms with two exposures and two light lists, one unnamed room without any list and with 512 pages.
