-- Bake worker of pisir.ps1: takes lines "set:run:passes" from its queue file until the line SON. One headless 3ds Max bakes many sets without reloading the scene.
-- Values: PB_SAHNE (pisirme.max), PB_ANAHTAR (its time stamp, so an open worker reloads a new scene), PB_DUGUM (dugumler.txt), PB_KUYRUK, PB_PISME (output folder), PB_SN (page size).
-- Writes <set>_r<run>.exr and, only after the picture is complete, <set>_r<run>.gecis.txt with the number of passes.
global WK_LOG, WK_JOB, PB_SAHNE, PB_ANAHTAR, PB_YUKLU, PB_DUGUM, PB_KUYRUK, PB_PISME, PB_SN
global pbYaz, pbKume, pbOku, pbKumeler = #(), pbNo = 0, pbBit = false, pbSatir
fileIn ((getFilenamePath WK_JOB) + "..\\aktar\\sahne_ortak.ms")
fn pbYaz t = akLog (localTime + " | " + t)
fn pbKume q tur gec = (
	local ad = substring q[1] 5 -1, hb = q[2] as integer, ev = q[3] as float, o = getNodeByName q[1], kok = PB_PISME + ad + "_r" + tur as string, cikti = kok + ".exr", t0 = timeStamp(), cr = renderers.current
	-- a back copy lies exactly on its front: only one of the two may exist while either is baked
	for d in pbKumeler where d[6] == "2" do ( local n = getNodeByName d[1]; n.isHidden = true; n.renderable = false )
	for d in pbKumeler where d[6] == "1" do ( local n = getNodeByName d[1]; n.isHidden = false; n.renderable = true )
	if q[6] == "2" do ( o.isHidden = false; o.renderable = true; local e = getNodeByName q[7]; if e != undefined do ( e.isHidden = true; e.renderable = false ) )
	-- colour mapping stays on with exposure only: linear light, and the clamp of bounced light works at the exposure of the room
	cr.colorMap_enabled = true; local r = akDogrusal cr.colorMap_pipeline ev; if r[3] != 1 do throw ("RENK ESLEMESINDE POZLAMA ADIMI YOK YA DA BIRDEN COK: " + r[3] as string)
	cr.denoise_filterType = 0; cr.progressive_timeLimit = 0; cr.progressive_passLimit = gec
	(maxOps.GetCurRenderElementMgr()).removeAllRenderElements()
	o.INodeBakeProperties.removeAllBakeElements(); o.INodeBakeProperties.bakeEnabled = true; o.INodeBakeProperties.bakeChannel = 3; o.INodeBakeProperties.nDilations = 0
	local BE = Corona_Diffuse(); BE.outputSzX = PB_SN; BE.outputSzY = hb; BE.fileName = cikti; BE.fileType = cikti; BE.enabled = true; BE.filter = true; try ( BE.denoise = false ) catch ()
	o.INodeBakeProperties.addBakeElement BE
	deleteFile cikti; deleteFile (kok + ".gecis.txt")
	pbYaz ("BASLADI " + ad + " kosu " + tur as string + " gecis " + gec as string)
	select o
	render rendertype:#bakeSelected vfb:off progressBar:false outputSize:[PB_SN, hb] quiet:true
	o.INodeBakeProperties.bakeEnabled = false
	if doesFileExist cikti then ( local gs = createFile (kok + ".gecis.txt"); format "%\n" gec to:gs; close gs; pbYaz ("PISTI " + ad + " kosu " + tur as string + " gecis " + gec as string + " boy " + PB_SN as string + "x" + hb as string + " ev " + ev as string + " sure " + (akSure t0) as string) )
	else pbYaz ("HATA cikti yok " + cikti)
)
fn pbOku n = ( -- line n of the queue, undefined when it is not there yet
	local f = openFile PB_KUYRUK shareMode:"_SH_DENYNO", r = undefined, i = 0
	if f != undefined do ( while not (eof f) do ( local s = trimLeft (trimRight (readLine f)); if s != "" do ( i += 1; if i == n do r = s ) ); close f )
	r
)
if PB_YUKLU != PB_ANAHTAR do ( if not (loadMaxFile PB_SAHNE quiet:true useFileUnits:true) do throw ("ACILMADI " + PB_SAHNE); PB_YUKLU = PB_ANAHTAR )
global pbF = openFile PB_DUGUM encoding:#utf8
while not (eof pbF) do ( pbSatir = readLine pbF; if pbSatir != "" do append pbKumeler (filterString pbSatir "|" splitEmptyTokens:true) )
close pbF
pbYaz "HAZIR"
while not pbBit do (
	pbSatir = pbOku (pbNo + 1)
	if pbSatir == undefined then sleep 2 else ( pbNo += 1; if pbSatir == "SON" then pbBit = true else ( global pbW = filterString pbSatir ":"; for k in pbKumeler where k[1] == "PIS_" + pbW[1] do pbKume k (pbW[2] as integer) (pbW[3] as integer) ) )
)
pbYaz "BITTI"
