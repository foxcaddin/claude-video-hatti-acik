# MAXScript traps

Tested with 3ds Max 2024, partly 2025, in batch sessions. Find the message first, then the rule. Everything here happened at least once.

## Error messages and what they really mean

| Message | Cause | Cure |
|---|---|---|
| `Syntax error: at off, expected =`, `at on, expected name` | a reserved word as variable or parameter | see the list below |
| `Type error: Call needs function or class, got: undefined`, far away from the change | an earlier file failed to compile, or a function is used before its file was loaded | read the FIRST error of the log; declare all function names `global` at the top; stop the build when a file does not compile |
| `Runtime error: Bad free thunk local member index when accessing local: x` | a `for ... collect` inside a function argument, or a nested collect, that uses locals of the outer loop | build the list in its own statement first, then pass it; or move the inner loop into its own `fn` |
| `Unknown system exception` / access violation at `CoronaColorCorrect name:"x"` or `CoronaMultiMap name:"x"` (Corona 13.2, Max 2023, three times on 2026-12-29) | the `name:` argument in the constructor of these two maps crashes Corona; other Corona maps and materials accept it | `c = CoronaColorCorrect(); c.name = "x"` |
| `No outer local variable references permitted here` | a nested `fn` uses a local of the function around it | pass it as a parameter, or use a global |
| `Syntax error: at ., expected <factor>` | method call directly on a call result | parentheses: `(maxOps.GetCurRenderElementMgr()).removeAllRenderElements()` |
| `Syntax error: at ), expected <factor>` with a one-line `(case x of (...))` as an argument | parser | use a list: `#("a","b","c")[x + 1]` |
| `Unknown property: "widthsegs"` | constructor keywords are not property names | `ChamferBox widthsegs:4` works only when creating; afterwards `Width_Segments`, `Fillet_Segments` ... (`getPropNames obj`) |
| `Unknown property: "on" in undefined` | the object is not found: `uniqueName` had turned `Lamba` into `Lamba_01` | address by pattern: `for o in lights where matchPattern o.name pattern:"Lamba*" do ...` |
| `Unknown property: "numverts" in undefined` | a helper returned nothing | check results for `undefined` directly after the call |
| `Unknown property ... in undefined` for a global set by a `fileIn` in the same block | the block was compiled before the global existed and took the name as a local | declare `global X` BEFORE the block or `try` |
| `only throws without arguments are permitted in catch` | `throw "text"` inside `catch` | log the text, then plain `throw()` |
| `No "showProperties" function for <IObject:...>` | interface, not an object | `showInterfaces x to:ss` |
| `Known system exception` | an exception inside .NET or a plugin | let C# return its exception as text |

Refused as variable or parameter name (measured in 3ds Max 2024): `about and animate as at attributes by case catch collect continue coordsys do else exit fn for from function global if in local macroscript mapped max not of off on or parameters persistent plugin private public rcmenu return rollout set struct then throw to tool try undo utility when where while with`. Accepted, although they look risky: `mod level time name key count length width all part error`; `box`, `scale`, `color`, `selection` too, but then the built-in meaning is hidden.

`max_is.ps1` prints file, line and source text of an error. Line numbers in MAXScript's own messages are not consistent (they start at 0 for compile errors, at 1 for run-time errors); the character position is reliable. Without the tool: cut the file at each line that starts with `fn `, `global ` or `try` and `execute` the pieces in try/catch; that names the broken function in 0.02 s.

## Values

- `1/2` is `0`, `7/2` is `3`. Write `2.0` or `x as float`.
- Integers have 32 bits and wrap silently: `2147483647 + 1` is `-2147483648`. Count bytes and large sums as float or `Integer64`.
- .NET doubles appear as `60.0d0`; `getFileSize` returns Integer64, printed as `126L`, others as `2P`: cast with `as float`, `as integer` before calculating or printing.
- `timeStamp()` starts again at midnight: negative difference, add 86400000 ms. In a timer loop clamp: `if dt < 0 or dt > 0.1 do dt = 0.1`.
- Colours are 0 to 255 floats; in linear HDR bitmaps `c.r / 255.0` can be far above 1.
- `getPixels bm [0,y] n linear:true` for measurements.

### Bitmaps made in a script (measured)

| What | Result |
|---|---|
| `setPixels` | takes LINEAR values; a plain `save b` writes them with gamma 2.2, so 128 becomes 186 |
| data map (normal, roughness) | `bitmap w h gamma:1.0`, then `save b gamma:1.0`; load it with `openBitMap f gamma:1.0` |
| colour picture | make the wanted colour linear first: `255 * (v/255)^2.2` |
| PNG with a gAMA chunk | 3ds Max obeys it, most other readers do not: the same file has two brightnesses |
| check | `(getPixels b [x,y] 1 linear:true)[1]` against the value you meant |

## Text files and Turkish letters (measured)

| What | Result |
|---|---|
| `createFile f` | Windows code page: `ş ğ ı İ` become `s g i I`, `ö ü ç` survive |
| `createFile f encoding:#utf8` | UTF-8 with BOM, everything survives |
| `openFile f mode:"at"` on an existing UTF-8 file | appends UTF-8 correctly |
| `openFile f mode:"at"` on a MISSING file | creates it in the Windows code page: letters are lost. Create it with `encoding:#utf8` first |
| `toLower`, `toUpper` | change only a-z; Turkish letters stay as they are |
| `matchPattern "TITLE" pattern:"title*"` | true, ignores case, independent of the Windows language |

- Save `.ms` files as UTF-8 **with BOM** and CRLF. Without a BOM non-ASCII text is read in the Windows code page.
- Paths in strings: `"D:\\is\\a.max"`, `@"D:\is\a.max"` or `/`. Paths with spaces and Turkish letters worked for loading, saving, textures and renders.

## Globals and long sessions

- A new global must be declared before the function that uses it is compiled, otherwise the function has its own local with that name.
- Globals live as long as the process. `if AYAR == undefined do AYAR = 5` keeps the old value in the next job.
- Prefix the names of one tool with two or three letters (`rlCiz`, `inYaz`); everything shares one name space.

## Scene work without a window

- The gizmo of a UVW Map modifier is not reachable from a script in batch mode (`Unknown property: "gizmo" in Uvwmap`, measured). Shift the UVs on the mesh: `for i = 1 to getNumTVerts m do setTVert m i ((getTVert m i) + [du,dv,0])`.
- Mesh functions need their prefix (`meshop.getFaceRNormals`), and that one does not return explicit normals.
- `isProperty obj #name` before reading optional properties; one `try` per optional probe, or one wrong name ends the whole exploration.
- A loop does under a million simple steps per second (1 million additions: 1.3 s in top-level code). For more than that use C# through `dotNet`.
- Create a class once and read `showProperties obj to:ss` before writing code for it (`incele.ms` does it for whole families).
- `renderers.current = Corona()` makes a new renderer with default settings (no pass limit, denoiser off). When the scene already has Corona, change properties of `renderers.current` instead.

## Skeleton of a safe step

```maxscript
global adim, gunluk
fn adim ad f = (
  local n0 = objects.count
  try ( f(); gunluk ("OK   " + ad + " | nesne +" + (objects.count - n0) as string) )
  catch ( gunluk ("HATA " + ad + " | " + (getCurrentException())) )   -- one broken room does not cost the others
)
```
The complete version with log, times and place of the error is `araclar/is_iskeleti.ms`.
