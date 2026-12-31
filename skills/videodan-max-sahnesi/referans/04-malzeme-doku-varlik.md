# Materials, textures, library models

`$a` = `${CLAUDE_SKILL_DIR}/araclar`, `$m` = `${CLAUDE_SKILL_DIR}/../max-otomasyon/araclar/max_is.ps1`.

## 1. Where to get things (settle it once, at the start)

| Source | Login | Notes |
|---|---|---|
| the video itself | - | the only source for pictures on the wall, signs, stained floors: section 5 |
| Corona's material library | no | `corona_kutuphane.ms`: 2308 materials; the pictures have meaningless names. The user may not have installed it |
| the user's own libraries and folders | - | ask for the path; a slow network catalogue: section 3 |
| Poly Haven | no, CC0 | scanned fabrics, leather, wood, props; section 2 |
| Poliigon, Fab | **yes, also for free items** | only when the user is signed in |

Sign-in walls: test every named site once in the first hour. Say once, clearly: "sign in here if you want these used, I go on without them", then stop checking. In the project a tab was reopened about ten times, nobody signed in, and the preferred source was never used. Never create an account or enter a password for the user.

## 2. Poly Haven through its API

Used in the project (nine files, all md5 values correct). The snippet below was written afterwards and **not run** (tests had no network).

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; $kim = 'asset-browser/1.0'      # neutral name, no user data
$liste = Invoke-RestMethod 'https://api.polyhaven.com/assets?type=textures' -UserAgent $kim                        # or type=models; one property per asset id
$dosya = Invoke-RestMethod 'https://api.polyhaven.com/files/ASSET_ID' -UserAgent $kim                              # keys: Diffuse, Rough, nor_dx ...; then size '2k'; then jpg: url, md5, size
$secim = $dosya.nor_dx.'2k'.jpg; Invoke-WebRequest $secim.url -UserAgent $kim -OutFile D:\is\ham\doku.jpg
(Get-FileHash D:\is\ham\doku.jpg -Algorithm MD5).Hash -eq $secim.md5
```

- 2k JPG is enough (1.5 to 5 MB per map). Put thumbnails of all candidates on one sheet (`kontak.ps1 -Klasor ... -Her 1`) and compare them with an enlarged crop of the video.
- For Corona take `nor_dx`; `mkKumas` loads it with gamma 1.0 and `addGamma = false`.
- **Colour from the video, relief from the scan**, mapped at the real size of the scan (in the project 27.4 cm coat fabric, 36.7 cm terry cloth, 40 cm leather): `mkKumas "Kumas_Gri" (color 92 96 102) 0.9 "doku_nor_dx_2k.jpg" 0.7`, object with `coUV o 27.4`. Visible gain on every fabric; it belongs in the first material pass.

## 3. Library models

1. **Identify from an enlarged frame first**, name 2 to 3 candidates, compare thumbnails of all. A wrong name found the wrong plant twice.
2. Slow network share: copy the catalogue file once and query it locally; fetch candidate thumbnails in parallel (1148 pictures in 408 s with 16 threads; one by one 2 to 3 per category in 2 minutes); copy only the chosen files.
3. Prefer obj or fbx to a foreign `.max`, which can carry script viruses (what to search for: `${CLAUDE_SKILL_DIR}/../max-otomasyon/referans/max-batch.md`, section 11).
4. Clean mesh:

```powershell
& $m -Kok D:\is -K B -Job "$a/model_hazirla.ms" -Log D:\is\olcum\model.txt -Deger @{ PM_KAYNAK='D:\is\ham\koltuk.fbx'; PM_AD='Koltuk'; PM_CIKIS='D:\is\sahne\modeller\'; PM_CIPA='orta' }
```

   The log gives the size and the material of every id. Then in the room script: `coPut (coLoad "Koltuk" #(M_kumas, M_metal) sc:[1.05,1,1]) [300,250,0] 30`.
5. **Compare the size with the video before placing.** A mouse needed factor 1.25; plant leaves were too small and too dense. For a plant: split the mesh by the constant number of faces per leaf, not by shared vertices (that cut leaves in halves), enlarge and thin out (1777 leaves became 623).
6. Tested here with a two-part obj file in metres; the project used the same baking for `.max` sources. fbx and 3ds: not tested after the rewrite.

## 4. Materials that matched

Corona Physical, colours as seen on screen (`mk` makes them linear with power 2.2). Values of the finished scene; they were not all tested one by one.

| Surface | Roughness | IOR | Remark |
|---|---|---|---|
| dark glossy parquet | 0.36 | 1.6 | no bump; joints and plank variation in the roughness map |
| slate tile | 0.27 | 1.55 | no bump |
| lacquered door, glossy | 0.13 | 1.5 | `r:` edges, flat faces |
| painted door, satin | 0.30 | 1.5 | |
| satin aluminium / polished steel / chrome | 0.32 / 0.15 / 0.06 | metal | `mkMetal` |
| paper | 0.8 | 1.5 | |
| matt print on the wall | 0.62 | 1.12 | a glossier one lays a grey veil over dark areas |
| dark reflecting glass | 0.012 | 2.1 | colour almost black |
| frosted film on glass | 0.55 | 1.5 | thin mode, translucency 0.55 to 0.8 (`mkFilm`) |
| fabric | 0.85 to 0.95 | 1.5 | scanned normal map, amount 0.6 to 1.0 |
| leather | 0.38 | 1.5 | scanned normal map, amount 0.7 |

Rules:

- **No fine bump on glossy surfaces.** It makes the reflection sandy, and no number of passes removes it (12 passes without bump were smooth, 45 with bump were not). Test at the first sign: same camera, small, bump on / off, about a minute. If relief is needed, only wide shapes (map shrunk to about 170 px and enlarged again).
- **Calm roughness maps.** Stains and strong plank-to-plank variation give dark blotches in reflections. Draw joints from the measured grid, do not extract them from the photo with a filter (scratches became false lines).
- **A roughness map replaces the roughness value**, it is not multiplied.
- **Strong wall colours tint the whole room.** `mkAyri`: saturated colour for what is seen, a paler one for the light it gives back.
- Phone colours are not surface colours. Compare the same patch in frame and render (`renk.ps1`) and change by the ratio, in 2 to 3 frames with different surroundings; trust the close, well-lit one. If only the dark end differs, look for a reflection veil, not for a colour.
- Picture outside the window: `mkGlow ... isik:false` (seen, but does not light the room).

## 5. Textures from the video

1. 0.1 s steps around the moment, `keskinlik.ps1 -Hepsi`, take the sharpest.
2. Flat picture (poster, sign, screen): four corners from `cetvel.ps1`, then `duzle.ps1 -Boyut w,h` with the real aspect ratio. Correct its brightness with `-Kazanc` from `renk.ps1`; in the project linear factors of 1.75 to 2.1 were needed after the veil was gone.
3. Floor or wall: `ustten.ps1` with several **solved** frames, `-Maske` to keep furniture and glare out, `-Izgara 0`, 4 to 8 pixels per cm. Five frames covered only about 45 % of a floor; fill the rest from the neighbourhood.
4. Pictures seen only from far stay blurred. Tell the user which.

## 6. Tiles and planks from a photo

- Measure the pattern first (`ustten.ps1` with the 20 cm grid). Then crop the real floor close up: joint contrast, tone difference between tiles, size of the veins. One floor needed five versions because this crop was made at the fourth attempt.
- Take samples only from inside ONE tile of the source photo, with random offset and flip per tile, and draw the measured joints yourself; otherwise the photo's own joints appear in the tiles.
- Joints that show only under glare belong into the roughness map, not into the colour map.
- Look at the texture alone at full size before rendering. A C# generator inside PowerShell needs 6 to 10 s for a 6144 x 6144 map; no such generator is shipped here, because each was made for one floor.

## 7. Files

- Everything the scene uses lies in `sahne\maps` and `sahne\modeller` under readable names; sources stay in `ham\` outside the delivery.
- Never overwrite a map while a worker renders: write it under a new name (`parke_2.jpg`) and change the script. Three rendering sessions died within a minute after an overwrite (believed cause).
- `kontrol.ms` lists files outside the scene folder, missing files and unused maps.
