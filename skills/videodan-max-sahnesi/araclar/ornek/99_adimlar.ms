-- Order of the build. One line per step: a failing step costs only itself, the log names it.
fn coAdimlar = (
	coRun "Malzeme" coMalzeme
	coRun "Kabuk" coKabuk
	coRun "Salon" coSalon
	coRun "Mutfak" coMutfak
	coRun "Isik" coIsiklar
	coRun "Video kameralari" coVideoKameralar -- written by kamera_ms.ps1
	coRun "Sunum kameralari" coSunum
	fn ayar = coRender w:1280 h:720
	coRun "Render ayari" ayar
	fn plan_ = coPlan (OL_zTavan - 5) kapak:#("*Duvar*", "Kolon*")
	coRun "Plan" plan_
)