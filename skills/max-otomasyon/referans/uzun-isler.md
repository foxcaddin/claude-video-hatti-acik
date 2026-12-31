# Long jobs: interruptions, state, several agents, disk, shared machine, reporting

A bake or a set of final renders takes hours, a project days. Sessions end, contexts are summarised, PCs restart. Contents: 1 survive a restart · 2 state in files · 3 rounds · 4 several agents · 5 disk · 6 shared machine · 7 the user

## 1. A restart must cost one step

Two unexpected shutdowns hit one project; because of the pattern below only the runs in progress were lost. What was lost was time: background work does not start again by itself, and the machine stood idle for more than 30 hours.

- One output file per unit of work, written under a temporary name and renamed when complete, plus a small record beside it (passes, seconds, settings).
- A queue as a plain text file, one line per unit; the worker reads the next line after each unit, so lines can be added while it runs. A line `SON` ends it. "What is missing" = queue minus records, readable from the disk.
- Quality = more units (several short runs averaged), not one long run. `render_listesi.ms` with `RL_ATLA=$true` goes on where it stopped.
- Everything over 10 minutes is built this way from the first run, not only the final one.

At the start of EVERY session with unfinished background work, before anything else:
1. newest files per output folder, sorted by time;
2. `ortam.ps1 -Rapor`: sudden shutdowns (System log 41 and 6008 of 14 days). `LastBootUpTime` shows only the last start; there may have been two;
3. `max_is.ps1 -Durum` for every letter; other processes by id;
4. queue against finished records; start only what is missing;
5. repeated shutdowns under load: tell the user (power supply and cooling are the usual suspects, a guess) and keep units short.

## 2. State belongs in files

The conversation was summarised eight to nine times in three to four hours. Values that existed only inside earlier commands had to be dug out of the raw transcript.

- From the first day: a measurement file (positions, sizes, source of each number), a state file (round, what is applied, what is open, the exact commands that start and stop things), one list of open defects.
- Every tool begins with a usage line and one real example; after a summary call formats are guessed otherwise.
- Paths in one place (`proje.json` or a parameter), never a session's temporary folder.
- Keep the context small: several pictures on one sheet, crops instead of full pictures, filtered log lines, scripts read by line range, only the changed function printed.
- Write long files early and in parts, and keep a version that runs on disk at all times. If a session died before its last write: search its transcript (`*.jsonl`) for the last Write or Edit call and take the content from there (a complete 60 KB file was recovered so).

## 3. Rounds of correction

- First ONE small unit all the way through (one room, one map, one page), then the plan for everything.
- One round: list all differences, turn each into two numbers (is / should be, or the same point in two pictures), drop measuring errors, one patch file, check with `yama.py --dene`, apply with `--yedek`, rebuild, only affected views, numbers, look.
- `yama.py` refuses to apply a patch twice. After a partial success make a new patch with the missing blocks only.
- Before blaming the scene, test the checker with a known fault. Measure the noise floor (same thing twice); smaller differences mean nothing.
- One cheap decisive test per hypothesis; drop it when it fails. If a self-made reference still disagrees after two repairs, stop.
- Stop global tuning when the mean improves by less than 0.1 (of 255) in three rounds. Then only named, visible defects.
- Decide in writing what "finished" means before the tuning starts.
- What helped nobody: hours spent on own noise filters while the machine could have rendered more passes.

## 4. Several agents or sessions

- One contract file before anyone starts: goal, folders, file formats, units and axes, function names between the parts, test hooks, known traps, disk rules, which files are read-only, honesty rule, what counts as done.
- Parts that do not depend on each other run in parallel, each with its own worker letter, scratch folder and notes. The interface can be built against a stub of the slow part.
- A trap found by one is written into the contract at once, as mandatory, not at the end of a report. (A tone-mapping switch found this way saved a complete wrong bake.)
- Shared data carries a fingerprint (hash, count, date). Freeze layouts with a check in the tool that refuses to run, not with a sentence. Final data are made in a copy with its own folders.
- Prompt for a replacement agent: what is finished, what is missing, what is running and not yours (process ids), where the old transcript lies ("search it, do not read it whole"), what is read-only, how to report. Order of reading: contract, notes, decisions of the predecessor.
- Messages to a running agent: few and complete, numbered, with priorities; each one interrupts its current call. Never replace data while the other side is reading them.
- The coordinator repeats the main checks himself from the delivery folder, once in the middle and once at the end. Good reports missed rooms that were too dark.
- After the last change by anyone: do the numbers in the notes still describe the delivered file? Name the delivered version by hash.

## 5. Disk

- Read the free space of all drives at the start; put the work folder on the large one. Default temporary folders lie on C:.
- Set `$env:TEMP` and `$env:TMP` to the work drive for programs that write a lot.
- C: can shrink without your files: the page file grew to 19 GB, another day to 27 GB, while several large 3ds Max processes ran. Measure before you blame or clean.
- **A full C: can spoil the user's own render.** Their 6000x6000 picture was being saved while C: fell to 0: the page file had grown (own workers had a share in it) and one snapshot of their render took 5.8 GB. Below about 10 GB watch the drive; below 3 GB stop your own workers (`-Dur`) at once, tell the user what fills the drive, touch none of their files. `max_is.ps1` gives no new job below 3 GB (`DISK DAR`). Then check their pictures for completeness (header, size, end of file), read only.
- Report free space with every status of a long job. Keep test pictures only of the rounds the notes mention.
- Delete only what you made. Before removing "duplicates" compare hashes: 63 files that looked like copies were not.

**Moving a folder that is in use**: `klasor_tasi.ps1 -Kaynak ... -Hedef ... -Dene`, then without `-Dene`. It copies, renames the source (fails while a program holds it), copies late changes, compares every file by SHA-256, puts a junction at the old path, reads a file through it, and only then deletes the old copy; every error before that restores the source.
- "KILITLI" means that a program, often the user's open 3ds Max, uses the folder. Do not close it. Run again with `-Saat 20` in the background, or after the user has closed it.
- The junction must stay: `.max` files hold absolute texture paths. Tell the user in one sentence.
- Tested with read-only and hidden files, Turkish names, `[1]` in names, a file changed during the wait, a damaged copy and a missing test file (both rolled back). Not tested: OneDrive folders, network drives, folders over a few GB with this version.

## 6. A machine shared with the user

- Before planning: which processes use processor, memory and graphics card? A bake took ten times longer than calculated because the user's own render farm was running.
- Tell the user and ask once whether to wait or to go on. Their render has priority; own workers run at BelowNormal.
- Identify a process by parent, command line and start time before you blame or stop it. Stop by id, only your own. Process ids are given out again after a restart: compare the start time.
- Use waiting time for work that needs no processor: code, notes, measuring pictures.
- `Get-Process` twice, some seconds apart, gives the processor use; check that the sum does not exceed the number of logical processors.

## 7. The user

Assume a person who knows 3ds Max or design, not programming.

**At the start, in one message:** allowed sources in order, and where they are signed in; what the result is for and in which quality; the version of 3ds Max that must open the file; may the machine run at night, no sleep, no shutdown. "I want to walk through the scene" has two meanings: a walk in the Max viewport (minutes to make, viewport quality) or a walk in rendered quality (baked light, about a day of machine time). Name both with their price before building.

**During the work:** first sentence: ready or not ready. Then a small table step / state, what you saw with your own eyes, what comes next, one picture to look at. No names of agents, scripts or files unless they must open them.
- No finish time for a chain that has never run once. "One to two hours" became two days: an export fault, the user's own render, a shutdown. Give a time only for a step already timed under the same load ("about an hour" for the last round was right: 54 minutes), and say openly when an earlier estimate was wrong.
- Messages can arrive while a long command runs: keep single waits short.
- Asked to change the tool in the middle ("do it in Blender if that is easier"): list what is left, compare honestly, answer the wish behind it (sooner finished). Ask before installing anything.

**At the end:** where it is and how to open it; what was checked; what was NOT tested; remaining differences by name, with guesses marked as guesses; which file or script overwrites their manual work; how much disk space is used and what may be deleted.
