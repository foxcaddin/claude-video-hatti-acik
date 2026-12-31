# Correction rounds, reviewer, delivery

`$a` = `${CLAUDE_SKILL_DIR}/araclar`, `$m` = `${CLAUDE_SKILL_DIR}/../max-otomasyon/araclar/max_is.ps1`.

## 1. One round

A round costs 5 to 15 minutes, of which 3 to 8 are machine time. What makes it cheap is collecting.

1. `yan.ps1`: 5 to 6 cameras on one sheet. Top row frame, second row render, third row both blended.
2. Write ALL differences into a list first. Every line gets **two numbers** (video, render): pixels, cm, EV or colour ratio. No second number, no change.
3. Sort out what is not the model's fault: pose (differs from frame to frame), white balance (only one frame disagrees), motion blur.
4. One patch file for the whole round, checked on a copy first: `${CLAUDE_SKILL_DIR}/../max-otomasyon/araclar/yama.py` (every old text must occur exactly as often as stated, otherwise nothing is written). A second run of the same patch must fail, not double lines.
5. Build, read `SONUC:`, render only the affected cameras into a new folder.
6. While it renders, measure the next room.
7. Numbers (`olcum.ps1`), then look at the sheet with your own eyes.
8. Every 3 to 4 rounds render ALL cameras: new faults appear in views nobody watched.

**Side by side hides shifts.** The eye finds missing things and wrong colours, not a few pixels. A counter 6 cm too low survived four rounds. Once per room, draw the main heights over the frames, enlarged: floor line, counter top, door top, sill, cabinet bottoms.

```powershell
& "$a/ustbin.ps1" -Kok D:\is -K 0855,0910,1040 -C 'tezgah mutfakX tezY tezZ xDogu tezY tezZ' -Kes 0,300,300,200 -Out olcum\u7.png
```

Measure before correcting: posters that "looked brighter in the video" were twice too bright in our dark areas; the cause was a reflection veil.

## 2. State in files

The conversation was summarised about every 20 to 30 minutes, mainly because of pictures and full script listings. What survived was in files.

- `video.json`: poses, sizes, exposure. `olcum\*.txt`: pick lists (keep them with the frame number, also for posters and part sizes).
- `olcum\durum.md`: round number, what is applied, what is open, which start values worked, how the workers were started.
- Several crops on one sheet instead of single pictures; print only changed functions and filtered log lines.

## 3. A second AI as reviewer

- Send sheets that show every room, ask for "at most five differences, most important first, each with the frame number, say when you are not sure".
- Treat the answer as claims: crop and measure each one in the frame. A first list had about seven right points and several wrong ones; of a second one three of five held. Wrong were things that existed but were not in the pictures, or a brightness that measured 156 against 160.
- Send back numbers for what you reject. Apply the same rule to your own suspicions: an "unexplained black line" in the render was in the video too.

## 4. Before delivery

1. **Fresh workers** (`-Dur`, then the next job starts a new one). Build with `SN_KAYIT` = the delivered file, compare the object count.
2. **Another** worker opens the file:

```powershell
& $m -Kok D:\is -K B -Job "$a/kontrol.ms" -Log D:\is\olcum\kontrol.txt -Deger @{ KN_SAHNE='D:\is\sahne\sahne.max' }      # last line KONTROL TEMIZ
```

   It reports missing files, files outside the scene folder, objects without material, empty objects, cameras, lights that are on, renderer, unit, colour mode, unused maps.
3. Move unused maps and models out of the folder.
4. Plan view and all presentation cameras, looked at one by one.
5. Render again every picture that is older than the saved scene:

```powershell
$son = (Get-Item D:\is\sahne\sahne.max).LastWriteTime; Get-ChildItem D:\is\sahne\renders -Filter *.png | Where-Object { $_.LastWriteTime -lt $son } | Select-Object Name
```

6. Suspected colour steps in a picture: count its distinct colours before touching anything; once it was only the preview.
7. The 3ds Max version: a file saved by a newer version does not open in an older one (`CO_SURUM=2023`).
8. Privacy: texts, screens, faces and names from the video are now in textures. Ask before anything is published.

## 5. Handing over

- First sentence: ready or not. Then the folder, the `.max`, the pictures.
- What is uncertain, with numbers: rooms seen only through glass (in the project 30 to 50 cm), hidden sides, symbolic screen contents, blurred pictures, furniture built by hand.
- `build.ms` builds the scene from zero. The previous file is kept once as `..._onceki.max`; changes made by hand in the `.max` are not in the scripts. Suggest a new file name for manual work.
- What was not tested, in plain words.

"I want to walk through it" has two meanings: in the Max viewport (minutes to set up, viewport shading), or in the quality of the renders in a browser (baked light, many hours of machine time). In the project the first was built, the second was wanted. Both belong to `${CLAUDE_SKILL_DIR}/../corona-web-gezinti`; ask with the price of each.
