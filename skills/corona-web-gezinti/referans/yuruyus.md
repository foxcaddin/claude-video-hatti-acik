# Walking: browser app and 3ds Max viewport

Two different things. Ask which one is meant before building anything; "let me walk through my scene" was once answered with the viewport tool while the user wanted rendered quality.

| | Browser walkthrough | Viewport tool |
|---|---|---|
| Looks like | the Corona render | the Max viewport, default lights |
| Needs | export, bake, packing (hours of machine time) | an open scene, seconds to a minute |
| Good for | showing the result | checking sizes, views and passages while modelling |
| Files | `uygulama/kod/hareket.js`, `arayuz.js`, `ana.js` | `araclar/max_yuruyus/Sahnede_Yuru.ms`, `SahneYuru.cs` |

Values used in both: eye 165 cm, crouch 105 cm, walk 140 cm/s, run x2.2, turn 85 degrees/s, smooth start and stop. Browser: 90 degrees horizontal view at 16:9, mouse 0.075 degrees per count, near plane 5 cm. Viewport: 58 degrees vertical, mouse 0.14 degrees per pixel. They passed all tests; no person's judgement of them is recorded, so ask.

## 1. The collision map

One file for both: `<Kok>\veri\engel_haritasi.bin`, written by the export stage. Everything between 12 and 185 cm above the floor, in 4 cm cells: `double x0, y0, cell; int32 nx, ny; nx*ny bytes` (1 = blocked), row by row from the south, cm.

- Below 12 cm is stepped over, above 185 cm walked under.
- Doors are walked through: list their leaves, handles and glass films under `gecilir` in `proje.json`. A forgotten door leaf closes a room; `dene.ps1 -Is hareket` then says `YOL YOK`.
- Furniture moved: export again, or only `aktar.ps1 -YalnizHarita` when just `odalar`, `gecilir` or start points changed; then `veri_hazirla.ps1`.
- **Start points are often wrong.** Two of seven inherited ones stood inside furniture. Both tools move them to the nearest comfortable place, and both ignore pockets under 0.6 m2: a start point inside a table otherwise lands in a gap between its legs and the walker is stuck there.
- A room whose door is closed keeps its own walkable area, reached by its number key.

## 2. Browser: movement rules

| Rule | Reason |
|---|---|
| Collide with a smooth distance field, not with cells: signed distance per cell, read through a quadratic B-spline (value and direction continuous), push out up to 6 times by `(r - d) / max(0.5, gradient)`, remove the speed into the wall | cells catch at corners and push in jumps |
| Body radius 18 cm on this field | equals 20 cm on whole cells, 5 % more free area |
| Friction at the wall: limit the speed along it to the wished part, approach with `1 - exp(-45*dt)` | without it the walker swings in corners: 5-7 reversals over up to 15 cm instead of at most 4 within 2 cm |
| Split every frame into steps of at most 1/240 s, exact formulas for speed and springs | same path at 20, 60 and 144 fps; no wall is jumped while running |
| Flood the walkable area from all start points | one bad start otherwise gives an area of 0 |

`dene.ps1 -Is hareket` tests all of this on any scene in about 15 s without drawing. It was checked against the old fault: with the friction taken out the corner test fails.

## 3. Browser: mouse, keys, interface

- **Mouse lock fails; plan for it.** Ask for raw movement, fall back to the plain call. After Esc browsers refuse for 1-2 s: retry and show a hint. Keys and drag-to-look work without the lock. Ignore single jumps over 500 counts.
- **Release all keys** on `blur`, on hiding the page and on losing the lock. Count left and right Shift separately.
- **Read `event.code`**, not the letter: W A S D stay in place on Turkish F and other layouts.
- Leave F5 and Ctrl+R alone; block Space, Tab, Alt, Ctrl+S while walking; ask before closing the tab while Ctrl is held: Ctrl+W cannot be blocked by a page. Crouch is C, not Ctrl, for the same reason.
- Losing the lock because of a switch to full screen is not an Esc: do not open the menu.
- An `#id` style beats a class: the cursor stayed visible because of that. A permanent hint must give way to a short message.
- Settings are stored per title, so two walkthroughs on one computer do not mix.
- Plan: north is up, unless the walkable area is longer north-south; then it is turned and north points right.
- Every failure needs its own readable screen: missing data, missing code, damaged file, no WebGL, lost graphics context. Build each fault once and look at it.
- `P` saves a picture. In tests, block downloads or files land in the user's Downloads folder (`dene.ps1` and `cdp.py` do both).

`dene.ps1 -Is arayuz` runs 36 checks with a simulated mouse lock. The real lock, the feel of a real mouse, a real touch screen and a real gamepad cannot be tested in a hidden browser. Say so to the user and ask for one minute of trying.

## 4. The viewport tool

The user drags `Sahnede_Yuru.ms` into the 3ds Max window; `SahneYuru.cs` must lie beside it. The helper DLL is compiled on first use with Windows' own `csc.exe`, its name carries a hash of the source because Max locks a loaded DLL.

| Key | |
|---|---|
| W A S D, up, down | walk |
| left, right, Q, E; right mouse button + mouse | turn, look |
| Page Up, Page Down, Home | look up, down, level |
| Shift, C | run, crouch |
| 1-9, Esc | room, end |

Where rooms and limits come from, first match wins:

1. `proje.json` in the scene's folder or one above (`odalar`, `gecilir`, `atla`, `disari`); or `SG_YURU_KOK = "D:\\is"` before running.
2. The scene's cameras, 60-300 cm above the floor, up to nine.
3. The open perspective view, else the middle of the scene.

The pipeline's map is used when it exists and is newer than its own. Otherwise the first start computes one: 885,000 triangles in 26-29 s, 33,000 in 1 s. It goes to `<Kok>\max\yuruyus`, or to Max's temp folder without a `proje.json`; the button "Eşyaları taşıdım" renews it. Scenes in metres work too (tested with 1 unit = 1 m). A plant or model proxy that shows as a box in the viewport also collides as a box.

Rules inside, keep them when you change it:

- **Swallow plain keys on two levels**, thread hooks `WH_KEYBOARD` and `WH_GETMESSAGE`, only on Max's own thread, only while walking. The first sees real key presses but not messages posted to the window; an incomplete key list let R (Scale) through. Swallow all letters, digits, arrows, Space, Backspace, Del, Home, Page Up/Down, Esc. Let keys pass when Ctrl or Alt is down.
- **Poll** `GetAsyncKeyState` only while Max is the foreground program. Remember short presses (Esc, Home, digits), a slow frame misses them.
- **`escapeEnable = false`** while walking, and restore it: Esc also aborts a running script. Create the panel with `escapeEnable:false`.
- **Leave the scene as it was**: everything in `undo off`; restore view type, transform, FOV, camera, number of views, grid, `hideByCategory`, Nitrous settings, `ambientColor`, selection and the save-required flag.
- **Two default lights that follow the camera**, `ambientColor` about 105: scene lights cost 37 ms per frame instead of 9-13 and leave ceilings black.
- **Fix the vertical view angle**, not the horizontal one, or a wide window feels like a tube.
- In a MAXScript struct a function sees only members defined **above** it. A call to a later one compiles and fails at run time with "Call needs function or class, got: undefined".

### Test

```powershell
$m = "${CLAUDE_SKILL_DIR}\..\max-otomasyon\araclar\max_is.ps1"
& $m -Kok D:\is -K Y -Job "${CLAUDE_SKILL_DIR}\araclar\max_yuruyus\yuruyus_testi.ms" -Deger @{YT_SAHNE='D:\is\sahne\ornek.max'; YT_RESIM='D:\is\olcum'} -Sec 500 -Log D:\is\olcum\yt.log
& $m -Kok D:\is -K Y -Dur
```
Expected last line: `TOPLAM KALDI: 0`. Without `YT_SAHNE` it tests the open, empty scene and reports `KALDI harita kuruldu 0 ucgen`. It opens the scene without saving it, builds the map, checks that every room is reachable, walks, turns, crouches, ends with Esc and compares the scene with before. After changing `SahneYuru.cs` stop the worker first (`-Dur`): one session keeps the class it loaded first.

Measured with 3ds Max 2024, hidden batch session, view 538x419, Radeon RX 580: 9-19 ms per picture in the small scene, about 33 ms with 1460 objects and 1.1 M faces.

The two-room scene passes in 3ds Max 2024 and 2025, a scene with 1460 objects in 2024. Not tested after the tool was generalised: the look of its panel (its buttons and texts were tested without seeing it), real keyboard and mouse, Max 2026 and later. The version before it ran in a real Max 2024 window at 36-50 fps, also without real keyboard input. Never send fake key presses to a computer the user is working on; use `SG_YURU.G.Dene <key code> true|false`.
