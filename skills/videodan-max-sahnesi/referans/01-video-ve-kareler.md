# Video, frames, contact sheets, object lists

`$a` = `${CLAUDE_SKILL_DIR}/araclar`, work folder `D:\is`.

## 1. Find the video on the disk first

The user often names a chat, a phone or a web page. The same file usually lies in a normal folder already.

```powershell
$yer = 'Downloads','Desktop','Documents','Videos' | ForEach-Object { Join-Path $env:USERPROFILE $_ } | Where-Object { Test-Path $_ }
Get-ChildItem $yer -Recurse -Include *.mp4,*.mov,*.mkv,*.webm,*.m4v -File -ErrorAction SilentlyContinue |
  Where-Object { $_.LastWriteTime -gt (Get-Date).AddDays(-14) } | Sort-Object LastWriteTime -Descending | Select-Object LastWriteTime,Length,FullName
```

Compare duration and size with what the user described. Only when nothing fits, look at the page: contact sheets drawn from a page's `<video>` element cost many large images and are too coarse to measure in. Ask for the original file, not a messenger copy: 478x850 pixels were enough for sizes within some centimetres, but wall pictures seen from far stayed unreadable.

The video is only read. It never belongs in the delivered scene folder.

## 2. Frames without ffmpeg

```powershell
& "$a/kare_cikar.ps1" -Kok D:\is -Video D:\is\oda.mp4                      # every 0.5 s, writes video.json
& "$a/kare_cikar.ps1" -Kok D:\is -Bas 84.5 -Son 86.5 -Adim 0.1             # finer around one moment
```

| Fact | Value and condition |
|---|---|
| Speed | 419 frames in 74 s (478x850, 4 processes); 40 frames in 30 s on a busy machine |
| Names | tenths of a second: `f_0855.jpg` = second 85.5. The smallest step is 0.1 s |
| Turned phone videos | come out upright; `genislik` x `yukseklik` in `video.json` is the upright size (tested with one file marked Rotate90, Windows 10) |
| Again after a break | finished frames are skipped |
| `0xC00D5212` | Windows has no decoder for this file, mostly HEVC/H.265 (seen with two recordings). Ask for an H.264 copy, or let the **user** install the HEVC extension from the Microsoft Store; do not install it yourself |
| Large videos | `-UzunKenar 1920`. All later pixel numbers refer to this size: never change it after the first pick |

`f` in the new `video.json` (0.94 x long side) is only a start value from one stabilised phone video.

## 3. Look at everything once, then per room

```powershell
& "$a/kontak.ps1" -Kok D:\is                                        # every 2 s, 24 frames per sheet
& "$a/kontak.ps1" -Kok D:\is -No 0215,0220,0855,1040 -Ad mutfak     # everything that shows one room
```

1. Walk through all sheets; write down rooms, connections, turning points, and a numbered plan sketch with axes (x east, y north).
2. For **every room** list all seconds in which any part of it is visible: also through glass, through doors, in mirrors, in the background of another room. Open these frames.
3. Object list per room: `name | seen at | size known from | size guessed | open question`. Model only from this list.

Why so strict: a glass-walled room was first simplified as "never entered". Later frames showed it close up; the "bench" was an L-shaped sofa, the "desk" a low round table, one wall stood 69 cm elsewhere, and it was rebuilt at the very end. A shelf guessed as 3 boards on legs had 5 wire shelves from wall to wall.

Rules for reading frames:

- **Zoom before you name a thing.** Leaf shape, number of doors, number of shelves, tile joints: from an enlarged crop, never from a contact sheet. A wrong name becomes a wrong search word for the library (two palm models were prepared before a zoom showed bamboo leaves).
- **"I cannot see it here" is no evidence.** A correct word on a glass door was shortened because one frame did not show its first letters; they were behind the handle. Extract 0.1 s steps and look for a free view.
- **Black, orange, glowing: check in a second frame** with light from another side. Handles against the light looked black and were steel.
- **Reflections.** Mirrored lettering, a double of something you already have, or things that move against the parallax: it is a dark reflecting panel, not a second room.

## 4. The sharpest frame

Neighbouring frames differ enormously: 6.44 against 0.88 (gradient measure) one second apart in the same scene.

```powershell
& "$a/keskinlik.ps1" -Kok D:\is -Bas 84 -Son 87 -Hepsi     # sharpest first
```

The number compares only frames with nearly the same content. Take the sharpest frame of each stretch for picks, and 0.1 s steps around it for anything that becomes a texture.

## 5. Reading pixels

Always from `cetvel.ps1`: the crop is enlarged and the ruler shows the ORIGINAL pixel numbers. Coordinates read from a full frame are wrong by many pixels, because the picture is scaled before you see it.

```powershell
& "$a/cetvel.ps1" -Kok D:\is -L '0855|0|330|240|240','0855|200|330|120|160|2.0' -Out olcum\c1.png      # frame|u|v|w|h|gain; gain 1.6 to 2.6 in dark corners
```

Two to four crops on one sheet save context.

## 6. A second AI or a chat page as helper

- Good for: list of rooms and objects, corrections of the numbered plan (it found a missing column and a wrong room layout), later a list of differences. Useless for: sizes, counts, brightness.
- Send the axis convention and the numbered plan and ask to correct entries. Go on working meanwhile: long prompts with several pictures took minutes or hung; "at most five points, each with the frame number" was answered in under a minute.
- Read answers with the page-text tool of the browser. Accept a reply only when the number of answers has risen and its length stays the same twice. More on foreign pages: `${CLAUDE_SKILL_DIR}/../max-otomasyon/referans/tarayici-testi.md`.
- Pictures of a private room leave the computer this way: only when the user asked for this cooperation.
