-- Example: all materials in one place, named M_... ; build.ms declares these names global and reports the ones that stay empty.
fn coMalzeme = (
	M_duvar = mk "Duvar_Beyaz" (color 226 224 219) 0.7
	M_tavan = mk "Tavan_Beyaz" (color 235 235 230) 0.85
	-- measured pattern: 50 cm squares, joints on the room corner. Glossy floor without bump map
	M_parke = mk "Zemin_Karo" (color 150 110 80) 0.36 ior:1.55
	M_parke.baseTexmap = Checker color1:(coLin (color 150 110 80)) color2:(coLin (color 128 92 66))
	-- the yellow column would tint the room: seen colour strong, returned light paler
	M_kolon = mkAyri "Kolon_Sari" (mk "Kolon_Sari_Yuzey" (color 236 180 40) 0.6) (mk "Kolon_Sari_Yansiyan" (color 226 200 130) 0.6)
	M_ahsap = mk "Masa_Ahsap" (color 110 70 45) 0.35
	M_metal = mkMetal "Masa_Ayak_Metal" (color 90 90 92) 0.35
	M_tezgah = mk "Tezgah_Mavi" (color 90 120 140) 0.25
	M_manzara = mkGlow "Dis_Manzara" (color 190 220 255) 1.0 isik:false -- only visible; the window light does the lighting
)