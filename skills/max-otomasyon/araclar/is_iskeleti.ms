-- Job skeleton for max_is.ps1. Copy it, replace the two example steps, run:
--   & max_is.ps1 -Kok D:\is -K A -Job benim_is.ms -Log D:\is\benim_is.log -Sec 300 -Deger @{IS_EN=400; IS_KAYIT='D:/is/deneme.max'}
-- Rules built in: (1) all code sits in functions and only the last line starts them, so a syntax error anywhere shows in 0.1 s and not after a long render;
-- (2) every step has its own try/catch and one log line, so one broken step does not cost the others; (3) the log ends with BITTI or HATA.
global WK_LOG, WK_KOK                 -- set by max_is.ps1
global IS_EN, IS_KAYIT                -- own values: declare every global BEFORE the functions that use it
global isLog, isAdim, isSalon, isDenetim, isYap   -- declare all function names too: a fresh session then behaves like a used one
global IS_HATA = 0                    -- explicit value: globals of earlier jobs are still there

-- openFile mode:"at" creates a missing file itself, but as ANSI, and Turkish letters turn into s g i I: create it as UTF-8 first
fn isLog s = ( local f = if doesFileExist WK_LOG then (openFile WK_LOG mode:"at") else (createFile WK_LOG encoding:#utf8); format "%\n" s to:f; close f )
fn isSure t0 = ( local d = timeStamp() - t0; if d < 0 do d += 86400000; d / 1000.0 )
fn isAdim ad f = (
	local t0 = timeStamp(), n0 = objects.count
	try ( f(); isLog ("OK   " + ad + " | nesne +" + (objects.count - n0) as string + " | " + (isSure t0) as string + " sn") )
	catch (
		IS_HATA += 1
		local e = getCurrentException(), n = 0
		isLog ("HATA " + ad + " | " + e)
		-- the full stack trace lists every variable; the lines with a file and a line number are enough
		try ( for s in (filterString (getCurrentExceptionStackTrace()) "\n") while n < 4 where matchPattern s pattern:"*; line: *" do ( n += 1; isLog ("     " + s) ) ) catch ()
	)
)

-- example step: build something
fn isSalon = (
	local en = if IS_EN == undefined then 400.0 else (IS_EN as float)      -- "as float": 1/2 is 0 in MAXScript
	local zemin = Plane name:"Salon_Zemin" width:en length:300 pos:[0,0,0]
	zemin.wirecolor = color 200 200 200
	for i = 1 to 3 do Box name:("Salon_Kutu_" + (i as string)) width:40 length:40 height:(20 * i) pos:[-120 + 80 * i, 0, 0]
)
-- example step: counters that find silent faults
fn isDenetim = (
	local bosNesne = for o in geometry where (distance o.min o.max) < 1e-4 collect o.name
	local malzemesiz = for o in geometry where o.material == undefined collect o.name
	isLog ("     toplam nesne " + objects.count as string + " | bos " + bosNesne.count as string + " | malzemesiz " + malzemesiz.count as string)
)
fn isYap = (
	resetMaxFile #noPrompt
	units.SystemType = #centimeters; units.SystemScale = 1.0
	seed 4711                         -- same random numbers in every build
	isAdim "salon" isSalon
	isAdim "denetim" isDenetim
	if IS_KAYIT != undefined do isLog ("     kayit: " + (saveMaxFile IS_KAYIT quiet:true) as string)   -- saveAsVersion:2023 for users of an older 3ds Max
)

if WK_LOG != "" do deleteFile WK_LOG
with undo off ( with redraw off ( isYap() ) )
isLog (if IS_HATA == 0 then "BITTI" else ("HATA: " + IS_HATA as string + " adim basarisiz"))
