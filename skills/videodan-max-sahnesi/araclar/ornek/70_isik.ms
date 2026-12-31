-- Example light: window light on the INNER face of the opening (a light outside would shine on frame and reveal), one weak fill per dark room.
fn coIsiklar = (
	coLayer "80_Isik"
	coRectLight [1, (OL_penY1 + OL_penY2) / 2, (OL_penZ1 + OL_penZ2) / 2] (OL_penY2 - OL_penY1) (OL_penZ2 - OL_penZ1) [1,0,0] 25 "Gun_Pencere" yansir:true
	coRectLight [250, 200, OL_zTavan - 1] 300 250 [0,0,-1] 1.2 "Salon_Dolgu"
	coRectLight [(OL_mutfakX + OL_xDogu) / 2, (OL_duvarK + OL_tezY) / 2, OL_zTavan - 1] 200 150 [0,0,-1] 3 "Mutfak_Dolgu"
)
fn coSunum = (
	coLayer "92_Kamera_Sunum"
	coCam "Sunum_Salon" [455, 40, 150] -48 -8 0 640 wpx:1280
)