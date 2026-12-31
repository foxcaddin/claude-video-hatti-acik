-- Loop inside a headless 3dsmaxbatch session: waits for <WK_DIR>job.ms, runs it, writes <WK_DIR>bitti.txt. Started and fed by max_is.ps1.
-- A job sees these globals: WK_KOK (work folder, ends with \), WK_LOG (path given with -Log, or ""), WK_JOB (original path of the job file),
--   and everything passed with -Deger. Globals of earlier jobs survive in the session; those that came with -Deger are cleared by max_is.ps1.
-- bitti.txt: "OK | 12.3 sn"  or  "HATA <message> | 0.01 sn"; after an error yer.txt holds the character offset and the file (max_is.ps1 turns them into a line).
global WK_DIR, WK_KOK, WK_LOG, WK_JOB
fn wkNote f s = ( local h = createFile f encoding:#utf8; format "%\n" s to:h; close h )
-- timeStamp() counts from midnight: a job that runs over midnight would get a negative time (right for jobs under 24 h)
fn wkSure a b = ( local d = b - a; while d < 0 do d += 86400000; d / 1000.0 )
fn wkLoop = (
	local go = true
	wkNote (WK_DIR + "hazir.txt") ("hazir | Max " + ((maxVersion())[1] as string) + " | " + ((classOf renderers.current) as string))
	while go do (
		local j = WK_DIR + "job.ms", r = WK_DIR + "running.ms", v = WK_DIR + "deger.ms"
		if doesFileExist j then (
			deleteFile r
			if renameFile j r do (
				local t0 = timeStamp(), msg = "OK"
				deleteFile (WK_DIR + "yer.txt")
				if doesFileExist v do ( try ( fileIn v ) catch ( msg = "HATA deger.ms: " + (getCurrentException()) ) )
				if msg == "OK" do (
					try ( fileIn r ) catch (
						local e = getCurrentException(), o = undefined, d = undefined
						try ( o = getErrorSourceFileOffset(); d = getErrorSourceFileName() ) catch ()
						if o != undefined and d != undefined do wkNote (WK_DIR + "yer.txt") ((o as integer) as string + "\n" + d)
						msg = "HATA " + e
					)
				)
				wkNote (WK_DIR + "bitti.txt") (msg + " | " + (wkSure t0 (timeStamp())) as string + " sn")
			)
		)
		else if doesFileExist (WK_DIR + "quit.txt") then go = false
		else sleep 0.25
	)
)
wkLoop()
