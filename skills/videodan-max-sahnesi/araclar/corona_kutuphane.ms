-- Searches the material library that comes with Corona (no login, about 700 texture files with meaningless names) and prints which picture belongs to which material (tiling only for maps that have it as "coords").
--   & max_is.ps1 -Kok D:\is -K A -Job corona_kutuphane.ms -Log D:\is\olcum\kutuphane.txt -Deger @{ KT_ARA=@('*wood*','*concrete*') }
-- KT_ARA    name patterns (English names); missing = only the list of all names
-- KT_DOSYA  path of library.mat; missing = <drive>:\Program Files\[Chaos\]Corona\materials\library.mat on every drive. The folder is chosen during the installation and may be missing altogether
-- The pictures lie in the folder "assets" beside library.mat (search the name there). Copy the wanted ones into <scene>\maps under a readable name and build the material yourself with mkTex: a library material keeps absolute paths into the program folder.
global WK_LOG, KT_DOSYA, KT_ARA
fn ktYaz s = ( local f = if doesFileExist WK_LOG then (openFile WK_LOG mode:"at") else (createFile WK_LOG encoding:#utf8); format "%\n" s to:f; close f )
fn ktDoku m = (
	for c in textureMap.classes do for t in (getClassInstances c target:m) where isProperty t #filename and t.filename != undefined and t.filename != "" do (
		local s = "   " + t.filename
		try ( s += " | tekrar " + t.coords.U_Tiling as string + " x " + t.coords.V_Tiling as string + (if t.coords.realWorldScale then (" | gercek olcu " + t.coords.realWorldWidth as string + " x " + t.coords.realWorldHeight as string) else "") ) catch ()
		ktYaz s
	)
)
fn ktIs = (
	local yol = KT_DOSYA
	if yol == undefined do for h in (dotNetClass "System.IO.Directory").GetLogicalDrives() while yol == undefined do for a in #("Program Files\\Corona\\", "Program Files\\Chaos\\Corona\\") while yol == undefined do
		if doesFileExist (h + a + "materials\\library.mat") do yol = h + a + "materials\\library.mat"
	if yol == undefined or not (doesFileExist yol) do ( ktYaz "HATA library.mat bulunamadi: Corona'nin malzeme kutuphanesi kurulmamis ya da baska klasorde"; return false )
	local lib = loadTempMaterialLibrary yol, ara = (if KT_ARA == undefined then #() else if (classOf KT_ARA) == String then #(KT_ARA) else KT_ARA), k = 0
	ktYaz (yol + " | " + lib.count as string + " malzeme")
	for i = 1 to lib.count do (
		if ara.count == 0 then ktYaz lib[i].name
		else if (for q in ara where matchPattern lib[i].name pattern:q collect q).count > 0 do ( k += 1; ktYaz (lib[i].name + " | " + (classOf lib[i]) as string); ktDoku lib[i] )
	)
	if ara.count > 0 do ktYaz ("bulunan " + k as string)
	true
)
deleteFile WK_LOG
ktIs()