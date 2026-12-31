---
name: max-otomasyon
description: >-
  Runs 3ds Max and Corona without a window on a Windows PC, with only what 3ds Max brings along (no ffmpeg, node, git or numpy needed).
  Persistent headless workers, MAXScript jobs, batch rendering of many cameras, denoiser and HDR/EXR output, page tests in headless Edge/Chrome,
  image comparison, strict text patches, moving a project folder to another drive, long jobs that survive a reboot.
  Use it when a task needs 3ds Max scripting, 3dsmaxbatch, MAXScript, Corona batch renders, PowerShell/C# helpers, a browser page test, or many hours of machine time.
  Triggers: "3ds Max'te render al", "kameraları arka planda render et", "MAXScript yaz", "sahneyi betikle kur", "Max'i penceresiz çalıştır",
  "sayfayı tarayıcıda dene", "projeyi D diskine taşı", "render the cameras in the background", "run 3ds Max headless", "automate 3ds Max", "compare two renders".
  Foundation of the skills videodan-max-sahnesi and corona-web-gezinti.
---

# 3ds Max without a window, page tests and long jobs on a Windows PC

Everything here was learned in one long project (Windows 10, PowerShell 5.1, 3ds Max 2024, Corona 13.2, two 14-core Xeons with 56 threads, 128 GB, Radeon RX 580, Turkish Windows) and the tools were run again after they were generalised. On another version check names with `incele.ms`, never from memory.

Own files are named relative to this skill's folder, `${CLAUDE_SKILL_DIR}`. Tools have Turkish names and print Turkish messages; the comment at the top of each explains it in English. Read that comment before the first use.

## Start of every job on a new computer

1. **Take stock** (seconds, writes nothing):
   ```powershell
   & "${CLAUDE_SKILL_DIR}/araclar/ortam.ps1" -Rapor
   ```
   It lists 3ds Max versions with or without Corona, Max's Python, `oiiotool`, `csc`, browsers, free disk space, memory, graphics card, 3ds Max processes that already run, and sudden shutdowns of the last 14 days.
2. **Choose a work folder on the drive with the most space**, not in the user's Temp or on C:. Set it once: `$env:SAHNE3D_KOK = 'D:\is\proje'` (each tool call is a new process: set it again or pass `-Kok`).
3. **Ask the user in one message**: which sources (textures, models, sites with logins) are allowed; what quality the result needs; whether renders of their own may be slowed down; that the PC must not sleep or shut down during long steps.
4. **Start the Max workers now**, before the first question to 3ds Max. Each start of `3dsmaxbatch` costs 45 to 150 s, a job in a running worker 0.1 to 4 s. The default is the NEWEST installed 3ds Max; if the user works with an older one, say so with `-Max "C:\Program Files\Autodesk\3ds Max 2024"`, otherwise they cannot open what is saved.
5. **Print the renderer's class and property names once** and keep the file; write scripts from it.

```powershell
$m = "${CLAUDE_SKILL_DIR}/araclar/max_is.ps1"
& $m -Kok D:\is -K A -Job "${CLAUDE_SKILL_DIR}/araclar/incele.ms" -Log D:\is\olcum\corona.txt -Sec 300      # all *Corona* classes, then search the file
& $m -Kok D:\is -K A -Job "${CLAUDE_SKILL_DIR}/araclar/incele.ms" -Log D:\is\olcum\renderci.txt -Deger @{IN_SAHNE='D:/is/ornek.max'; IN_RENDERCI=$true}
```

## How to call the tools

- With the PowerShell tool: `& "path\tool.ps1" -Name value`. From cmd, Git Bash or a `.cmd` file: `powershell -NoProfile -ExecutionPolicy Bypass -Command "& 'path\tool.ps1' -Name value"` (tested from cmd; Git Bash was not available for a test). This form turns every failure code into 1: judge by the printed first line. Hashtables and lists do not pass through `-File`.
- Longer than one line, or with quotes inside quotes: write a `.ps1` file and run that. Nested quoting was the most frequent small failure.
- Python means Max's own: `$o = & "${CLAUDE_SKILL_DIR}/araclar/ortam.ps1"; & $o.Python -I script.py`. Standard library only.
- A tool call ends after 10 minutes at the latest (default 2). Give `max_is.ps1 -Sec 500` and set the call's timeout above that; the job goes on after `-Sec`, and the same command without `-Job` waits again.

## Tools

| File in `araclar/` | Use it for |
|---|---|
| `ortam.ps1` | what is installed and where; report of the computer |
| `max_is.ps1` + `worker.ms` | give MAXScript jobs to headless 3ds Max sessions A, B, C ...; values with `-Deger`; reports errors with file and line, new warnings of Max and Corona, crashes, hanging jobs; `-Durum`, `-Dur` |
| `is_iskeleti.ms` | copy this to begin a job: steps in try/catch, UTF-8 log, counters |
| `incele.ms` | class names, properties and defaults of the installed renderer; values stored in a scene |
| `render_listesi.ms` | render a list of cameras to png/jpg/exr, resumable, linear if wanted |
| `exr_bak.ps1`, `exr_yardim.cs` | minimum, mean, maximum, NaN and pixels of an EXR; reader/writer for own C# |
| `karsilastir.ps1` + `.cs` | picture against reference: table (difference, exposure offset, SSIM, colour, shift, worst tiles) and a sheet to look at |
| `sayfa_dene.ps1` + `cdp.py` | open a page in hidden Edge/Chrome on the real graphics card: wait, JS, keys, mouse, pictures, console |
| `yama.py` | text patches that must match exactly once; otherwise nothing is written |
| `klasor_tasi.ps1` | move a folder that is in use to another drive, old path keeps working |

```powershell
& $m -Kok D:\is -K A -Job "${CLAUDE_SKILL_DIR}/araclar/render_listesi.ms" -Log D:\is\r1.log -Sec 550 -Deger @{
  RL_SAHNE='D:/is/ornek.max'; RL_KAMERA='Sunum_*'; RL_KLASOR='D:/is/r1'; RL_GECIS=12; RL_OLCEK=0.5; RL_AYAR='denoise_filterType=2','denoise_blendAmount=0.95' }
& "${CLAUDE_SKILL_DIR}/araclar/karsilastir.ps1" -Goruntu D:\is\r2 -Ref D:\is\r1          # then OPEN levha.png and look
& $m -Kok D:\is -K A -Dur                                                                 # at the end of the work
```

## Order of work that proved right

1. Tools and renderer names (above); one tiny end-to-end trial (one room, one camera, one page) before building anything large. Read the values, not only the picture.
2. Write scripts per room or part, with one library file. Every step in try/catch with one log line; end with counters (objects, empty objects, objects without material, missing files).
3. Preview every camera small as soon as the rooms stand; a camera inside an object gives a black picture (`render_listesi.ms` marks it SUPHELI).
4. Work in rounds: collect ALL differences with numbers, one patch file (`yama.py`, first `--dene`), rebuild, render only affected cameras into a NEW folder (`r7`, `r8`), numbers, then look at the pictures. Every 3 to 4 rounds render all cameras.
5. After each new helper function, and again before delivery: build once in a **fresh** session (`-Dur`, then the build) and compare the object count.
6. Final renders in fresh workers. Reopen the saved file in another worker and let it report (`${CLAUDE_SKILL_DIR}/../videodan-max-sahnesi/araclar/kontrol.ms`). Render again every picture older than the last save.
7. Repeat the most important checks from the delivery folder, in the way the user will open it.

How many workers: one for a quick look (one camera alone 17 s, the same with three workers busy 38 to 50 s); two or three when different things can run at once. Three workers finish a set of renders only about 1.2 times faster than one.

## Costliest traps

| Trap | Rule |
|---|---|
| Long-lived sessions keep old globals: a script works for hours and fails on the user's PC (1334 instead of 1419 objects) | declare every function name `global` at the top of the first file; build in a fresh session |
| Killing `3dsmaxbatch.exe` leaves its child `3dsmax.exe` rendering old scenes into the output folder | stop workers only with `max_is.ps1 -Dur`; never stop 3ds Max by name, the user may have it open |
| A crash or a syntax error looks like a long render when only the job's log is watched (8 and 15 min lost) | read the first line of `max_is.ps1`; after 1.5 times the usual time call it again: it reports crash, hang and processor time |
| Corona render in batch with `outputfile:` writes an empty picture | take the bitmap, set `filename`, `save`, check size and pixels (`render_listesi.ms` does it) |
| Saved picture stays noisy, denoiser "does nothing" | the default pixel filter (7) spoils the AI denoisers, the default type is "off": use `denoise_filterType=2`, or 5/6 with `image_prefilter_type` 1 or 2; read the lines `MAX DIYOR` |
| The same scene renders darker and more saturated in 3ds Max 2025, or normal maps look wrong | 2025 starts every new scene in OCIO colour mode, 2024 in gamma mode; the mode is stored in the file. Print `ColorPipelineMgr.Mode` before you compare or build: `referans/max-batch.md`, section 4 |
| Measured light ends at 1.0 or is not proportional | colour mapping is on: switch it off in the renderer AND in the camera's Corona modifier; prove it with a light times 10 |
| A texture overwritten while a worker renders: three sessions died at once (believed cause) | write changed textures under a new name |
| PowerShell: `$K` and `$k` are the same variable; dot-sourced helpers overwrite yours; once a wrong result without any error | long, distinct names |
| Turkish Windows: `'TITLE' -like 'title'` is False, `'.TIF'.ToLower()` is not `.tif` | `-ceq`, `-cmatch`, `ToLowerInvariant()`; numbers with InvariantCulture |
| `.Replace()` that finds nothing changes nothing and says nothing | `yama.py` |
| A search with hidden errors returns 0 and is believed | search the same way for something that surely exists |
| Every running 3ds Max lets the page file on C: grow; C: reached 0 while the user's own render was saving | watch C: below 10 GB, stop your own workers below 3 GB; `max_is.ps1` answers `DISK DAR` and gives no job: `referans/uzun-isler.md`, section 5 |
| Tests that press "save" write into the user's Downloads | `sayfa_dene.ps1` blocks downloads |
| Background work does not restart after a reboot: a day and a half of idle machine | small units, queue file, look at the state at the start of every session |
| A finish time promised for steps that never ran once | name the remaining steps; give a time only for a step already timed under the same load |

## When to open which reference

- `referans/max-batch.md`: before the first worker job, before any Corona render that is saved to a file, for EXR/HDR/elements, denoiser table, saving and checking `.max` files, C# DLLs inside Max, foreign `.max` files.
- `referans/maxscript-tuzaklari.md`: before writing more than a few lines of MAXScript, and at every strange error message (sorted by message).
- `referans/powershell-csharp-tuzaklari.md`: before writing a `.ps1` or C# helper, and when a script gives an odd result.
- `referans/tarayici-testi.md`: before testing any page, measuring its speed, or working with a chat or download site in a browser.
- `referans/uzun-isler.md`: for work over an hour, several agents, several sessions, low disk space, a shared machine, and for what to tell the user.

## Rules towards the user

- Their programs and renders come first. Workers run at lower priority; stop only processes you started, by id. Report foreign large folders and processes, do not clean them.
- No installs, no sent keys or mouse on their desktop, no visible windows without asking.
- First sentence of a report: ready or not ready. Then what was checked with your own eyes, what was not tested, which file overwrites their manual work. In their language, without internal names.
- Pictures are judged by looking at them AND by a number; a doubtful number is first checked against the measuring tool itself.

## Not verified

Other 3ds Max versions than 2024 and 2025 (2025: start, error report, render, stop), other renderers than Corona, NVIDIA cards, folders inside OneDrive, a computer where 3ds Max was never started by the user (first-start dialogs, licence questions), Git Bash as the shell.
