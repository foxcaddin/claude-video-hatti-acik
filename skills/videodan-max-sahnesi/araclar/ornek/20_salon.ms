-- Example room 1. Every size is a solved one (OL_... from 80_kameralar.ms); nothing is typed from memory.
fn coKabuk = (
	coLayer "10_Kabuk"
	local x2 = OL_xDogu, y2 = OL_mutfakY, z2 = OL_zTavan
	-- outline of both rooms: a plain box would stick out beyond the walls, which only the plan view shows
	local dis = #([-12,-12], [x2 + 12,-12], [x2 + 12, y2 + 12], [OL_mutfakX - 12, y2 + 12], [OL_mutfakX - 12, OL_duvarK], [-12, OL_duvarK])
	local z = sl dis -10 0 "Zemin" M_parke
	coWoodUV z 1 100.0 0 0 -- texture tied to world coordinates: one picture = 100 cm, starts in the corner 0,0
	sl dis z2 (z2 + 12) "Tavan" M_tavan
	wx -12 x2 -12 0 0 z2 "Salon_Duvar_Guney" M_duvar
	wy -12 0 0 OL_duvarK 0 z2 "Salon_Duvar_Bati" M_duvar holes:#(#(OL_penY1, OL_penY2, OL_penZ1, OL_penZ2))
	wx 0 x2 OL_yKuzey OL_duvarK 0 z2 "Salon_Duvar_Kuzey" M_duvar holes:#(#(OL_kapiX1, OL_kapiX2, 0, OL_kapiZ))
	wy x2 (x2 + 12) -12 (y2 + 12) 0 z2 "Duvar_Dogu" M_duvar
)
fn coSalon = (
	coLayer "20_Salon"
	bx OL_kolX OL_xDogu OL_kolY1 OL_kolY2 0 OL_zTavan "Kolon" M_kolon
	-- furniture: parts around the origin, merged to one mesh, then put in place
	local p = #(bx 0 140 0 70 (OL_masaZ - 4) OL_masaZ "p" M_ahsap r:0.3)
	for a in #([2,2], [133,2], [2,63], [133,63]) do append p (bx a.x (a.x + 5) a.y (a.y + 5) 0 (OL_masaZ - 4) "p" M_metal)
	coPut (coMerge p "Salon_Masa") [OL_masaX, OL_masaY, 0] 0
	vp [-13, (OL_penY1 + OL_penY2) / 2, (OL_penZ1 + OL_penZ2) / 2] (OL_penY2 - OL_penY1 + 30) (OL_penZ2 - OL_penZ1 + 30) [1,0,0] "Dis_Manzara" M_manzara
)