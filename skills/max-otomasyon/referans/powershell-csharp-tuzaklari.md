# PowerShell 5.1 and C# 5 traps

Windows PowerShell 5.1 is always there, PowerShell 7 usually is not. Everything here was met in real work or measured (Windows 10, Turkish). Contents: 1 names · 2 Turkish Windows · 3 arrays and arguments · 4 programs, exit codes, output · 5 files and searches · 6 pictures · 7 C# · 8 checks that lie · 9 Python

## 1. Names

- Variable names ignore case: `$K` and `$k`, `$N` and `$n`, `$R` and `$r` are ONE variable. More than five separate failures, none of whose messages named the cause: endless loop, wrong target folder, "cannot convert GroupCollection to Int32" (11 MB of errors), and once **a wrong result without any error**.
- Dot-sourcing (`. helper.ps1`) puts the helper's variables, loop variables too, into yours. A typed parameter keeps its type and tries to convert whatever lands in it.
- Rules: no single-letter names in a script with parameters or dot-sourced files; library code inside functions; load helpers in a child scope `& { . "$PSScriptRoot\x.ps1"; ... }`; dot-source first, assign your own afterwards.
- Hashtable keys ignore case too (`aLx` = `alx`). Case-sensitive: `New-Object 'Collections.Generic.Dictionary[string,object]'`, `-ccontains`, `-cmatch`.

## 2. Turkish Windows: I/ı/İ/i and the decimal comma

Measured under culture tr-TR. Scripts that work on an English PC fail here, often silently:

| Expression | Result | Use instead |
|---|---|---|
| `'TITLE' -like 'title'`, `-match`, `-replace`, `switch -Wildcard` | no match | same letter case and `-clike`, `-cmatch`, `-creplace`; or `[regex]::IsMatch($s, $p, 'IgnoreCase, CultureInvariant')` |
| `'I' -match '^[a-z]$'` | False | `-cmatch '^[A-Za-z]$'` |
| `'TITLE' -eq 'title'`, `-in`, `-contains` | True | safe |
| `'.TIF'.ToLower()` | `.tıf`, not `.tif` | `ToLowerInvariant()` |
| `Where-Object { $_.Name -like 'WIN.INI' }` for the file `win.ini` | not found | `Get-ChildItem -Filter 'WIN.INI'` finds it |
| `(1.5).ToString()`, `'{0}' -f 1.5` | `1,5` | `.ToString([Globalization.CultureInfo]::InvariantCulture)`, `[string]::Format($inv, ...)` |
| `"$(1.5)"`, `[double]'1.5'` | `1.5`, correct | safe |
| `[double]::Parse('1.5')`, `'1,5' -as [double]` | **15** | `[double]::Parse($s, $inv)` |

- In C#: `CultureInfo.InvariantCulture` for every number read or written, `StringComparison.OrdinalIgnoreCase` for names.
- Performance counter names are translated: `\Process(_Total)\...` fails with "The specified object was not found". `\GPU Engine(*engtype_3D)\Utilization Percentage` works. Processor use: read `(Get-Process -Id n).TotalProcessorTime` twice.
- Messages of .NET and Windows come in the language of the PC; do not search for English text.

## 3. Arrays and arguments

- One pair in a list is flattened: `@(('old','new'))` has 2 elements. Write `@(,@('old','new'))`.
- A command that returns one string returns a string: `$x[0]` is its first letter. Wrap first: `@($x)[0]`.
- The comma binds tighter than `*` and `+`: `$a*10,5` fails with "op_Multiply". Put every element in parentheses, also in `New-Object Drawing.Rectangle ($x),($y),($w),($h)`.
- `New-Object Drawing.Bitmap -ArgumentList $w,$h` with integers calculated before.
- `"... $( 'a(b' ) ..."`: an unbalanced bracket inside `$( )` in a double-quoted string breaks the parser. Build the text in a variable.
- A `#` comment inside a one-line script swallows the rest of the line. In dense one-line JS or C# use `/* */`, never `//`.
- `$ErrorActionPreference = 'Stop'` at the top of every script, otherwise one failure is followed by dozens of misleading ones.

## 4. Programs, exit codes, output

- `tool.exe | Select-Object -First 5` stops the program as soon as five lines have arrived: files missing, exit code 255 or -1. Store first: `$o = & tool.exe ...; $o | Select-Object -First 5`.
- `powershell -Command "& 'x.ps1'"` turns every exit code other than 0 into 1. Keep it with `; exit $LASTEXITCODE` at the end (in double quotes: `` `$LASTEXITCODE ``), or use `-File` (then no lists or hashtables as arguments).
- Do not write `2>&1` behind programs: in 5.1 normal messages become errors.
- Output of `3dsmaxbatch` is UTF-16 without BOM: `Get-Content -Encoding Unicode`.
- Redirected output of a child PowerShell uses the console code page; Turkish letters arrive broken. Judge by exit code and by files, or let the child write a UTF-8 file.
- Each tool call is a new process: variables, `Add-Type` and `$env:` settings are gone.
- `Remove-Item` with a variable plus wildcard is refused by Claude Code's safety check, and rightly: an empty variable would delete something else. Do not look for another command that does the same. Plan so that nothing has to be deleted: a new folder per round (`r7`, `r8`). When old rounds must go, list the exact folders with their sizes and ask the user.

## 5. Files and searches

- `Get-FileHash` on a file that is missing or locked prints an error, returns nothing **and goes on, even with `$ErrorActionPreference='Stop'`** (measured). Two failures then compare as equal. Use `[Security.Cryptography.SHA256]` on a `FileStream`, or check for `$null`.
- `-Path` treats `[1]` in a file name as a pattern: `Test-Path 'd[1].txt'` is False. Use `-LiteralPath` everywhere.
- `.Replace(old, new)` that finds nothing returns the text unchanged, without a word (typical reason: CRLF against LF). Use `araclar/yama.py`; in own code: `if (-not $c.Contains($old)) { throw }`.
- Encoding: `Set-Content` writes the Windows code page, `Out-File -Encoding utf8` writes UTF-8 with BOM, `[IO.File]::WriteAllText($f, $t)` UTF-8 without BOM. A `.ps1` with non-ASCII letters needs a BOM, otherwise 5.1 reads it in the Windows code page.
- .NET functions (`[IO.File]`, `Bitmap.FromFile`) use the directory of the process, not `Get-Location`: always pass full paths.
- A search that hides its errors and finds nothing has proved nothing (`cmd /c dir ... 2>nul` with broken quotes: 0 files in 3 s; repeated correctly: 6 files in 56 s). Search the same way for a file that surely exists.
- A here-string has no newline at its end; appended texts stick together.

## 6. Pictures

- `Add-Type -AssemblyName System.Drawing` in every call.
- Pixel loops in PowerShell are far too slow: C# with `LockBits`.
- Compare with `karsilastir.ps1`. For flat areas also count distinct colours before calling something "banding"; previews show banding that the file does not have.
- JPG and PNG are gamma-coded: average, blur and scale in linear light, or say that it was not done.

## 7. C#

- Only C# 5: no `$"..."`, `?.`, `=>` members, `out var`. An inner variable or lambda parameter must not reuse a local name (CS0136).
- `Add-Type` treats warnings as errors ("assigned but never used"): `-IgnoreWarnings`. Followed by many "TypeNotFound" when the script goes on.
- Classes that use each other go into ONE `Add-Type` call. A type cannot be redefined in the same session: `if (-not ('Arac' -as [type])) { Add-Type ... }`.
- An assembly compiled in memory has an empty `Location` and cannot be referenced by the next one. Compile to a DLL named after the hash of the source (pattern in `karsilastir.ps1`: compile to TEMP, load the bytes, so nothing is locked).
- Larger programs: `csc.exe` from `ortam.ps1`, `/platform:x64 /optimize+ /unsafe /warn:0`; `throw` when `$LASTEXITCODE -ne 0`, otherwise an old exe runs.
- Hand lists to C# as text lines or flat arrays; nested PowerShell arrays into `double[][]` ended in IndexOutOfRange.
- Give every loop over pixels or neighbours a limit.

## 8. Checks that lie

- Surprising result of a small check script: suspect the script first, then the thing it measures. Look at the picture.
- Test every checker with a known fault (`karsilastir.ps1` was tested with an identical, a darkened and a shifted copy).
- Exit code 0 is no proof: ask for the result file, its time, its size, its content.

## 9. Python

`python` in a new Windows is only a Store alias that prints "not found". Use the one of 3ds Max: `$o = & "...\araclar\ortam.ps1"; & $o.Python -I script.py`. Standard library only (no numpy, PIL, cv2); plain Python was fast enough for least-squares with 22 cameras (0.6 s); pictures go through C#. `sqlite3` works. `-I` keeps user folders and variables out.
