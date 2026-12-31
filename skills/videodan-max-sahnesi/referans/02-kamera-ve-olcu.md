# Camera poses and room sizes from frames

`$a` = `${CLAUDE_SKILL_DIR}/araclar`. Contents: 1 idea · 2 setting it up · 3 scale · 4 reading the answer · 5 when it does not fit · 6 proof · 7 sizes of parts · 8 formulas · limits

## 1. The idea

One system with everything unknown in it: 6 numbers per camera, the room sizes as **names**, one focal length. Pixels you picked are the evidence. Solving camera by camera pushes every wrong size into the pose: single-frame poses were 10 to 30 cm off and rooms came out 22 to 44 cm wrong, found only after 26 rounds of modelling.

A complete input to copy from: run `sinama.ps1`, open `olcum\salon.txt`.

```text
par xDogu 480 60                         # name, start value, sigma
par yKuzey 400 60
par zTavan 260 25
d 500 0.5 0 0 0 xDogu 0 0                # measured with a tape: 500 cm, good to 0.5 cm
d 90 1 kapiX1 yKuzey 0 kapiX2 yKuzey 0   # product size: door leaf
cam 0105 250 80 160 -10 -5 0             # frame of second 10.5, start pose: x y z yaw pitch roll
p 0105 312 640 0 yKuzey 0                # pixel u v shows this 3D point
p 0105 - 88 0 yKuzey zTavan              # only v is readable
l 0105 177 34 0 yKuzey 0 xDogu yKuzey 0  # pixel lies somewhere on this edge
```

```powershell
& "$a/demet.ps1" -Kok D:\is -Girdi olcum\salon.txt -SF 80 -Tara           # look
& "$a/demet.ps1" -Kok D:\is -Girdi olcum\salon.txt -SF 80 -Tara -Yaz      # keep: poses and sizes into video.json
```

**Sigma:** positive = soft limit (one standard deviation), 0 or missing = completely free, **negative = fixed**.

## 2. Setting it up

1. Origin in a room corner that many frames show, x and y along its walls. Assume right angles; prove them later with an edge that is not in the solve.
2. One name per real size, used in every room it touches (`duvarK` = far side of the wall between two rooms). Things with fixed offsets: `masaX+140`.
3. Loose sigmas for walls (40 to 80 cm), tight ones only for standard things (desk height 2, worktop 3).
4. Many picks per frame, spread over the picture and over depth. Corners first; an edge without a visible corner gives two `l` lines, as far apart as possible.
5. Pick only what you see. A corner behind a cabinet that you "know" is the classic bad pick.
6. Frames: several **viewpoints** per room, also from farther away (close frames alone leave the depth open), and frames that look through a door into the next room. These tie the rooms into one coordinate system.
7. Start poses: position good to 1 to 2 m plus `-Tara`, which searches the direction of every camera; or the pose of a solved neighbour frame.

## 3. Scale

Pictures alone have no scale. Best to worst: one long wall measured by the user, several product sizes, one guess.

| Anchor | Size |
|---|---|
| 27 inch 16:9 monitor (picture area) | 59.8 x 33.6 cm |
| full-size keyboard, width | 44.5 cm |
| desk height | about 75 cm |
| door leaf | only as a soft limit: one door of the project was 82 assumed and 62.5 real |

Synthetic test, six noise seeds: without the measured wall a 500 cm room came out between 496.0 and 502.4 cm, with it 500.0, and the other sizes followed.

A **wrong** anchor bends everything: "the glass edge is the wall corner" and "the hinge plate is 9 cm" bent a whole room. Try hypotheses by cost: 27 or 32 inch, desk top 12 or 9.5 cm; the right one lowers the residuals of all frames.

## 4. Reading the answer

```text
maliyet 720.7 | gozlem 177 | ortanca artik 1.0 px | f 897.3 (+-8.7)
cam 0025 296.69 60.63 157.07 6.24 -8.13 -0.81  # +-3.4 3.2 2.1 cm | 22 gozlem, ortanca 1.2 px
par xDogu         499.9  # +-0.5
par kapiX1        340.3  # +-42.4  UYARI: gozlenmiyor, bu sayi cozum degil
  artik   33.6 (-29.5,16.1)  p 0010 253 481 masaX+140 masaY masaZ
```

- **A small residual does not mean that the sizes are known.** The example with only 4 of its 10 cameras and no tape measure: median 0.8 px, better than with all, and the room 40 cm too narrow. Only the uncertainties showed it.
- `+-` is one standard deviation if the picks are good to 2 px. With 1.5 px noise the real errors of `xDogu` were about a third of it. It knows nothing about a wrong assumption.
- `UYARI: gozlenmiyor` = the number is your start value, not a result. Add frames or `l` lines that see it.
- Good: median 1 to 2 px, no single pick above 7 px (at 478x850). Up to 17 px was accepted for a far, thin feature.
- The worst pick is on top of the list. Look at that place with `cetvel.ps1`; correct or delete it, solve again, watch whether the residuals of the others fall. One pick that was 49 px wrong did not bend the example (robust loss) and was listed first.

| Data | Result |
|---|---|
| real video, 7 frames | uncertainties 10 to 60 cm: useless |
| real video, 22 frames, 157 picks | median 1.5 px, 2.4 to 20 cm |
| real video, 18 frames, 630 observations over three rooms | consistent rooms, overlay fits |
| counter height with 3 / 5 / 7 frames | 94.9 / 95.6 / 95.1 cm |
| synthetic flat, 10 frames, 175 picks, 1.5 px noise, start 90 cm off, focal start 9 % off | median 0.9 px, focal -0.4 %, largest size error 5.7 of 700 cm, cameras within 7.3 cm and 1.0 degree |

What was **not** picked can still be off: in that example the unpicked floor squares lay 2 to 6 px beside the frame (540x960). If the floor pattern matters, pick it.

## 5. When it does not fit

In this order:

1. A sharper frame within half a second.
2. The worst picks, enlarged. Hidden corner? Left and right mixed up? Upper and lower edge of a thickness?
3. **The assumed geometry.** One frame stayed at a cost of 968 with errors of 63 px until a cabinet had 4 doors of 43 cm instead of 3 of 57 cm. A desk top of 12 cm that was really 9.5 cm made two good cameras contradict each other. Scan the size: solve with several fixed values (negative sigma) and compare the cost.
4. The start pose: a camera that ends with a pitch of 74 degrees started badly. Copy a neighbour's.
5. The focal length of this one frame: `cam ... f=720:40`. One frame of the project fitted only with 720 instead of 799 px; the reason was never found, so treat it as an exception and check the result by triangulation.
6. Keep the old pose when the new solve is worse. `-Yaz` keeps the previous `video.json` in `olcum\yedek`.

## 6. Prove it before you model

```powershell
& "$a/ustbin.ps1" -Kok D:\is -K 0105,0855 -C 'kutu masa masaX masaX+140 masaY masaY+70 71 masaZ','tavan 0 yKuzey zTavan xDogu yKuzey zTavan' -Out olcum\u1.png
& "$a/izdus.ps1" -Kok D:\is -Ucgen '0105 312 640 0130 101 622'
& "$a/izdus.ps1" -Kok D:\is -Duzlem '0105 312 640 z 0'
```

- **Keep one feature out of the solve** (a ceiling rail, a second door) and draw it. Once everything fitted perfectly while the rail was 50 px off; then it went in as an observation.
- Triangulate one object from two frames: the gap between the two rays must be a few cm, the angle above about 5 degrees. In the example: gap 0.6 cm, angle 42 degrees, error 3 cm.
- Look at enlarged parts (`-Kes`): 6 cm is invisible in a small full frame.
- Two frames that disagree with the model in the same direction: the model is wrong. In different directions: hand movement or pose; leave the model alone.
- Every entry of a corrections list needs two numbers. A blind that "looked wrong" had 49.8 px spacing in the render and 51 px in the video.

## 7. Sizes of parts

- On a known plane: `izdus.ps1 -Duzlem`. Watch "1 piksel = ... cm": a large number means a grazing view, take another frame.
- Floor tiles, wall panels, blinds: `ustten.ps1` with the cm grid, confirmed in a second frame. A guessed 60x60 grid was really 42.5 x 70.8 with half offset; ribs guessed as 10 cm were 4.6.
- Repeated shapes: count and trace them in pixels, project each groove onto its plane (15 slats were assumed, 13 were there).
- Not from one oblique view: a monitor fitted as 16:9, 16:10 and 3:2 almost equally well. Two frames together, ratio fixed to real products.
- A reflection in dark glass is an extra camera: mirror the point at the glass plane (x' = 2 * xGlass - x).

## 8. Camera formulas (solver, tools and `coCam` alike)

With y = yaw, p = pitch, r = roll:

```text
right0  = ( cos y, -sin y, 0 )          up0 = ( -sin p * sin y, -sin p * cos y, cos p )
forward = ( cos p * sin y, cos p * cos y, sin p )
right   = right0 * cos r + up0 * sin r   up = up0 * cos r - right0 * sin r
u = cx + f * (d . right) / (d . forward)     v = cy - f * (d . up) / (d . forward)
```

In 3ds Max: rows `right, up, -forward, position`; `fov = 2*atan(width/2/f)`. Pixel i covers i to i+1.

## Limits

- **No lens distortion, principal point in the picture centre.** Good enough for a stabilised phone video of the main lens. A wide-angle lens bends straight edges: not supported, not tested. Check that a straight edge near the picture border is straight in `cetvel.ps1`.
- One focal length for the whole video unless a camera has its own; zooming while filming breaks that.
- Rooms with sloping walls work only if you give the corners their own names.
